"""Saca los fotogramas más nítidos de un video para que Claude vea cómo se mueve la pieza.

Uso:  python cuadros_video.py VIDEO.mp4 [CARPETA_SALIDA] [CUANTOS=12]

Hace:
  - lee el video con OpenCV y mide la nitidez de cada cuadro (varianza del Laplaciano);
  - escoge los CUANTOS más nítidos repartidos en el tiempo (uno por tramo);
  - guarda cada cuadro como cuadro_XX_t=S.png y un mosaico numerado (mosaico.png);
  - guarda también diferencias entre cuadros seguidos (dif_XX.png): lo claro es lo que se movió.
"""
import sys
from pathlib import Path

import cv2
import numpy as np


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    video = Path(sys.argv[1])
    sal = Path(sys.argv[2]) if len(sys.argv) > 2 else video.with_suffix("") .parent / (video.stem + "_cuadros")
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    sal.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        print("No pude abrir el video. Pruebe pasarlo a .mp4 (H.264)."); sys.exit(2)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    datos = []
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % 2 == 0:   # uno de cada dos basta
            g = cv2.cvtColor(cv2.resize(f, (640, int(640 * f.shape[0] / f.shape[1]))), cv2.COLOR_BGR2GRAY)
            datos.append((i, cv2.Laplacian(g, cv2.CV_64F).var(), f))
        i += 1
    cap.release()
    if not datos:
        print("El video no tiene cuadros."); sys.exit(3)
    tramos = np.array_split(np.arange(len(datos)), min(n, len(datos)))
    elegidos = [max((datos[k] for k in t), key=lambda d: d[1]) for t in tramos if len(t)]
    rutas = []
    for j, (idx, nit, f) in enumerate(elegidos):
        t = idx / fps
        r = sal / f"cuadro_{j + 1:02d}_t={t:05.2f}s.png"
        cv2.imwrite(str(r), f); rutas.append((r, f, t))
    # diferencias entre cuadros seguidos
    for j in range(1, len(rutas)):
        a = cv2.cvtColor(rutas[j - 1][1], cv2.COLOR_BGR2GRAY); b = cv2.cvtColor(rutas[j][1], cv2.COLOR_BGR2GRAY)
        d = cv2.absdiff(a, b); d = cv2.normalize(d, None, 0, 255, cv2.NORM_MINMAX)
        cv2.imwrite(str(sal / f"dif_{j:02d}.png"), d)
    # mosaico 4 columnas con número y tiempo
    w = 400
    miniaturas = []
    for j, (r, f, t) in enumerate(rutas):
        h = int(w * f.shape[0] / f.shape[1]); m = cv2.resize(f, (w, h))
        cv2.rectangle(m, (0, 0), (150, 34), (0, 0, 0), -1)
        cv2.putText(m, f"{j + 1}  {t:.1f}s", (6, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
        miniaturas.append(m)
    cols = 4
    h = max(m.shape[0] for m in miniaturas)
    filas = []
    for k in range(0, len(miniaturas), cols):
        fila = miniaturas[k:k + cols]
        fila = [cv2.copyMakeBorder(m, 0, h - m.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for m in fila]
        while len(fila) < cols:
            fila.append(np.full((h, w, 3), 255, np.uint8))
        filas.append(np.hstack(fila))
    cv2.imwrite(str(sal / "mosaico.png"), np.vstack(filas))
    print(f"{len(rutas)} cuadros en {sal} (mosaico.png, cuadro_XX, dif_XX)")


if __name__ == "__main__":
    main()

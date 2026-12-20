"""<NOMBRE>: <qué es y para qué sirve>.
Skill pieza-3d · Correr con:  C:\\dev\\pieza3d-env\\Scripts\\python.exe pieza.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/pieza-3d/scripts"))
from build123d import *          # noqa: F401,F403
from p3d import Pieza, caja, agujero_cerca, distancia_centros, espesor, cilindros, REGLAS

# material: PLA | PETG | ASA | ABS | NYLON | TPU      tipo: forma | funcional | critica
# cara_abajo: la cara que va contra la cama (-Z, +Z, -X, +X, -Y, +Y)   plana=True → también DXF para plasma
P = Pieza("nombre-de-la-pieza", "Descripción corta para la ficha.",
          material="PETG", tipo="funcional", cara_abajo="-Z", plana=False)

# ---- MEDIDAS: verde = calibrador (P.medida) · naranja = estimada de la foto (P.estimada) ----
LARGO = P.medida("A", 60, "largo total")
ANCHO = P.medida("B", 30, "ancho")
ALTO = P.medida("C", 10, "alto / espesor")
D_AGUJERO = P.medida("D", 5.0, "tornillo M5")
RADIO = P.estimada("E", 3, "radio de las esquinas", origen="foto")
PASO = D_AGUJERO + 0.5                      # paso libre para tornillo en FDM

# ---- MODELO (primero lo que encaja, al final lo decorativo) ----
with BuildPart() as s:
    Box(LARGO, ANCHO, ALTO, align=(Align.CENTER, Align.CENTER, Align.MIN))
    fillet(s.edges().filter_by(Axis.Z), RADIO)
    with Locations((-LARGO / 2 + 10, 0, ALTO), (LARGO / 2 - 10, 0, ALTO)):
        Hole(PASO / 2)
parte = s.part

# ---- REVISIÓN 1: cada medida del calibrador contra el sólido ----
P.control("A", lambda p: caja(p)[0])
P.control("B", lambda p: caja(p)[1])
P.control("C", lambda p: caja(p)[2])
P.control("D", lambda p: agujero_cerca(p, (-LARGO / 2 + 10, 0, 0)), "agujero de paso M5 (5,5)", esperado=PASO)
P.nota("Agujeros de 5,5 mm: paso libre para tornillo M5.")

# vistas extra desde el ángulo de una foto: angulos=[("foto1", azimut, elevacion)]
P.entregar(parte)

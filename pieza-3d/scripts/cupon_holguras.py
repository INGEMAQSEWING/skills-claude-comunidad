"""Cupón de holguras: una plaquita que se imprime en 10-20 minutos para saber cómo encajan
las piezas EN ESA impresora con ESE filamento, antes de imprimir la pieza grande.

Uso:  python cupon_holguras.py [CARPETA] [DIAMETRO_EJE=5]

Trae: agujeros de (eje - 0,4) a (eje + 0,4) mm en pasos de 0,1 mm, numerados; un pasador del
diámetro del eje para probar; y dos agujeros para inserto de latón M3 (3,8 y 4,0 mm).
Quien imprime prueba el pasador (o el eje real) en cada agujero y dice cuál entra
"a presión", cuál "gira suave" y cuál "baila". Con eso se ajusta la holgura de la pieza.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import *  # noqa: F401,F403


def cupon(eje=5.0):
    pasos = [round(eje - 0.4 + 0.1 * k, 2) for k in range(9)]
    largo = 9 * 9.0 + 6
    with BuildPart() as c:
        Box(largo, 22, 4, align=(Align.MIN, Align.MIN, Align.MIN))
        for k, d in enumerate(pasos):
            with Locations((6 + 9 * k + 1.5, 8, 4)):
                Hole(d / 2)
        # números grabados encima de cada agujero
        for k, d in enumerate(pasos):
            with BuildSketch(Plane.XY.offset(4)) as t:
                with Locations((6 + 9 * k + 1.5, 17)):
                    Text(f"{d:.1f}".replace(".0", "").replace("0.", "."), font_size=3.2, font="Arial", align=(Align.CENTER, Align.CENTER))
            extrude(amount=-0.6, mode=Mode.SUBTRACT)
    # pasador de prueba
    with BuildPart() as p:
        Cylinder(eje / 2, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(p.edges().group_by(Axis.Z)[-1], 0.4)
    pasador = Pos(largo + 8, 8, 0) * p.part
    # insertos M3
    with BuildPart() as m:
        Box(20, 12, 7, align=(Align.MIN, Align.MIN, Align.MIN))
        with Locations((5, 6, 7)):
            Hole(3.8 / 2, depth=6)
        with Locations((15, 6, 7)):
            Hole(4.0 / 2, depth=6)
    insertos = Pos(0, 28, 0) * m.part
    return Compound([c.part, pasador, insertos])


def main():
    sal = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    eje = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
    sal.mkdir(parents=True, exist_ok=True)
    c = cupon(eje)
    ruta = sal / f"cupon-holguras-eje{eje:g}.stl"
    export_stl(c, str(ruta), tolerance=0.01)
    print("Cupón:", ruta)


if __name__ == "__main__":
    main()

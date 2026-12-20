"""Lee un .skp (o .skb) SIN SketchUp y lo pasa a STL / DXF 3D / OBJ en milímetros.

Uso:
    python -I leer_skp.py modelo.skp [carpeta_salida]

- .skb (respaldo automático de SketchUp) = mismo formato: se copia a un .skp temporal.
- parse()        -> datos crudos (definiciones, caras, aristas) en PULGADAS, Z arriba.
- build_scene()  -> triángulos listos en METROS, Y arriba (estilo glTF).
openskp: instalar SOLO desde PyPI ("openskp") o github.com/iamahsanmehmood/openskp (MIT).
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

from openskp import SkpFile
from openskp.export import dxf, obj, stl

PULG_A_MM = 25.4


def abrir(ruta: Path) -> SkpFile:
    if ruta.suffix.lower() == ".skb":
        tmp = Path(tempfile.mkdtemp()) / (ruta.stem + ".skp")
        shutil.copyfile(ruta, tmp)          # openskp exige la extensión .skp
        ruta = tmp
    return SkpFile.open(ruta)


def tipo_de_archivo(ruta: Path) -> str:
    cabeza = ruta.read_bytes()[:4096]
    if not cabeza.startswith(b"\xff\xfe\xff\x0e"):
        return "no parece SketchUp"
    return "2021+ (cabecera + ZIP)" if b"PK\x03\x04" in cabeza else "clásico 2013-2020 (binario MFC)"


def resumen(modelo) -> None:
    print(f"Versión del archivo: {modelo.version}   unidades: {modelo.units or 'no dice (archivo clásico)'}")
    print(f"Definiciones (grupos/componentes): {len(modelo.definitions)}")
    print(f"Capas/etiquetas: {[c.name for c in modelo.layers]}")
    raiz = modelo.root
    print(f"En la raíz: {len(raiz.faces)} caras, {len(raiz.edges)} aristas, {len(raiz.instances)} instancias")
    for d in list(modelo.definitions.values())[:10]:
        tipo = "grupo" if d.is_group else "componente"
        print(f"  - {tipo} '{d.name}': {len(d.faces)} caras, {len(d.vertices)} vértices")


def puntos_de_cara(definicion, cara):
    """Lazo exterior de una cara como lista de (x, y, z) en mm (coordenadas LOCALES de su definición).

    No se confía en el "sentido" de cada arista (cambió entre versiones de openskp;
    EDWIN CNC 3D tampoco lo usa): se encadenan las aristas por sus vértices.
    """
    aristas = [definicion.edges[i] for i, _sentido in cara.loops[0]]
    if len(aristas) < 2:
        return []
    a0, a1 = aristas[0], aristas[1]
    # arrancar por el vértice de la primera arista que NO toca a la segunda
    actual = a0.v1_id if a0.v2_id in (a1.v1_id, a1.v2_id) else a0.v2_id
    ids = []
    for a in aristas:
        ids.append(actual)
        actual = a.v2_id if a.v1_id == actual else a.v1_id
    return [(definicion.vertices[i].x * PULG_A_MM,
             definicion.vertices[i].y * PULG_A_MM,
             definicion.vertices[i].z * PULG_A_MM) for i in ids]


def main() -> None:
    ruta = Path(sys.argv[1])
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else ruta.parent
    print(f"Archivo: {ruta.name}  ->  {tipo_de_archivo(ruta)}")

    skp = abrir(ruta)
    modelo = skp.parse()
    resumen(modelo)

    # Ejemplo: primera cara con datos, en mm
    for d in [modelo.root, *modelo.definitions.values()]:
        if d.faces:
            cara = next(iter(d.faces.values()))
            print(f"Primera cara de '{d.name or 'raíz'}' (mm, local):", [tuple(round(c, 2) for c in p) for p in puntos_de_cara(d, cara)])
            break

    escena = skp.build_scene()
    print(f"Mallas en la escena: {len(escena.glb_primitives)}   líneas sueltas: {len(escena.curve_sets)}")
    base = salida / ruta.stem
    stl.export(escena, base.with_suffix(".stl"), binary=True, scale=1000.0)   # metros -> mm
    dxf.export(escena, base.with_suffix(".dxf"), scale=1000.0)               # por defecto saldría en pulgadas
    obj.export(escena, base.with_suffix(".obj"))                             # OBJ queda en metros
    print(f"Escritos: {base}.stl / .dxf / .obj")


if __name__ == "__main__":
    main()

"""Empaqueta el plugin en un .rbz (un ZIP con otro nombre) listo para instalar.

Uso (desde cualquier carpeta):
    py -3 -I empaquetar.py                 -> usa la carpeta de este archivo
    py -3 -I empaquetar.py C:/ruta/plugin  -> empaqueta otra carpeta

El .rbz lleva SOLO dos cosas, como pide SketchUp:
    edwin_cnc_hola.rb         (cargador)
    edwin_cnc_hola/...        (carpeta con el mismo nombre)
Las rutas dentro del ZIP van con "/" (no "\\"), por eso no se usa Compress-Archive.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

IGNORAR = {".rubocop_cache", "__pycache__", ".git"}


def empaquetar(carpeta: Path) -> Path:
    cargadores = [p for p in carpeta.glob("*.rb") if (carpeta / p.stem).is_dir()]
    if len(cargadores) != 1:
        raise SystemExit(f"Debe haber exactamente un .rb con su carpeta del mismo nombre en {carpeta}; "
                         f"encontré: {[p.name for p in cargadores]}")
    raiz = cargadores[0]
    soporte = carpeta / raiz.stem
    version = "sin-version"
    for linea in raiz.read_text(encoding="utf-8").splitlines():
        if "ext.version" in linea and "'" in linea:
            version = linea.split("'")[1]
    salida = carpeta / "dist" / f"{raiz.stem}-{version}.rbz"
    salida.parent.mkdir(exist_ok=True)

    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(raiz, raiz.name)
        for f in sorted(soporte.rglob("*")):
            if f.is_file() and not (IGNORAR & set(f.parts)):
                z.write(f, f.relative_to(carpeta).as_posix())
    return salida


if __name__ == "__main__":
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    rbz = empaquetar(base)
    with zipfile.ZipFile(rbz) as z:
        nombres = z.namelist()
    print(f"Listo: {rbz}")
    for n in nombres:
        print("  ", n)

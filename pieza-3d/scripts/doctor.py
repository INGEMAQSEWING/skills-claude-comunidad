"""Revisa que la skill pieza-3d tenga todo lo que necesita y lo dice en palabras sencillas.
Uso:  C:\\dev\\pieza3d-env\\Scripts\\python.exe doctor.py
"""
import importlib
import shutil
import sys
from pathlib import Path

BLENDER = Path(__import__("os").environ.get("BLENDER") or __import__("shutil").which("blender") or r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
bien = True


def ok(t):
    print("  ✓", t)


def mal(t, como):
    global bien
    bien = False
    print("  ✗", t, "→", como)


print("Skill pieza-3d · revisión del equipo")
print(f"  Python {sys.version.split()[0]} en {sys.executable}")
if sys.version_info < (3, 11):
    mal("Python viejo para build123d", "corra instalar.ps1 (usa un Python 3.12 aparte)")
for mod, para in [("build123d", "dibujar la pieza"), ("bd_warehouse", "tornillos, rodamientos, engranajes"),
                  ("trimesh", "revisar la malla"), ("manifold3d", "revisar que el sólido esté cerrado"),
                  ("cv2", "fotos y video"), ("matplotlib", "el plano"), ("imageio_ffmpeg", "videos de celular")]:
    try:
        m = importlib.import_module(mod)
        ok(f"{mod} {getattr(m, '__version__', '')} ({para})")
    except Exception as e:  # noqa: BLE001
        mal(f"falta {mod} ({para})", "corra instalar.ps1")
if BLENDER.exists():
    ok("Blender 5.3 (vistas 3D para comparar con las fotos)")
else:
    mal("no encontré Blender 5.3", "las vistas 3D no saldrán; instálelo o ajuste BLENDER en p3d.py")
try:
    from build123d import Box, export_stl
    import tempfile
    t = Path(tempfile.gettempdir()) / "p3d_doctor.stl"
    export_stl(Box(10, 10, 10), str(t))
    ok("prueba: crear y exportar un cubo")
except Exception as e:  # noqa: BLE001
    mal(f"no pude crear un cubo de prueba ({e})", "reinstale con instalar.ps1")
print("\nTodo listo." if bien else "\nHay cosas por arreglar (ver arriba).")
sys.exit(0 if bien else 1)

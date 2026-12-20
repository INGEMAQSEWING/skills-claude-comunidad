"""p3d — librería de la skill pieza-3d (EDWIN CNC).

Se usa desde el programa de cada pieza (pieza.py), que se corre con el Python propio de la skill:
    C:\\dev\\pieza3d-env\\Scripts\\python.exe pieza.py

Idea: Claude escribe la pieza en build123d; TODAS las medidas van como variables con nombre al
inicio, marcadas como MEDIDAS (verde, salen del calibrador del usuario) o ESTIMADAS (naranja,
salen de las fotos / proporciones). Al final se llama P.entregar(parte), que:
  1. exporta STEP, STL y 3MF (orientado para imprimir) y, si la pieza es plana, DXF para plasma;
  2. revisa el sólido (cerrado, volumen, paredes finas, voladizos, tamaño de cama);
  3. compara cada medida de control contra el sólido (revisión 1, automática);
  4. dibuja el plano (vistas + tabla verde/naranja) en PNG y PDF;
  5. escribe la ficha de impresión para quien imprima y un informe JSON para Claude.
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# Reglas de partida para FDM (boquilla 0,4 mm). Ver referencia/reglas-fdm.md.
REGLAS = {
    "holgura_eje_gira": 0.20,     # agujero más grande que el eje que gira o desliza
    "holgura_presion": -0.10,     # agujero más chico para ajuste a presión
    "holgura_partes_moviles": 0.30,
    "inserto_m3_agujero": 3.9,
    "pared_min_funcional": 1.6,
    "pared_min_forma": 1.2,
    "voladizo_max_grados": 45.0,
    "cama_mm": (220.0, 220.0, 250.0),   # cama típica (Ender 3 / Prusa / Bambu A1); se avisa si no cabe
}
DENSIDAD = {"PLA": 1.24, "PETG": 1.27, "ASA": 1.07, "ABS": 1.04, "NYLON": 1.14, "TPU": 1.21}
MATERIAL_INFO = {
    "PLA": "Solo para probar la forma o piezas sin carga ni calor: se ablanda cerca de 55 °C.",
    "PETG": "Bueno para piezas funcionales del taller: tenaz, aguanta hasta unos 70 °C.",
    "ASA": "Para piezas al sol o cerca del plasma (hasta unos 90 °C). Necesita impresora cerrada.",
    "ABS": "Aguanta calor (unos 90 °C) pero se tuerce al imprimir; mejor ASA.",
    "NYLON": "Para engranajes, bujes y piezas que rozan o reciben golpes. Hay que secarlo.",
    "TPU": "Para piezas flexibles: topes, empaques, protectores.",
}

BLENDER = __import__("os").environ.get("BLENDER") or __import__("shutil").which("blender") or r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
AQUI = Path(__file__).resolve().parent


@dataclass
class Medida:
    clave: str
    valor: float
    texto: str
    medido: bool               # True = del calibrador (verde); False = estimado (naranja)
    origen: str = ""


@dataclass
class Control:
    clave: str
    esperado: float
    funcion: object
    texto: str
    tol: float = 0.05


@dataclass
class Pieza:
    nombre: str
    descripcion: str = ""
    salida: str | None = None          # carpeta de entrega; por defecto la del programa
    material: str = "PETG"
    tipo: str = "funcional"            # forma | funcional | critica
    cara_abajo: str = "-Z"             # cara que va contra la cama: -Z, +Z, -X, +X, -Y, +Y
    plana: bool = False                # si True también se entrega DXF para la mesa de plasma
    medidas: dict = field(default_factory=dict)
    controles: list = field(default_factory=list)
    notas: list = field(default_factory=list)

    # ---------- medidas ----------
    def medida(self, clave, valor, texto, medido=True, origen=""):
        """Registra una medida y devuelve su valor (para usarlo en el modelo)."""
        self.medidas[clave] = Medida(clave, float(valor), texto, medido, origen or ("calibrador" if medido else "estimada"))
        return float(valor)

    def estimada(self, clave, valor, texto, origen="foto"):
        return self.medida(clave, valor, texto, medido=False, origen=origen)

    def control(self, clave, funcion, texto=None, esperado=None, tol=0.05):
        """Agrega una revisión: funcion(parte) debe dar el valor de la medida `clave`."""
        m = self.medidas.get(clave)
        if esperado is None:
            if m is None:
                raise ValueError(f"No hay medida '{clave}' para controlar")
            esperado = m.valor
        self.controles.append(Control(clave, float(esperado), funcion, texto or (m.texto if m else clave), tol))

    def nota(self, texto):
        self.notas.append(texto)

    # ---------- entrega ----------
    def entregar(self, parte, vistas=True, angulos=None):
        from build123d import export_step, export_stl, Mesher
        base = Path(self.salida) if self.salida else Path(sys.argv[0]).resolve().parent / "salida"
        base.mkdir(parents=True, exist_ok=True)
        nombre = self.nombre
        informe = {"pieza": nombre, "descripcion": self.descripcion, "material": self.material, "tipo": self.tipo}

        # 1. revisión de medidas (antes de exportar: si falla, igual se exporta para mirar)
        filas = []
        ok_medidas = True
        for c in self.controles:
            try:
                real = float(c.funcion(parte))
                dif = real - c.esperado
                bien = abs(dif) <= c.tol
            except Exception as e:  # noqa: BLE001
                real, dif, bien = float("nan"), float("nan"), False
                self.nota(f"No se pudo medir '{c.clave}': {e}")
            ok_medidas &= bien
            filas.append({"clave": c.clave, "texto": c.texto, "esperado": round(c.esperado, 3),
                          "en_el_solido": None if math.isnan(real) else round(real, 3),
                          "diferencia": None if math.isnan(dif) else round(dif, 3), "ok": bool(bien)})
        informe["revision_medidas"] = {"ok": bool(ok_medidas), "controles": filas}

        # 2. exportar (pieza tal como se modeló) y orientada para imprimir
        orientada = orientar(parte, self.cara_abajo)
        export_step(parte, str(base / f"{nombre}.step"))
        export_stl(orientada, str(base / f"{nombre}.stl"), tolerance=0.01, angular_tolerance=0.1)
        try:
            m = Mesher()
            m.add_shape(orientada, linear_deflection=0.01, angular_deflection=0.1)
            m.write(str(base / f"{nombre}.3mf"))
        except Exception as e:  # noqa: BLE001
            self.nota(f"No se pudo escribir el 3MF ({e}); use el STL.")
        if self.plana:
            try:
                exportar_dxf(parte, base / f"{nombre}-plasma.dxf")
            except Exception as e:  # noqa: BLE001
                self.nota(f"No se pudo hacer el DXF: {e}")

        # 3. revisión de impresión sobre la malla orientada
        imp = revisar_malla(base / f"{nombre}.stl", self.tipo)
        informe["revision_impresion"] = imp

        # 4. plano y ficha
        dibujar_plano(parte, self, base / f"{nombre}-plano.png", informe)
        escribir_ficha(self, informe, base / f"{nombre}-ficha.md")

        # 5. vistas 3D con Blender (para comparar con las fotos)
        if vistas:
            try:
                (base / "vistas").mkdir(exist_ok=True)
                modelo = base / "vistas" / "_modelo.stl"      # como se modeló (igual que en las fotos)
                export_stl(parte, str(modelo), tolerance=0.01, angular_tolerance=0.1)
                renders = vistas_blender(modelo, base / "vistas", angulos)
                informe["vistas"] = [str(r) for r in renders]
            except Exception as e:  # noqa: BLE001
                self.nota(f"No se pudieron hacer las vistas 3D: {e}")
        informe["notas"] = self.notas
        informe["medidas"] = [vars(m) for m in self.medidas.values()]
        (base / f"{nombre}-informe.json").write_text(json.dumps(informe, indent=2, ensure_ascii=False), encoding="utf-8")
        resumen(informe, base)
        return informe


# ====================== utilidades de medición sobre el sólido ======================
def caja(parte):
    """(largo X, ancho Y, alto Z) del sólido."""
    b = parte.bounding_box()
    return (b.size.X, b.size.Y, b.size.Z)


def cilindros(parte):
    """Lista de caras cilíndricas: dict(diametro, centro(x,y,z), eje(x,y,z), interior)."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    from OCP.TopAbs import TopAbs_REVERSED
    out = []
    for f in parte.faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() != GeomAbs_Cylinder:
            continue
        cyl = s.Cylinder()
        ax = cyl.Axis()
        loc, d = ax.Location(), ax.Direction()
        c = f.center()
        # punto del eje más cercano al centro de la cara
        p = np.array([loc.X(), loc.Y(), loc.Z()]); v = np.array([d.X(), d.Y(), d.Z()])
        q = np.array([c.X, c.Y, c.Z]); t = np.dot(q - p, v)
        centro = p + t * v
        # interior (agujero) si la normal de la cara apunta hacia el eje
        n = f.normal_at(c)
        hacia_eje = centro - q
        interior = float(np.dot([n.X, n.Y, n.Z], hacia_eje)) > 0
        out.append({"diametro": 2 * cyl.Radius(), "centro": tuple(centro), "eje": tuple(v), "interior": interior})
    return out


def agujeros(parte, minimo=0.5):
    """Agujeros (cilindros interiores) sin repetir: [(diametro, centro)]."""
    vistos = []
    for c in cilindros(parte):
        if not c["interior"] or c["diametro"] < minimo:
            continue
        if any(abs(c["diametro"] - d) < 1e-3 and np.linalg.norm(np.array(c["centro"][:2]) - np.array(k[:2])) < 1e-3 for d, k in vistos):
            continue
        vistos.append((c["diametro"], c["centro"]))
    return vistos


def agujero_cerca(parte, punto, interior=True):
    """Diámetro del cilindro (agujero o eje) cuyo eje pasa más cerca de `punto` (x, y, z)."""
    p = np.array(punto, dtype=float)
    mejor, dist = None, 1e18
    for c in cilindros(parte):
        if c["interior"] != interior:
            continue
        a, v = np.array(c["centro"]), np.array(c["eje"])
        d = np.linalg.norm(np.cross(p - a, v))
        if d < dist:
            mejor, dist = c, d
    if mejor is None:
        raise ValueError("no encontré ningún cilindro")
    return mejor["diametro"]


def distancia_centros(parte, p1, p2):
    """Distancia entre los ejes de los agujeros más cercanos a p1 y p2 (en el plano XY)."""
    def eje(p):
        p = np.array(p, dtype=float); mejor, dist = None, 1e18
        for c in cilindros(parte):
            if not c["interior"]:
                continue
            a, v = np.array(c["centro"]), np.array(c["eje"])
            d = np.linalg.norm(np.cross(p - a, v))
            if d < dist:
                mejor, dist = a, d
        return mejor
    a, b = eje(p1), eje(p2)
    return float(np.linalg.norm((a - b)[:2]))


def espesor(parte, punto, direccion):
    """Espesor de material atravesando desde `punto` en `direccion` (ray cast sobre la malla)."""
    import trimesh
    from build123d import export_stl
    import tempfile
    t = Path(tempfile.gettempdir()) / "p3d_espesor.stl"
    export_stl(parte, str(t), tolerance=0.005)
    m = trimesh.load(t)
    o = np.array(punto, float) - np.array(direccion, float) * 1000
    hits, _, _ = m.ray.intersects_location([o], [direccion])
    if len(hits) < 2:
        raise ValueError("el rayo no atraviesa la pieza")
    d = sorted(np.linalg.norm(hits - o, axis=1))
    return float(d[1] - d[0])


# ====================== orientación, DXF ======================
def orientar(parte, cara_abajo):
    """Gira la pieza para que `cara_abajo` quede contra la cama y la apoya en z = 0."""
    from build123d import Axis, Pos
    giros = {"-Z": None, "+Z": (Axis.X, 180), "-X": (Axis.Y, -90), "+X": (Axis.Y, 90), "-Y": (Axis.X, 90), "+Y": (Axis.X, -90)}
    g = giros.get(cara_abajo)
    p = parte if g is None else parte.rotate(*g)
    b = p.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * p


def exportar_dxf(parte, ruta):
    """Contorno de una pieza plana (corte a media altura en Z) para la mesa de plasma."""
    from build123d import ExportDXF, Plane, Unit, section
    b = parte.bounding_box()
    corte = section(parte, Plane.XY.offset((b.min.Z + b.max.Z) / 2))
    exp = ExportDXF(unit=Unit.MM)
    exp.add_layer("CORTE")
    exp.add_shape(corte, layer="CORTE")
    exp.write(str(ruta))


# ====================== revisión de impresión ======================
def revisar_malla(stl, tipo):
    import trimesh
    m = trimesh.load(stl)
    r = {"cerrada": bool(m.is_watertight), "volumen_cm3": round(float(m.volume) / 1000, 3),
         "caja_mm": [round(float(x), 2) for x in m.extents]}
    cama = REGLAS["cama_mm"]
    r["cabe_en_cama"] = bool(all(e <= c for e, c in zip(sorted(m.extents[:2]) + [m.extents[2]], sorted(cama[:2]) + [cama[2]])))
    # voladizos: caras que miran hacia abajo más de 45° y que no están en la cama
    n = m.face_normals; z = m.triangles_center[:, 2]
    lim = -math.cos(math.radians(90 - REGLAS["voladizo_max_grados"]))
    vol = (n[:, 2] < lim) & (z > 0.3)
    r["voladizo_mm2"] = round(float(m.area_faces[vol].sum()), 1)
    r["necesita_soportes"] = r["voladizo_mm2"] > 25
    # paredes finas: desde puntos de la superficie, rayo hacia adentro hasta la otra cara
    try:
        pts, idx = trimesh.sample.sample_surface_even(m, 3000)
        dirs = -m.face_normals[idx]
        origen = pts + dirs * 1e-3
        locs, ray_i, _ = m.ray.intersects_location(origen, dirs, multiple_hits=False)
        if len(locs):
            d = np.linalg.norm(locs - origen[ray_i], axis=1)
            d = d[d > 0.05]
            r["pared_min_mm"] = round(float(np.percentile(d, 1)), 2) if len(d) else None
    except Exception:  # noqa: BLE001
        r["pared_min_mm"] = None
    minimo = REGLAS["pared_min_funcional"] if tipo != "forma" else REGLAS["pared_min_forma"]
    r["pared_ok"] = r.get("pared_min_mm") is None or r["pared_min_mm"] >= minimo - 0.05
    r["pared_regla_mm"] = minimo
    return r


# ====================== plano ======================
def _vista(ax, parte, origen, arriba, titulo):
    from build123d import Vector
    try:
        vis, ocu = parte.project_to_viewport(origen, viewport_up=arriba, look_at=(0, 0, 0))
    except TypeError:
        vis, ocu = parte.project_to_viewport(origen, arriba, (0, 0, 0))
    for edges, estilo in ((ocu, dict(color="#9a9a9a", lw=0.6, ls=(0, (3, 2)))), (vis, dict(color="#1d1d1b", lw=1.1))):
        for e in edges:
            pts = [e @ (i / 40) for i in range(41)]
            ax.plot([p.X for p in pts], [p.Y for p in pts], **estilo)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(titulo, fontsize=10, loc="left")


def dibujar_plano(parte, P, ruta, informe):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from build123d import Pos
    c = parte.bounding_box().center()
    q = Pos(-c.X, -c.Y, -c.Z) * parte
    L = max(q.bounding_box().size.X, q.bounding_box().size.Y, q.bounding_box().size.Z) * 10
    fig = plt.figure(figsize=(11.7, 8.3))   # A4 horizontal
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1], width_ratios=[1, 1, 1.05])
    _vista(fig.add_subplot(gs[0, 0]), q, (0, -L, 0), (0, 0, 1), "Frente")
    _vista(fig.add_subplot(gs[0, 1]), q, (L, 0, 0), (0, 0, 1), "Lado derecho")
    _vista(fig.add_subplot(gs[1, 0]), q, (0, 0, L), (0, 1, 0), "Arriba")
    _vista(fig.add_subplot(gs[1, 1]), q, (L, -L, L * 0.8), (0, 0, 1), "Isométrica")
    ax = fig.add_subplot(gs[:, 2]); ax.axis("off")
    x, y = 0.0, 0.98
    ax.text(x, y, P.nombre.upper(), fontsize=13, weight="bold", va="top"); y -= 0.05
    if P.descripcion:
        ax.text(x, y, P.descripcion[:70], fontsize=8.5, va="top", color="#5b5a55"); y -= 0.05
    sx, sy, sz = caja(parte)
    ax.text(x, y, f"Caja: {sx:.1f} × {sy:.1f} × {sz:.1f} mm", fontsize=9, va="top"); y -= 0.05
    ax.text(x, y, "MEDIDAS", fontsize=9.5, weight="bold", va="top"); y -= 0.04
    for m in P.medidas.values():
        color = "#1f7a32" if m.medido else "#d06a00"
        ax.text(x, y, f"{m.clave}  {m.valor:g} mm  {m.texto[:42]}", fontsize=8.3, va="top", color=color); y -= 0.033
        if y < 0.2:
            ax.text(x, y, "…", fontsize=8); break
    y -= 0.02
    ax.text(x, y, "verde = medida con calibrador · naranja = estimada", fontsize=7.5, va="top", color="#5b5a55"); y -= 0.05
    rm = informe["revision_medidas"]
    ax.text(x, y, f"Revisión de medidas: {'OK' if rm['ok'] else 'REVISAR'}", fontsize=9, va="top",
            color="#1f7a32" if rm["ok"] else "#c8321e", weight="bold"); y -= 0.04
    ax.text(x, y, f"Material: {P.material} · Tipo: {P.tipo} · Cara a la cama: {P.cara_abajo}", fontsize=8, va="top")
    fig.text(0.01, 0.01, "Hecho con la skill pieza-3d v1.0 · EDWIN CNC", fontsize=7, color="#5b5a55")
    fig.tight_layout()
    fig.savefig(ruta, dpi=130)
    fig.savefig(str(ruta).replace(".png", ".pdf"))
    plt.close(fig)


# ====================== ficha de impresión ======================
def escribir_ficha(P, informe, ruta):
    imp = informe["revision_impresion"]
    mat = P.material.upper()
    gramos = imp["volumen_cm3"] * DENSIDAD.get(mat, 1.25)
    func = P.tipo != "forma"
    lineas = [
        f"# Ficha de impresión: {P.nombre}",
        "",
        P.descripcion,
        "",
        "## Archivos",
        f"- `{P.nombre}.stl` y `{P.nombre}.3mf`: ya vienen **orientados para imprimir** (la cara {P.cara_abajo} va contra la cama).",
        f"- `{P.nombre}.step`: para abrirla o modificarla en un programa de CAD.",
        f"- `{P.nombre}-plano.pdf`: medidas (verde = medidas con calibrador, naranja = estimadas).",
    ]
    if P.plana:
        lineas.append(f"- `{P.nombre}-plasma.dxf`: contorno en mm para cortarla en lámina en la mesa de plasma.")
    lineas += [
        "",
        "## Cómo imprimir (boquilla 0,4 mm)",
        f"- **Material:** {mat}. {MATERIAL_INFO.get(mat, '')}",
        f"- **Altura de capa:** {'0,2 mm' if func else '0,2 a 0,28 mm'}",
        f"- **Perímetros (paredes):** {'4' if func else '2 a 3'}",
        f"- **Capas arriba / abajo:** {'5 / 5' if func else '4 / 4'}",
        f"- **Relleno:** {'40 % giroide' if P.tipo == 'funcional' else '60 % o más, giroide' if P.tipo == 'critica' else '15 %'}",
        f"- **Soportes:** {'SÍ, hay voladizos de más de 45° (' + str(imp['voladizo_mm2']) + ' mm²)' if imp['necesita_soportes'] else 'no hacen falta'}",
        f"- **Peso aproximado:** {gramos:.0f} g de {mat} · volumen {imp['volumen_cm3']} cm³",
        f"- **Tamaño:** {imp['caja_mm'][0]} × {imp['caja_mm'][1]} × {imp['caja_mm'][2]} mm {'(cabe en una cama de 220 × 220)' if imp['cabe_en_cama'] else '(**OJO: no cabe en una cama de 220 × 220**)'}",
        "",
        "## Antes de imprimir la pieza completa",
        "Si la pieza encaja con otras (ejes, tornillos, rodamientos), imprima primero `cupon-holguras.stl` (10-20 min) con la",
        "misma máquina y material, y pruebe el encaje. Si queda apretado o flojo, avise para ajustar la holgura.",
        "",
        "## Revisión automática",
        f"- Sólido cerrado: {'sí' if imp['cerrada'] else '**NO**'}",
        f"- Pared más delgada: {imp.get('pared_min_mm')} mm (regla: {imp['pared_regla_mm']} mm o más) → {'OK' if imp['pared_ok'] else '**revisar**'}",
        f"- Medidas contra el sólido: {'OK' if informe['revision_medidas']['ok'] else '**revisar**'}",
    ]
    if P.notas:
        lineas += ["", "## Notas"] + [f"- {n}" for n in P.notas]
    lineas += ["", "---", "Hecho con la skill pieza-3d v1.0 · EDWIN CNC"]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


# ====================== vistas 3D con Blender ======================
def vistas_blender(stl, carpeta, angulos=None):
    """Renders del STL desde varios ángulos (azimut, elevación en grados). Devuelve las rutas PNG."""
    import subprocess
    carpeta = Path(carpeta).resolve(); carpeta.mkdir(parents=True, exist_ok=True)
    stl = Path(stl).resolve()
    angulos = angulos or [("iso", 35, 30), ("frente", 0, 0), ("lado", 90, 0), ("arriba", 0, 89), ("atras-iso", 215, 30)]
    trabajo = {"stl": str(stl), "salida": str(carpeta), "angulos": angulos}
    j = carpeta / "trabajo.json"; j.write_text(json.dumps(trabajo), encoding="utf-8")
    if not Path(BLENDER).exists():
        raise FileNotFoundError("No encontré Blender 5.3")
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(AQUI / "vistas_blender.py"), "--", str(j)],
                       capture_output=True, text=True, timeout=600)
    pngs = sorted(carpeta.glob("*.png"))
    if not pngs:
        raise RuntimeError(r.stdout[-800:] + r.stderr[-800:])
    return pngs


def resumen(informe, base):
    rm, imp = informe["revision_medidas"], informe["revision_impresion"]
    print("=" * 60)
    print(f"PIEZA: {informe['pieza']}  →  {base}")
    print(f"Medidas: {'OK' if rm['ok'] else 'REVISAR'}")
    for c in rm["controles"]:
        print(f"   {'✓' if c['ok'] else '✗'} {c['clave']}: esperado {c['esperado']}  sólido {c['en_el_solido']}  ({c['texto']})")
    print(f"Sólido cerrado: {imp['cerrada']} · pared mín {imp.get('pared_min_mm')} mm · voladizo {imp['voladizo_mm2']} mm² · cabe en cama: {imp['cabe_en_cama']}")
    for n in informe.get("notas", []):
        print("   nota:", n)
    print("=" * 60)

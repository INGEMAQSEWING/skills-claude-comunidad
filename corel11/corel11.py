"""Ayudante para manejar CorelDRAW 11 (2002) desde Python con pywin32.

Uso:  import sys, pathlib; sys.path.insert(0, str(pathlib.Path.home() / ".claude/skills/corel11")); import corel11 as c
Reglas: trabajar SIEMPRE sobre una copia (abrir_copia). Unidades del documento: se fijan en milimetros.
Probado 2026-11-15 con CorelDRAW 11.633 (Python 3.10 64 bits + pywin32 contra coreldrw.exe 32 bits).
"""
import os, re, shutil, datetime
from win32com.client import gencache

# Filtros de exportacion de Corel 11 (cdrFilter)
FILTROS = {".png": 802, ".jpg": 774, ".jpeg": 774, ".dxf": 1296, ".eps": 1289,
           ".ai": 1305, ".svg": 1345, ".svgz": 1347}
MM = 3  # cdrMillimeter (cdrUnit; 1 = pulgadas)
TIPOS = {1: "rectangulo", 2: "elipse", 3: "curva", 4: "poligono", 5: "imagen", 6: "texto", 7: "grupo"}
ARRIBA_IZQ = 3  # cdrTopLeft (ReferencePoint)

_app = None


def app():
    """Conecta con CorelDRAW 11 (lo abre si no esta abierto)."""
    global _app
    if _app is None:
        _app = gencache.EnsureDispatch("CorelDRAW.Application.11")
        _app.Visible = True
    return _app


def abrir_copia(origen, carpeta_salida=None, sufijo="claude"):
    """Copia el .CDR (nunca toca el original) y abre la copia. Devuelve (doc, ruta_copia)."""
    base, ext = os.path.splitext(os.path.basename(origen))
    carpeta = carpeta_salida or os.path.dirname(origen)
    sello = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    copia = os.path.join(carpeta, f"{base} - {sufijo} {sello}{ext}")
    shutil.copy2(origen, copia)
    doc = app().OpenDocument(copia)
    doc.Unit = MM
    doc.ReferencePoint = ARRIBA_IZQ
    return doc, copia


def nuevo(ancho_mm=210, alto_mm=297):
    doc = app().CreateDocument()
    doc.Unit = MM
    doc.ReferencePoint = ARRIBA_IZQ
    doc.ActivePage.SetSize(ancho_mm, alto_mm)
    return doc


def formas(doc, pagina=None):
    """Lista las formas de la pagina: dict con indice, tipo, nombre, x, y (arriba-izq), ancho, alto, texto."""
    pg = doc.Pages(pagina) if pagina else doc.ActivePage
    out = []
    for i, s in enumerate(pg.Shapes, 1):
        d = {"i": i, "tipo": TIPOS.get(s.Type, s.Type),"nombre": s.Name, "x": s.PositionX, "y": s.PositionY,
             "ancho": s.SizeWidth, "alto": s.SizeHeight}
        try:
            if s.Type == 6:  # cdrTextShape
                d["texto"] = s.Text.Story.Text
        except Exception:
            pass
        out.append(d)
    return out


def caja(s):
    """(x, y, ancho, alto) de una forma, con x,y de la esquina inferior izquierda (GetBoundingBox)."""
    return tuple(s.GetBoundingBox())


def mover(s, x_mm, y_mm):
    s.PositionX = x_mm
    s.PositionY = y_mm


def tamano(s, ancho_mm=None, alto_mm=None, proporcional=True):
    w, h = s.SizeWidth, s.SizeHeight
    if ancho_mm and alto_mm:
        s.SetSize(ancho_mm, alto_mm)
    elif ancho_mm:
        s.SetSize(ancho_mm, h * ancho_mm / w if proporcional else h)
    elif alto_mm:
        s.SetSize(w * alto_mm / h if proporcional else w, alto_mm)


def repetir_en_rejilla(s, columnas, filas, sep_x_mm=0, sep_y_mm=0, x0=None, y0=None):
    """Duplica la forma en una rejilla (como Paso y repetir). Devuelve la lista de formas (incluye la original)."""
    w, h = s.SizeWidth, s.SizeHeight
    x0 = s.PositionX if x0 is None else x0
    y0 = s.PositionY if y0 is None else y0
    hechas = []
    for f in range(filas):
        for c in range(columnas):
            t = s if (f == 0 and c == 0) else s.Duplicate()
            t.PositionX = x0 + c * (w + sep_x_mm)
            t.PositionY = y0 - f * (h + sep_y_mm)
            hechas.append(t)
    return hechas


def reemplazar_texto(doc, buscar, poner, regex=False):
    """Reemplaza texto en todas las formas de texto del documento. Devuelve cuantas cambio."""
    n = 0
    for pg in doc.Pages:
        for s in pg.Shapes:
            try:
                if s.Type != 6:
                    continue
                t = s.Text.Story.Text
                nuevo_t = re.sub(buscar, poner, t) if regex else t.replace(buscar, poner)
                if nuevo_t != t:
                    s.Text.Story.Text = nuevo_t
                    n += 1
            except Exception:
                pass
    return n


def rectangulo(doc, x, y, ancho, alto, cmyk=None):
    """Rectangulo con esquina arriba-izq en (x, y) mm."""
    capa = doc.ActivePage.ActiveLayer
    r = capa.CreateRectangle(x, y, x + ancho, y - alto)
    if cmyk:
        rellenar(r, cmyk)
    return r


def rellenar(s, cmyk):
    """Relleno uniforme CMYK (0-100 cada uno)."""
    s.Fill.ApplyUniformFill(app().CreateCMYKColor(*cmyk))


def contorno(s, grosor_mm=None, cmyk=None, quitar=False):
    if quitar:
        s.Outline.Width = 0
        return
    if grosor_mm is not None:
        s.Outline.Width = grosor_mm
    if cmyk:
        s.Outline.Color = app().CreateCMYKColor(*cmyk)


def texto(doc, x, y, contenido, tam_pt=None, fuente=None):
    t = doc.ActivePage.ActiveLayer.CreateArtisticText(x, y, contenido)
    if fuente:
        t.Text.Story.Font = fuente
    if tam_pt:
        t.Text.Story.Size = tam_pt
    return t


def exportar(doc, ruta, dpi=300, pagina=1):
    """Exporta la pagina a PNG/JPG/DXF/EPS/AI/SVG segun la extension. PDF -> usar pdf()."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".pdf":
        return pdf(doc, ruta)
    a = app()
    o = a.CreateStructExportOptions()
    if ext in (".png", ".jpg", ".jpeg"):
        o.ResolutionX = dpi
        o.ResolutionY = dpi
        o.AntiAliasingType = 1
    pal = a.CreateStructPaletteOptions()
    if os.path.exists(ruta):
        os.remove(ruta)
    doc.Export(ruta, FILTROS[ext], pagina, o, pal)  # Range 1 = pagina actual
    return os.path.getsize(ruta)


def pdf(doc, ruta):
    if os.path.exists(ruta):
        os.remove(ruta)
    doc.PublishToPDF(ruta)
    return os.path.getsize(ruta)


def guardar_como(doc, ruta):
    o = app().CreateStructSaveAsOptions()
    doc.SaveAs(ruta, o)
    return os.path.getsize(ruta)


def guardar(doc):
    doc.Save()


def cerrar(doc):
    vaciar_portapapeles()  # definido abajo; evita el aviso del portapapeles
    doc.Close()


# ---------------------------------------------------------------------------
# Agregado 2026-11-18
# ---------------------------------------------------------------------------

FILTROS_IMPORTAR = {".svg": 1345, ".png": 802, ".jpg": 774, ".jpeg": 774,
                    ".dxf": 1296, ".eps": 1289, ".ai": 1305}


def importar(doc, ruta, x_mm=None, y_mm=None):
    """Importa SVG/PNG/JPG/DXF/EPS/AI a la capa activa. Devuelve la forma importada.
    (Corel 11 SOLO acepta Import si se pasa CreateStructImportOptions(), igual que Export.)"""
    ext = os.path.splitext(ruta)[1].lower()
    a = app()
    doc.Activate()
    doc.ActiveLayer.Import(ruta, FILTROS_IMPORTAR[ext], a.CreateStructImportOptions())
    s = a.ActiveSelection
    if x_mm is not None:
        s.PositionX = x_mm
    if y_mm is not None:
        s.PositionY = y_mm
    return s


def _portapapeles_texto(contenido):
    import win32clipboard as wc
    wc.OpenClipboard()
    try:
        wc.EmptyClipboard()
        wc.SetClipboardData(wc.CF_TEXT, contenido.encode("cp1252"))
    finally:
        wc.CloseClipboard()


def vaciar_portapapeles():
    """Evita el aviso de Corel al cerrar ('desea conservar el portapapeles'); si sale, responder No."""
    import win32clipboard as wc
    try:
        wc.OpenClipboard()
        wc.EmptyClipboard()
        wc.CloseClipboard()
    except Exception:
        pass


def texto_especial(doc, x, y, contenido, tam_pt=None, fuente=None, curvas=True):
    """Texto con ® © ñ tildes. Por COM Corel 11 los DAÑA: se pega por el portapapeles (CF_TEXT cp1252)
    y se pasa a curvas para que la imprenta lo vea igual sin la fuente. Devuelve la forma."""
    a = app()
    doc.Activate()
    _portapapeles_texto(contenido)
    doc.ActiveLayer.Paste()
    t = a.ActiveSelection.Shapes(1) if a.ActiveSelection.Shapes.Count else a.ActiveShape
    if fuente:
        t.Text.Story.Font = fuente
    if tam_pt:
        t.Text.Story.Size = tam_pt
    t.PositionX = x
    t.PositionY = y
    vaciar_portapapeles()
    if curvas:
        t.ConvertToCurves()
        t = a.ActiveShape or t
    return t


def vectorizar(imagen, svg_salida, colores=18, detalle=1.0, area_min=4, fondo_blanco=False):
    """Calco propio con OpenCV (sin instalar nada): reduce a N colores y dibuja cada color como
    contornos rellenos en un SVG que Corel 11 importa con importar().
    detalle: tolerancia de simplificacion en pixeles (mas alto = menos nodos).
    fondo_blanco=True no dibuja el color mas claro si es casi blanco."""
    import cv2, numpy as np
    img = cv2.imdecode(np.fromfile(imagen, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"No pude leer la imagen: {imagen}")
    h, w = img.shape[:2]
    datos = img.reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, etiquetas, centros = cv2.kmeans(datos, colores, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    etiquetas = etiquetas.reshape(h, w)
    centros = centros.astype(np.uint8)
    # orden: primero el color que mas ocupa (queda al fondo)
    orden = np.argsort(-np.bincount(etiquetas.ravel(), minlength=colores))
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    usados = 0
    for k in orden:
        b, g, r = (int(v) for v in centros[k])
        if fondo_blanco and min(r, g, b) > 240:
            continue
        mascara = (etiquetas == k).astype(np.uint8) * 255
        mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        conts, _ = cv2.findContours(mascara, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        d = []
        for c in conts:
            if cv2.contourArea(c) < area_min:
                continue
            c = cv2.approxPolyDP(c, detalle, True).reshape(-1, 2)
            if len(c) < 3:
                continue
            d.append("M" + " L".join(f"{x} {y}" for x, y in c) + " Z")
        if d:
            usados += 1
            partes.append(f'<path fill="#{r:02x}{g:02x}{b:02x}" fill-rule="evenodd" d="{" ".join(d)}"/>')
    partes.append("</svg>")
    with open(svg_salida, "w", encoding="utf-8") as f:
        f.write("\n".join(partes))
    return {"colores": usados, "ancho_px": w, "alto_px": h, "bytes": os.path.getsize(svg_salida)}

---
name: corel11
description: Manejar CorelDRAW 11 (2002) desde Python — abrir .CDR, leer y medir formas en mm, mover/duplicar/acomodar en rejilla, reemplazar textos, rellenos, crear figuras y texto, y EXPORTAR a PNG/JPG/PDF/DXF/EPS/AI/SVG o Guardar como. Úsala siempre que el usuario pida algo con CorelDRAW, archivos .CDR, diseños para imprimir, cortar (plotter/láser/plasma DXF) o trabajos repetitivos de diseño en Corel.
---

# CorelDRAW 11 por automatización

Probada con **CorelDRAW 11** (versión 11.633, en `C:\Program Files (x86)\Corel\Corel Graphics 11`).
Varios conectores MCP de la comunidad piden X6 o más nuevo; esta skill cubre el Corel 11.

## Reglas
1. **Nunca tocar el original.** Usar siempre `abrir_copia()`: crea `"<nombre> - claude <fecha>.CDR"` al lado y abre esa copia.
2. Medidas en **milímetros**, punto de referencia **arriba-izquierda** (lo fija `abrir_copia`/`nuevo`).
3. Al terminar, **mostrar el resultado**: exportar un PNG de vista previa (dpi 40-100) y mirarlo con Read antes de decir que quedó.
4. Explicar en español sencillo, sin jerga.
5. Si Corel está abierto con trabajo del usuario sin guardar, avisar antes de cerrar documentos.

## Cómo usar
Python de Windows con pywin32 (`py -m pip install pywin32`). Para `vectorizar()` también `opencv-python` y `numpy`. Probado con Python 3.10.

```python
import sys, pathlib; sys.path.insert(0, str(pathlib.Path.home() / ".claude/skills/corel11"))
import corel11 as c
doc, copia = c.abrir_copia(r"C:\ruta\archivo.CDR")
for f in c.formas(doc): print(f)          # tipo, x, y, ancho, alto (mm), texto
s = doc.ActivePage.Shapes(1)
c.repetir_en_rejilla(s, columnas=1, filas=10, sep_y_mm=2)
c.reemplazar_texto(doc, "2025", "2026")
c.exportar(doc, r"...\vista.png", dpi=60)  # .png .jpg .dxf .eps .ai .svg
c.pdf(doc, r"...\salida.pdf")
c.guardar(doc)                              # guarda la COPIA
c.cerrar(doc)
```

Funciones en `corel11.py`: `app, abrir_copia, nuevo, formas, caja, mover, tamano, repetir_en_rejilla, reemplazar_texto, rectangulo, texto, rellenar, contorno, exportar, pdf, guardar_como, guardar, cerrar`, `importar, texto_especial, vectorizar, vaciar_portapapeles`.

```python
c.vectorizar(r"...\dibujo.png", r"...\dibujo.svg", colores=18, detalle=1.0, fondo_blanco=True)  # calco sin instalar nada
s = c.importar(doc, r"...\dibujo.svg", x_mm=10, y_mm=45)      # SVG/PNG/JPG/DXF/EPS/AI
t = c.texto_especial(doc, 200, 40, "Mi Marca®", tam_pt=24, fuente="Arial")  # ® © ñ tildes, queda en curvas
```

Para lo que no cubra, usar el objeto COM directo (`c.app()`, `doc.ActivePage.Shapes`, etc.).

## Lo que se aprendió (no repetir errores)
- Con VBScript/JScript Export y SaveAs fallaban. Con pywin32 **funcionan si se pasan TODOS los objetos de opciones**: `Export(ruta, filtro, 1, app.CreateStructExportOptions(), app.CreateStructPaletteOptions())` y `SaveAs(ruta, app.CreateStructSaveAsOptions())`. Pasar `None`/`Empty` da "tipos no coinciden".
- `doc.Unit`: 1 = pulgadas, **3 = mm**. Tipos de forma: 1 rect, 2 elipse, 3 curva, 4 polígono, 5 imagen, 6 texto, 7 grupo.
- Relleno: `s.Fill.ApplyUniformFill(app.CreateCMYKColor(c,m,y,k))` (CMYKAssign no aplica).
- Filtros: PNG 802, JPG 774, DXF 1296, EPS 1289, AI 1305, SVG 1345. PDF con `doc.PublishToPDF(ruta)`.
- Impresora predeterminada debe ser "Microsoft Print to PDF" (si no, Corel 11 se cae).
- PositionY crece hacia ARRIBA (y de la hoja = alto de la página arriba).
- **Importar** también exige opciones: `doc.ActiveLayer.Import(ruta, filtro, app.CreateStructImportOptions())` (lo hace `importar()`).
- **Textos con ® © ñ tildes**: por COM Corel 11 los daña. Usar `texto_especial()` (pega por portapapeles CF_TEXT cp1252 y pasa a curvas).
- **Aviso del portapapeles** al cerrar Corel: `cerrar()` ya vacía el portapapeles; si igual sale, responder **No**.
- **Vectorizar**: `vectorizar()` usa OpenCV. Un logo a color salió bien con 18 colores; un patrón gris, con 7.
- Archivos grandes (20-40 MB) en un PC de 8 GB: cerrar otros programas antes.

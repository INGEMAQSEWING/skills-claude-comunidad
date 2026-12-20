---
name: pieza-3d
description: Ingeniería inversa de piezas mecánicas para impresión 3D por filamento (FDM). Úsala cuando el usuario quiera copiar, reponer, rediseñar o modelar en 3D una pieza mecánica a partir de FOTOS, un VIDEO de cómo funciona, un dibujo o unas medidas, y obtener el STL/3MF/STEP para imprimirla (o el DXF si es plana para la mesa de plasma). También para "hacer un repuesto", "sacar el 3D de esta pieza", "modelar este soporte/engranaje/buje/tapa", "cupón de holguras". Pide las medidas reales con calibrador para dar escala; nunca inventa medidas críticas.
---

# pieza-3d · Ingeniería inversa para impresión 3D (EDWIN CNC)

Claude hace de **ingeniero**: mira, entiende, pregunta, dibuja la pieza en código y se revisa.
El usuario hace de **metrólogo**: toma fotos y mide con calibrador lo que se le pide.
**Los números que encajan salen siempre del calibrador o de un catálogo, nunca de lo que la IA cree ver.**
Hablar en español sencillo, sin jerga (o explicándola). Se entregan los
archivos para imprimir en casa o en un servicio (el laminado y el código G salen de su propio programa).

## Herramientas
La primera vez, correr `scripts\instalar.ps1`. Blender es opcional (vistas 3D): se busca en la variable `BLENDER`, en el PATH o en su carpeta normal.
- Python propio: `C:\dev\pieza3d-env\Scripts\python.exe` (Python 3.12 con build123d, bd_warehouse, trimesh,
  manifold3d, OpenCV, matplotlib). Si algo falla: `python scripts\doctor.py`; reinstalar: `scripts\instalar.ps1`.
- Librería de la skill: `scripts\p3d.py` (medidas verde/naranja, controles, exportar, revisar, plano, ficha, vistas).
- `scripts\vistas_blender.py` (lo llama p3d: vistas 3D con Blender 5.3 para comparar con las fotos).
- `scripts\cuadros_video.py VIDEO [CARPETA] [N]`: fotogramas nítidos + mosaico + diferencias (qué se mueve).
- `scripts\cupon_holguras.py CARPETA [DIAMETRO]`: plaquita de prueba de encajes.
- `plantilla\pieza.py`: punto de partida de cada pieza.
- Referencias: `referencia\reglas-fdm.md`, `referencia\que-medir.md`, `referencia\diccionario-formas.md`.

## Dónde se guarda cada pieza
En la carpeta que elija el usuario, por ejemplo `Documentos\Piezas 3D\<nombre-de-la-pieza>\`:
- `entrada\` fotos y videos del usuario · `pieza.py` el programa · `salida\` lo que se entrega.

## El proceso (seguir en orden)

### 1. Recibir fotos (y video si se mueve)
Pedir de 3 a 6 fotos: frente, lado, arriba, a 45°, el detalle de lo que encaja y cualquier código grabado
(por ejemplo "608", "M8", "6202"). Con una referencia al lado (calibrador abierto, regla, o una moneda de
$1.000 = 26,7 mm). Si la pieza se mueve: video de 10-20 s moviendo **una sola unión a la vez**; correr
`cuadros_video.py` y mirar `mosaico.png` y los `dif_XX.png` (lo claro es lo que se movió).
Mirar cada foto con la herramienta Read (es una imagen).

### 2. Entender (antes de medir nada)
- Escribir una **tabla de piezas y uniones**: qué es fijo, qué gira, qué desliza, sobre qué eje.
- Reconocer **piezas estándar** (rodamiento, tornillo, engranaje, polea GT2, perfil): esas NO se modelan
  a ojo, salen del catálogo (bd_warehouse o tablas ISO de `referencia\que-medir.md`).
- **Clasificar la pieza**: *forma* (decorativa, sin carga) · *funcional* (encaja, aguanta algo) ·
  *crítica* (frenos, cargas colgadas, calor, seguridad). Para *crítica*: avisar con claridad que una pieza
  impresa puede fallar y recomendar hacerla en metal (la mesa de plasma) o comprar la original.
- Contar dientes, agujeros, nervios: **decir el número y pedir confirmación** (la IA cuenta mal los dientes).

### 3. Pedir las medidas (UNA sola tanda, de 3 a 8)
Devolver una lista corta con letras A, B, C… y, si ayuda, una foto marcada. Orden (ver `referencia\que-medir.md`):
0. Códigos grabados y conteos. 1. Una medida total (escala y control). 2. Medidas que encajan: diámetros de
ejes y agujeros, distancia entre centros, espesores, profundidades que no se ven, paso de rosca, diámetro
exterior del engranaje. 3. Uso: carga, temperatura, sol, cerca del plasma, material original.
Reglas: redondear a la medida de diseño (43,97 → 44); detectar si se diseñó en pulgadas (la unidad que da
números redondos es la original); si dos datos no cuadran por más de 2 %, preguntar.
Lo que no es crítico se **estima** de las fotos por proporción contra una medida real (queda naranja).

### 4. Plano de aprobación (antes de entregar)
Correr el programa una vez y mostrar `salida\<nombre>-plano.png`: verde = medido, naranja = estimado.
Preguntar: "¿Está bien o corrijo algún número?". Con un "sí" se sigue.

### 5. Modelar (copiar `plantilla\pieza.py` a la carpeta de la pieza)
- build123d. **Todas las medidas arriba, con nombre**, usando `P.medida(...)` (calibrador) o `P.estimada(...)`.
- Primero lo que encaja con otras piezas, al final lo decorativo.
- Holguras de `REGLAS` en p3d (ver `referencia\reglas-fdm.md`): eje que gira +0,2 mm; a presión −0,1 mm;
  partes móviles 0,3 mm; paso libre de tornillo Mx = x + 0,5 mm; inserto M3 → agujero 3,9 mm.
- Piezas estándar desde `bd_warehouse` (bearing, fastener, gear, thread, pipe, flange, sprocket…).
- Engranajes: módulo = diámetro exterior ÷ (dientes + 2); debe dar un número redondo (1; 1,25; 1,5; 2…).
- Elegir `cara_abajo` (la cara plana más grande que no quede con voladizos y que haga que la fuerza no separe
  las capas) y `material`. Si la pieza es plana (una sola lámina), `plana=True` para entregar también el DXF.

### 6. Revisión 1: los números (automática)
Agregar `P.control("A", lambda p: ...)` para CADA medida del calibrador **y para cada agujero que se vea en las fotos** (la prueba del 22-nov mostró que si falta un control, un agujero olvidado pasa la revisión 1) (usar `caja`, `agujero_cerca`,
`distancia_centros`, `espesor`, `cilindros` de p3d). Correr:
`C:\dev\pieza3d-env\Scripts\python.exe pieza.py`. Si alguna sale ✗, corregir el modelo y volver a correr.

### 7. Revisión 2: la forma (con otro Claude que no ve el código)
p3d deja vistas en `salida\vistas\` (iso, frente, lado, arriba, atrás). Si hay fotos tomadas desde otro
ángulo, pasar ese ángulo en `P.entregar(parte, angulos=[("foto1", azimut, elevacion), ...])`
(azimut 0 = de frente, 90 = desde la derecha; elevación 0 = horizontal, 90 = desde arriba).
Lanzar un subagente (Agent) que reciba SOLO las rutas de las fotos y de las vistas, NO el código, con
preguntas de sí/no concretas ("¿los agujeros están en el ala vertical?", "¿el chaflán va arriba?",
"¿hay algo en la foto que no esté en la vista?"). Corregir lo que diga. Máximo 3 rondas; si sigue sin
cuadrar, preguntarle al usuario mostrándole la foto y la vista lado a lado.

### 8. Revisión de impresión (automática en p3d)
Sólido cerrado, pared mínima (1,6 mm funcional / 1,2 mm forma), voladizos >45° (pide soportes),
tamaño de cama 220 × 220 × 250. Si algo sale mal, corregir (engrosar, chaflán de 45° en vez de techo plano,
cambiar la cara a la cama) o avisarlo en la ficha.

### 9. Entregar
Mostrar al usuario la carpeta `salida\` y explicar sin jerga:
- `<nombre>.stl` / `.3mf`: para quien imprime (ya orientados). `.step`: para abrir en CAD.
- `<nombre>-plano.pdf`, `<nombre>-ficha.md` (material, capas, paredes, relleno, soportes, peso).
- `<nombre>-plasma.dxf` si es plana (capa CORTE, mm, para EDWIN CNC CAD-CAM).
- Si la pieza encaja con otra: generar el cupón (`cupon_holguras.py salida <diámetro del eje>`) y decir
  que lo impriman primero; con lo que reporten, ajustar la holgura y volver a correr.
- Copiar el programa `pieza.py`: con él se cambia cualquier medida en segundos.

## Límites (decirlos con honestidad cuando apliquen)
- Lo que no se ve en las fotos hay que medirlo. Formas orgánicas (curvas libres) solo se aproximan.
- La IA cuenta mal dientes y agujeros pequeños: siempre confirmar con el usuario.
- Piezas críticas o de seguridad: recomendar metal u original.
- Copiar piezas con marca o patente para vender: avisar que puede tener problemas de propiedad intelectual.
- Mecanismos con varias piezas que se mueven: hacer pieza por pieza y revisar holguras entre ellas;
  el análisis de movimiento por video es aproximado.

## Firma
El plano y la ficha llevan "Hecho con la skill pieza-3d v1.0 · EDWIN CNC".

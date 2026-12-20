---
name: render-realista
description: Renders FOTORREALISTAS hechos 100 % por código con Blender (Cycles) sin abrir la ventana y sin descargar modelos ni texturas: logos 3D en metal/pintura, raquetas y productos de tenis de mesa, piezas de EDWIN CNC 3D (.glb/.obj/.stl), con estudio, 3 luces, materiales con imperfecciones (huellas, polvo, micro relieve), cámara 85 mm con fondo desenfocado y la imagen «ANTES Y DESPUÉS» (maqueta gris → render final) para redes. Úsala SIEMPRE que el usuario pida un render realista, foto de producto en 3D, logo 3D brillante, «como V-Ray/KeyShot», imagen para Instagram de una pieza o raqueta, o el «antes y después» de un modelo, aunque no diga «render-realista».
---

# Render realista (todo por código)

Idea tomada del reel de @obsidiandiffusion (callejón con lluvia: Claude + Blender + una skill propia, nada descargado). Aquí una versión propia: **Claude arma la escena entera con Python y Blender la renderiza.** Todo lo que sale es propio (sin modelos ni texturas de terceros).

## Cómo correrla

Necesita Blender (probado con la versión 5.3). Cambia la ruta `B` por la de tu computador.

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
S="$HOME/.claude/skills/render-realista/scripts/render_realista.py"
"$B" -b --factory-startup --python "$S" -- --receta logo --texto MARCA --acabado oro --color 0.75,0.05,0.05 --salida "C:/ruta/de/salida"
```

| Opción | Valores | Nota |
|---|---|---|
| `--receta` | `logo`, `raqueta`, `glb` | `glb` necesita `--modelo ruta.glb/.obj/.stl` (por ejemplo piezas de EDWIN CNC 3D) |
| `--acabado` | oro, cromo, inox_cepillado, cobre, bronce, aluminio, galvanizado, hierro_negro, pintura_mate/satinada/brillante/metalizada | Si la variable `EDWIN_MATERIALES` apunta a `resources/blender` de [EDWIN CNC 3D](https://github.com/INGEMAQSEWING/edwin-cnc-3d), usa esos materiales |
| `--color` | `r,g,b` 0–1 | color de la placa o pintura |
| `--ambiente` | `estudio` (gris claro), `taller` (concreto oscuro), `noche` (azul, luz fría) | |
| `--modo` | `ambos` (defecto), `final`, `maqueta` | `maqueta` = todo arcilla gris → para el «antes y después» |
| `--muestras` | 24 prueba · 96 normal · 160+ final | |
| `--tam` | `1280x720`, `1080x1080` (Instagram), `1080x1350` (vertical) | |
| `--motor` | `CYCLES` (defecto) o `EEVEE` (rápido, menos real) | |

Tiempos en la laptop de 8 GB: prueba 640x360/24 muestras ≈ 18 s las dos imágenes; 1280x720/96 ≈ 1–2 min cada una.

Salida: `<receta>-maqueta.png`, `<receta>-final.png` y `<receta>.blend` (para retocar a mano).

## Flujo obligatorio

1. **Prueba rápida primero** (`--muestras 24 --tam 640x360`), mirar la imagen con Read y corregir antes de gastar minutos en la final.
2. Revisar SIEMPRE: ¿quemada (blancos sin detalle)? ¿objeto cortado? ¿flotando? ¿logo legible? Si está quemada, bajar `k` en `ambiente()`.
3. Render final, y si es para redes armar el **antes y después** lado a lado con PIL (maqueta | final). Mostrarlo al usuario antes de publicar nada.

## Las reglas que hacen que parezca foto (no quitarlas)

- **Rugosidad nunca pareja** → `imperfecciones()`: ruido fino + manchas tipo huella (voronoi) + micro relieve (bump). Un metal perfecto se ve de juguete.
- **Bordes biselados** (modificador Bevel): las aristas atrapan la luz.
- **Tres luces de área grandes**: principal cálida, relleno fría débil, contraluz que dibuja el borde, más una franja arriba que se refleja larga en los metales.
- **Ciclorama** (piso que se curva en pared) → sin horizonte.
- **Cámara 85 mm, f/4, enfoque en el objeto** → fondo suavemente desenfocado.
- **Vista «Khronos PBR Neutral»** (respaldo AgX) → colores fieles del producto.
- **Medidas reales** (raqueta: hoja 157×150 mm, madera 5,8 mm, gomas 2,1 mm).

## Agregar una receta nueva

Escribir una función `receta_x()` que cree objetos con medidas reales y materiales (`mat_acabado`, `mat_madera`, `mat_goma` o uno nuevo con `imperfecciones()`), devolverla en la lista y agregarla al diccionario del final. Todo procedural: si hace falta una textura, hacerla con nodos (ruido, voronoi, wave), no descargarla.

## Límite conocido

El mango de la raqueta es sencillo. Para más detalle, importa un modelo propio con `--receta glb`.

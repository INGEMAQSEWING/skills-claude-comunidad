# Desdoblar caras a plano (y llevarlas a DXF para plasma)

## 1. La idea en sencillo

Una pieza de lámina doblada (tolva, ducto, bandeja) está hecha de caras planas unidas por aristas (los dobleces). Para cortarla hay que "abrirla" como una caja de cartón:

1. Se acuesta **una cara** en el piso (Z = 0).
2. Cada cara **vecina** (que comparte una arista con una ya acostada) se **gira sobre esa arista** hasta quedar en el mismo plano que su vecina.
3. Se repite hasta acostar todas las seleccionadas.
4. El borde de todo lo acostado es la línea de **corte**; las aristas compartidas son los **dobleces** (se marcan, no se cortan).

Sin estirar nada: los largos y ángulos de cada cara se conservan. Solo sirve para superficies **desarrollables** (planos, conos, cilindros facetados). Una esfera o un codo de doble curva NO se puede abrir sin deformar: hay que partirlo en tramos.

## 2. Cómo lo hace "Unwrap and Flatten Faces" (Alex Schreyer, GPL-3)

Repositorio: github.com/alexschreyer/SketchUp-Flatten-Plugin (archivo `as_flatten/as_flatten.rb`, versión 2.6 de 2020). Lo estudiamos para entender la idea; **no copiar su código** en plugins que no sean GPL-3.

- **Caso fácil (todas las caras paralelas):** mete las caras en un grupo con ejes sobre la primera cara (`Geom::Transformation.new(punto, normal)`), gira el grupo para que la normal quede igual al eje Z (`normal.cross(Z_AXIS)` = eje de giro, `normal.angle_between(Z_AXIS)` = ángulo) y lo baja a Z = 0.
- **Caso con dobleces:** busca un **camino** (una cadena) que pase por todas las caras: arranca en una cara al azar y salta siempre a una vecina sin usar (comparten arista: `edge.faces`). Si no logra una cadena completa, vuelve a intentar con otra cara de inicio, hasta *N* veces (1000 por defecto). Por eso "cada intento sale distinto" y a veces falla.
- Luego recorre la cadena: copia la cara *i−1* al grupo de resultado y **gira todo el grupo** sobre la arista común (`faces[i].edges & faces[i-1].edges`) el ángulo entre normales (`angle_between`, eje = `cross`). Al final gira y baja el grupo al piso.
- Siempre trabaja sobre **una copia** (el original no se toca) y todo va dentro de `start_operation`.
- Herramienta extra "Smash": proyecta las caras sobre el plano (**sí deforma**; no sirve para cortar lámina a medida).
- Limitaciones conocidas: una cadena no puede representar ramificaciones (una caja abierta en cruz), puede montar piezas, y no compensa espesor ni radio de doblez (K).

## 3. Cómo lo hace EDWIN CNC 3D (código propio, mejor para taller)

`core/edwin_desdoblar.py` de https://github.com/INGEMAQSEWING/edwin-cnc-3d (Python puro, GPL-3, pruebas en `edwin/pruebas/`). Botón en `plugins/edwin_cnc.py` (Extensiones ▸ EDWIN CNC ▸ Desdoblar caras).

| Paso | Qué hace | Diferencia con Schreyer |
|---|---|---|
| Malla | `Malla(vertices_mm, caras, huecos)`: caras en sentido antihorario visto desde afuera | Trabaja con números, no con entidades de SketchUp |
| Árbol | Recorrido **a lo ancho** (BFS, `deque`) desde la primera cara seleccionada por aristas compartidas ("bisagras"); cada grupo de caras unidas sale como pieza aparte; corrige caras volteadas reflejando su plano | Árbol, no cadena: abre ramificaciones y no depende del azar |
| Acostar | Cada cara se pasa a un marco local 2D (`_marco_local` con normal de Newell) y se "encaja" sobre la arista ya acostada de su madre (`_encajar`) | Cuentas en 2D, sin girar grupos enteros |
| Contorno | Las aristas usadas una sola vez = CORTE; encadenadas en lazos (`_encadenar`) | — |
| Dobleces | Aristas compartidas con ángulo ≥ `angulo_marca` (15° por defecto) = MARCADO; las casi planas (facetas de un cono) no se marcan | Distingue doblez real de faceta |
| Arcos | Reconoce tramos de círculo en el contorno y los guarda como arcos (bulge) | El plasma corta más suave |
| Avisos | Caras torcidas (no planas > 0,05 mm), caras volteadas, **solapes** (`_se_monta`) | — |
| Acomodo | Coloca las piezas en una lámina mínima con separación | — |
| DXF | R2000 en **mm**, capas **CORTE / MARCADO / REFERENCIA** (las mismas del EDWIN CNC CAD-CAM 2D) | — |

Decisiones de diseño: medidas **internas**, **sin** compensar espesor (acepta la holgura), la persona escoge qué caras desdoblar (tramos pequeños si hace falta). Un cono de 72 facetas sale ~0,05° más corto que el cono liso (igual que en SketchUp).

## 4. Si se escribe en Ruby para SketchUp (plugin propio)

Esquema recomendado (código nuevo, no el de Schreyer):

1. `caras = model.selection.grep(Sketchup::Face)`; si están dentro de un grupo abierto, tener en cuenta `model.edit_transform`.
2. Pasar a datos puros: para cada cara, `outer_loop.vertices.map { |v| v.position.to_a.map(&:to_mm) }` y los `loops` interiores (huecos). Así la parte matemática no depende de SketchUp y se puede probar fuera.
3. Vecindad: para cada `edge` de cada cara, `edge.faces & caras` → aristas compartidas.
4. Árbol BFS desde la cara más grande (o la que el usuario eligió primero).
5. Acostar en 2D: marco local de la raíz con `Geom::Transformation.axes(origen, x, y, normal)` y su inversa; para cada hija, girar su marco sobre la arista común (`Geom::Transformation.rotation(edge.start.position, edge.line[1], angulo)` con signo según `normal_madre.cross(normal_hija)`), o mejor, calcular en 2D como EDWIN CNC 3D: ubicar los dos puntos de la arista común ya conocidos y construir el resto de la cara con sus distancias y ángulos.
6. Dibujar el resultado en un **grupo nuevo** en Z = 0 (`add_face` por cara; `face.reverse!` si mira hacia abajo), dentro de **una** operación. No tocar el original.
7. Avisar solapes (intersección de contornos 2D) y caras no planas.
8. Exportar DXF (abajo).

## 5. Del plano al DXF para el plasma

Lo que necesita el EDWIN CNC CAD-CAM 2D (y el generador de código G Mach3):

- **Unidades mm** (en DXF: `$INSUNITS = 4`). Desde SketchUp: `largo.to_mm`.
- **Capas**: `CORTE` (contornos cerrados exteriores y huecos), `MARCADO` (dobleces, se marcan o se ignoran al cortar), `REFERENCIA` (textos: nombre de pieza, ángulo de doblez).
- **Contornos cerrados** y continuos (polilínea cerrada `LWPOLYLINE` con bandera 1, o `LINE`/`ARC` que empalmen exactos). Si el contorno queda abierto, el CAM no sabe qué es "adentro".
- Arcos: en polilínea con **bulge** = tan(ángulo/4); o entidades `ARC`. Si no, muchas rectas cortas (funciona, pero el plasma va más lento y "tiembla").
- 2D puro (todas las Z = 0).
- Versión R12 (AC1009) o R2000 (AC1015): ambas las abre el CAD-CAM 2D (está basado en LibreCAD).

DXF mínimo escrito a mano (R12, solo `LINE`), útil desde Ruby sin librerías:

```
0
SECTION
2
ENTITIES
0
LINE
8
CORTE
10
0.0
20
0.0
30
0.0
11
600.0
21
0.0
31
0.0
0
ENDSEC
0
EOF
```

(Cada par = código de grupo y valor en líneas separadas; 8 = capa, 10/20/30 = punto inicial, 11/21/31 = final.) Para polilíneas cerradas con arcos y capas con color, mejor `ezdxf` desde Python (ya lo usa EDWIN CNC 3D: `core/edwin_desdoblar.py → guardar_dxf`).

## 6. Fuera del alcance (por ahora)

- **Factor K / radio de doblez y espesor**: Schreyer y EDWIN CNC 3D no lo compensan. Si algún día hace falta: largo desarrollado = tramos rectos + (π·ángulo/180)·(R + K·t) por doblez.
- Superficies no desarrollables (esfera, codos de doble curva): partir en tramos o usar métodos de deformación mínima (ej. Boundary First Flattening, solo para referencia).

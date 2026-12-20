---
name: sketchup-experto
description: Experto en SketchUp para talleres de lámina y corte por plasma. Úsala SIEMPRE que el usuario hable de SketchUp, archivos .skp o .skb, plugins o extensiones de SketchUp en Ruby (.rb, .rbz), la API Ruby de SketchUp, Extension Warehouse, 3D Warehouse, SketchUp Make 2017, desdoblar o aplanar caras (Unwrap and Flatten Faces, Flatten, Unfold), leer .skp sin SketchUp (openskp), o mejorar EDWIN CNC 3D con algo que viene de SketchUp (abrir .skp, desdoblado, componentes, grupos, capas/etiquetas), aunque no diga "SketchUp" de forma explícita (por ejemplo "hazme un plugin para contar caras", "abre este modelo de 3D Warehouse", "pasa esta tolva del .skp a DXF").
---

# SketchUp experto (EDWIN CNC)

Meta doble:
1. **Mejorar EDWIN CNC 3D** (https://github.com/INGEMAQSEWING/edwin-cnc-3d). Es un fork de IngeTrazo: **Python 3 + PySide6 (Qt 6)**, GPL-3, plugins en `plugins/*.py`, núcleo en `core/` (desdoblado en `core/edwin_desdoblar.py`, Python puro), formatos en `formats/` (abre .skp con `formats/skp_openskp.py` usando **openskp**). El modelo interno guarda **metros**; el plano sale en **mm**. Ahí NO se escribe Ruby.
2. **Escribir plugins Ruby para SketchUp de escritorio** (SketchUp Make 2017 = Ruby 2.2.4; 2024+ = Ruby 3.2). SketchUp para navegador (SketchUp Free/Web) **no** acepta plugins Ruby.

## Qué referencia leer

| Tarea | Leer |
|---|---|
| Escribir código Ruby (modelo, caras, grupos, transformaciones, menús, diálogos, herramientas) | `referencias/api-ruby-esencial.md` |
| Crear un plugin nuevo, empaquetar .rbz, instalarlo | `referencias/crear-extension.md` + copiar `plantillas/extension-base/` |
| Revisar un plugin antes de compartirlo o subirlo a Extension Warehouse | `referencias/reglas-calidad.md` |
| Desdoblar caras a plano y sacar DXF para plasma (en Ruby o en EDWIN CNC 3D) | `referencias/desdoblar-caras.md` |
| Leer un .skp/.skb sin SketchUp, pasarlo a STL/DXF/OBJ/GLB, depurar el lector de EDWIN CNC 3D | `referencias/openskp.md` + `plantillas/openskp/leer_skp.py` |
| ¿Funciona esto en Make 2017? ¿Qué Ruby trae cada versión? Formato del .skp | `referencias/versiones-y-compatibilidad.md` |
| Enlaces, licencias, de dónde salió cada dato | `referencias/fuentes.md` |

## Reglas clave (no negociables)

1. **Todo cambio al modelo va dentro de una operación** para que Ctrl+Z lo deshaga de un solo golpe:
   `model.start_operation('Nombre corto', true)` … `model.commit_operation`; si algo falla, `model.abort_operation` en el `rescue`. Escribir atributos también cuenta como cambio.
2. **Nada en el espacio global.** Todo dentro de `module EdwinCNC; module NombrePlugin; … end; end`. Sin variables `$globales`, sin métodos sueltos, sin tocar clases de SketchUp ni de Ruby (nada de "monkey patching"), sin tocar `$LOAD_PATH` ni `ENV`, sin `exit`, sin `eval`, sin instalar gems.
3. **Unidades internas = pulgadas.** Convertir siempre con los ayudantes: `10.mm`, `2.m`, `"25mm".to_l`, `45.degrees`; para mostrar: `largo.to_mm`, `Sketchup.format_length(largo)`. Área: `face.area` da **pulgadas²** → × 645.16 = mm². Ángulos de la API en **radianes**.
4. **Eje Z hacia arriba** (rojo X, verde Y, azul Z). glTF/GLB y openskp `build_scene()` usan **Y arriba y metros**: cuidado al mezclar.
5. **Cargador mínimo**: el `.rb` de la raíz solo registra la extensión (`SketchupExtension`) y **carga por defecto** (`register_extension(ext, true)`); todo lo demás vive en la carpeta del mismo nombre y se carga con `Sketchup.require` **sin** `.rb`.
6. **Guardas `file_loaded?(__FILE__)`** alrededor de menús y barras para no duplicarlos al recargar.
7. **Compatibilidad Ruby 2.2** si el destino es Make 2017: no usar `&.`, `<<~`, `Array#sum`, `Hash#transform_values`, `then`, `_1`, `filter_map`, `...`, `Comparable#clamp`. Ver `versiones-y-compatibilidad.md`.
8. **Revisar `entity.valid?` / `deleted?`** antes de usar entidades guardadas; en observadores nunca cambiar el modelo directo: diferir con `UI.start_timer(0, false) { … }` y operación transparente (cuarto argumento `true`). Dentro de ese bloque usar `next`, no `return`.
9. **No borrar, guardar ni purgar sin preguntar.** Sin `puts` en la versión final (solo detrás de una bandera de depuración).
10. **Licencias**: código de SketchUp (tutoriales, plantilla VS Code, TestUp, rubocop-sketchup) es MIT; Unwrap and Flatten Faces es GPL-3 → se puede estudiar y citar la idea; si se copia código, el resultado debe ser GPL-3 (EDWIN CNC 3D ya lo es). La plantilla de esta skill es código propio.

## Flujo: crear un plugin Ruby

1. Conversar con el usuario qué debe hacer, en qué menú y con qué versión de SketchUp lo va a usar (si es Make 2017 → Ruby 2.2).
2. Copiar `plantillas/extension-base/` a una carpeta de trabajo (ej. `plugins\edwin_cnc_<nombre>\`) y renombrar: archivo raíz `edwin_cnc_<nombre>.rb`, carpeta `edwin_cnc_<nombre>/`, módulo `EdwinCNC::<Nombre>`.
3. Separar la lógica pura (cálculos en mm, sin UI) en `calculos.rb` para poder probarla con TestUp; `main.rb` solo lee selección, abre operación, llama cálculos, muestra resultado.
4. Revisar con la lista de `reglas-calidad.md` (y RuboCop-SketchUp si el usuario tiene Ruby instalado).
5. Empaquetar: `py -3 -I empaquetar.py` → `.rbz`. Instalar en SketchUp: *Ventana ▸ Administrador de extensiones ▸ Instalar extensión* (2017+).
6. Probar con el usuario **todas** las reglas: sin selección, selección mezclada, caras dentro de grupos escalados, deshacer, recargar dos veces (no duplica menús).

## Flujo: leer un .skp sin SketchUp (openskp)

1. Entorno: un Python propio con `pip install openskp` (probado con Python 3.12 y openskp 1.6.0). Correr siempre con `-I`.
2. `.skb` (respaldo automático) es el mismo formato: **copiar** a un `.skp` (openskp rechaza otra extensión).
3. `skp = SkpFile.open(ruta)`; `modelo = skp.parse()` (datos crudos en pulgadas) y/o `escena = skp.build_scene()` (triángulos en metros, Y arriba).
4. Exportar: `stl.export(escena, "x.stl", binary=True, scale=1000.0)` (mm), `dxf.export(escena, "x.dxf", scale=1000.0)` (3D, mm; por defecto saldría en pulgadas), `obj.export(escena, "x.obj")`, `glb.export(skp, "x.glb")` (este recibe el `SkpFile`, no la escena, y necesita `parse()` antes).
5. Ejemplo listo y probado: `plantillas/openskp/leer_skp.py`.
6. **Seguridad**: instalar openskp **solo** desde PyPI (`openskp`, autor Ahsan Mehmood) o `github.com/iamahsanmehmood/openskp`. Hay copias con nombre parecido que traen malware.

## Antes de entregar

Probar datos faltantes, errores y el camino que falla, no solo el que sale bien. Trabajar siempre sobre una copia del modelo.

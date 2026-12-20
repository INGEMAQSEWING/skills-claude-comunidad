# API Ruby de SketchUp: lo esencial

Documentación oficial: https://ruby.sketchup.com/ (cada método dice desde qué versión existe: mirarlo siempre si el destino es Make 2017).

## 1. Mapa de objetos

```
Sketchup                      (módulo raíz: active_model, version, require, status_text=)
└─ Sketchup::Model            (el archivo abierto)
   ├─ entities                (lo dibujado en la raíz)
   ├─ active_entities         (lo que se está editando ahora: raíz o grupo abierto)  ← usar este
   ├─ selection               (lo seleccionado)
   ├─ definitions             (definiciones de componentes y grupos)
   ├─ materials, layers (= "Etiquetas" desde 2020), pages (escenas), styles
   ├─ options["UnitsOptions"] (unidades que eligió el usuario)
   └─ start_operation / commit_operation / abort_operation
Sketchup::Entities            (contenedor: add_face, add_line, add_edges, add_group, add_instance,
                               add_circle, add_arc, add_ngon, add_text, erase_entities, grep, to_a)
Sketchup::Drawingelement
├─ Sketchup::Edge             (arista: start, end, vertices, faces, length, soft?, smooth?, curve)
├─ Sketchup::Face             (cara plana: normal, area, outer_loop, loops, vertices, edges, plane,
│                              reverse!, pushpull, mesh, material, back_material, classify_point)
├─ Sketchup::Group            (grupo: entities, transformation, definition, explode, make_unique)
├─ Sketchup::ComponentInstance(componente colocado: definition, transformation, explode)
├─ Sketchup::ConstructionLine / ConstructionPoint, Sketchup::Text, Sketchup::Dimension
Sketchup::ComponentDefinition (la "plantilla" que comparten varias instancias: entities, instances,
                               group?, name, bounds)
Sketchup::Vertex              (position → Geom::Point3d, edges, faces)
Sketchup::Loop                (contorno de una cara: vertices, edges, outer?)
Geom::Point3d / Vector3d / Transformation / BoundingBox / PolygonMesh, Geom.intersect_line_plane …
UI                            (menu, toolbar, messagebox, inputbox, HtmlDialog, start_timer, select_directory…)
```

**Grupo vs componente**: los dos son "una definición + una transformación". Un componente comparte su definición con todas sus copias (editar una cambia todas); un grupo se hace único al editarlo. `Group#definition` existe desde 2015. Recorrer los dos igual:

```ruby
def self.recorrer(entidades, trans, &bloque)
  entidades.each do |e|
    case e
    when Sketchup::Face
      yield e, trans
    when Sketchup::Group, Sketchup::ComponentInstance
      recorrer(e.definition.entities, trans * e.transformation, &bloque)
    end
  end
end
```

## 2. Unidades y tolerancias

- Interna: **pulgadas** (largos), **pulgadas²** (`Face#area`), **radianes** (ángulos).
- Entrar datos: `10.mm`, `2.5.cm`, `1.m`, `"600mm".to_l`, `45.degrees`.
- Sacar datos: `largo.to_mm`, `largo.to_m`, `angulo.radians`, `Sketchup.format_length(largo)` (respeta las unidades del modelo).
- Área a mm²: `face.area * 645.16` (25,4²). A m²: `face.area * 0.00064516`.
- `Length` compara con tolerancia propia de SketchUp (≈ 0,001"); `Float` no. Nunca comparar flotantes con `==`; usar `a.distance(b) < tol` o los métodos `==` de `Point3d`/`Vector3d` (ya tienen tolerancia).
- Ejes: X rojo, Y verde, **Z azul hacia arriba**. Constantes: `ORIGIN`, `X_AXIS`, `Y_AXIS`, `Z_AXIS`.

## 3. Operaciones (deshacer)

```ruby
model = Sketchup.active_model
model.start_operation('Desdoblar caras', true)   # true = no refresca la pantalla en cada paso (más rápido)
begin
  # ... cambios ...
  model.commit_operation
rescue StandardError => e
  model.abort_operation
  UI.messagebox("No se pudo: #{e.message}")
end
```

- Firma: `start_operation(nombre, disable_ui = false, next_transparent = false, transparent = false)`. El 3.er argumento está obsoleto: no usarlo.
- **Una acción del usuario = un solo Ctrl+Z.** No se pueden anidar: empezar otra cierra la abierta.
- En observadores: `start_operation('…', true, false, true)` (transparente) y nunca `abort_operation` de una transparente.

## 4. Crear geometría

```ruby
ents  = model.active_entities
grupo = ents.add_group
pts   = [[0, 0, 0], [600.mm, 0, 0], [600.mm, 300.mm, 0], [0, 300.mm, 0]]
cara  = grupo.entities.add_face(pts)
cara.reverse! if cara.normal.z < 0        # en Z=0 SketchUp pone el frente hacia abajo
cara.pushpull(3.mm)                       # distancia medida a lo largo de la normal
circulo = grupo.entities.add_circle(ORIGIN, Z_AXIS, 50.mm, 48)  # arista "curva" de 48 tramos
```

- Nunca `Sketchup::Face.new`: siempre `entities.add_*`.
- Una cara en Z=0 nace mirando hacia abajo; una cara pegada a otra toma la orientación de la vecina. Revisar `face.normal` y usar `reverse!`.
- Muchas caras de golpe: `Entities#fill_from_mesh` / `add_faces_from_mesh` (todas las versiones) o `Sketchup::EntitiesBuilder` (solo 2022+).
- Para que el cuadro delimitador de un grupo inclinado quede ajustado: crear el grupo con `Geom::Transformation.axes(origen, x, y, z)` y dibujar en coordenadas locales.

## 5. Transformaciones (Geom::Transformation)

```ruby
t_mover = Geom::Transformation.translation([0, 0, -10.mm])
t_girar = Geom::Transformation.rotation(punto, eje, 90.degrees)
t_esc   = Geom::Transformation.scaling(punto, 2.0)
t_ejes  = Geom::Transformation.axes(origen, eje_x, eje_y, eje_z)
t_total = t_mover * t_girar            # se aplica primero la de la derecha
p_mundo = p_local.transform(grupo.transformation)
p_local = p_mundo.transform(grupo.transformation.inverse)
grupo.transform!(t_girar)              # mueve el grupo
ents.transform_entities(t, [arista1, cara2])   # mueve geometría suelta
```

- Para medir de verdad una cara dentro de un grupo escalado: `face.area(transformacion_acumulada)` y `vertex.position.transform(t)`.
- Coordenadas cuando el usuario tiene un grupo **abierto**: `model.edit_transform` da la transformación del contexto abierto y `model.active_path` la cadena de grupos abiertos. En foros se reporta que SketchUp entrega las posiciones del contexto abierto ya en coordenadas del mundo; **verificar en el equipo real** antes de confiar en ello.

## 6. Selección y recorrido rápido

```ruby
sel   = model.selection
caras = sel.grep(Sketchup::Face)            # rápido (filtra en C++)
sel.add(ents.grep(Sketchup::Edge))          # agregar en bloque
ents.erase_entities(lista)                  # borrar en bloque (no borrar dentro de un each)
e.is_a?(Sketchup::Face)                     # nunca e.typename == 'Face' (muy lento)
pt1.vector_to(pt2); pt.offset(vec, dist); v1.dot(v2); v1.cross(v2)
Geom.linear_combination(0.5, p1, 0.5, p2)   # punto medio
```

## 7. Atributos (guardar datos propios dentro del .skp)

```ruby
DICC = 'EdwinCNC'.freeze
model.start_operation('Marcar pieza', true)
cara.set_attribute(DICC, 'pieza', 'TOLVA-01')
model.commit_operation
nombre = cara.get_attribute(DICC, 'pieza', 'sin nombre')
```

Viajan dentro del .skp (openskp los lee como `attribute_dictionaries` en archivos 2021+). Útil para que EDWIN CNC 3D reconozca piezas marcadas en SketchUp.

## 8. Menús, barras y menú contextual

```ruby
unless file_loaded?(__FILE__)
  sub = UI.menu('Extensions').add_submenu('EDWIN CNC')   # 'Plugins' sigue sirviendo (nombre viejo, antes de 2015)
  sub.add_item('Hola') { self.hola }

  cmd = UI::Command.new('Hola') { self.hola }
  cmd.tooltip = 'Cuenta caras y suma su área'
  cmd.status_bar_text = 'Selecciona caras y haz clic'
  cmd.small_icon = File.join(__dir__, 'iconos', 'hola_16.png')   # 2016+: también .svg (Win) / .pdf (Mac)
  cmd.large_icon = File.join(__dir__, 'iconos', 'hola_24.png')
  cmd.set_validation_proc { Sketchup.active_model.selection.empty? ? MF_GRAYED : MF_ENABLED }
  tb = UI::Toolbar.new('EDWIN CNC')
  tb.add_item(cmd)
  tb.restore                                   # respeta si el usuario la tenía visible

  UI.add_context_menu_handler do |menu|        # que sea rápido: corre cada clic derecho
    next unless Sketchup.active_model.selection.grep(Sketchup::Face).any?
    menu.add_item('EDWIN CNC: Hola') { self.hola }
  end
  file_loaded(__FILE__)
end
```

Menús válidos: File, Edit, View, Camera, Draw, Tools, Window, Extensions, Help (Developer desde 2021.1). Un mismo `UI::Command` puede ir en menú y barra.

## 9. Mensajes y diálogos

- `UI.messagebox(texto)`; `UI.messagebox(texto, MB_YESNO) == IDYES`.
- `UI.inputbox(['Ancho (mm)', 'Lado'], ['600', 'Afuera'], ['', 'Afuera|Adentro'], 'Título')` → arreglo de textos o `false` si cancela.
- `UI.savepanel('Guardar DXF', carpeta, 'pieza.dxf')`, `UI.openpanel`, `UI.select_directory` (2015+).
- `Sketchup.status_text = 'Haz clic en el primer punto'`.
- Preferencias: `Sketchup.write_default('EdwinCNC_Hola', 'clave', valor)` / `read_default`.
- **UI::HtmlDialog** (2017+, Chromium): ventana HTML/JS para formularios grandes. Comunicación: JS → Ruby con `sketchup.nombre(datos)` + `dlg.add_action_callback('nombre') { |_ctx, datos| … }`; Ruby → JS con `dlg.execute_script("mostrar(#{JSON.generate(datos)})")`. **Escapar siempre** los datos (JSON / `textContent`, nunca `innerHTML` con datos del usuario). `UI::WebDialog` es obsoleto: no usarlo. Ejemplos oficiales: github.com/SketchUp/htmldialog-examples.

## 10. Herramientas interactivas (Sketchup::Tool)

Clase con métodos de evento (nombres en camelCase porque los llama SketchUp): `activate`, `deactivate(view)`, `suspend/resume(view)`, `onMouseMove(flags, x, y, view)`, `onLButtonDown`, `onUserText(texto, view)` (caja de medidas), `enableVCB?`, `onCancel(razon, view)` (0 = Esc, 1 = reactivar, 2 = deshacer), `draw(view)`, `getExtents`.
- `Sketchup::InputPoint` para enganchar a puntos (inferencias) y `view.pickray` + `Geom.closest_points` si no engancha.
- Llamar `view.invalidate` al cambiar de estado y en `deactivate`/`suspend`. No usar `view.refresh`.
- La herramienta solo controla; los cálculos van en otro módulo.
- Activar: `Sketchup.active_model.select_tool(MiHerramienta.new)`.
- Tutoriales oficiales paso a paso: `tutorials/02_custom_tool`, `examples/03_press_drag_release_tool`, `04_vcb_tool`, `05_tool_inference_lock`.

## 11. Observadores

Clases que heredan de `Sketchup::SelectionObserver`, `EntitiesObserver`, `ModelObserver`, `AppObserver`, etc. Se agregan con `model.selection.add_observer(obj)` y se **quitan** al terminar (`remove_observer`).
- Revisar `entity.deleted?` al entrar.
- No cambiar el modelo dentro del evento: diferir con `UI.start_timer(0, false) { next if e.deleted?; … }` y usar operación transparente.
- `AppObserver#onNewModel/onOpenModel` para volver a colgar observadores cuando el usuario abre otro archivo.

## 12. Exportar desde SketchUp

- `model.export('C:/ruta/pieza.dxf', opciones)` solo funciona si esa versión trae el exportador DXF (Make no trae exportadores CAD 2D/3D de pago). Para plasma, **escribir el DXF uno mismo** desde Ruby (texto ASCII R12/R2000 con `LINE`/`LWPOLYLINE`), ver `desdoblar-caras.md`.
- `model.export('x.stl')` existe desde 2018 (antes era una extensión aparte: verificar en Make 2017).
- Rutas: usar `File.join` y barras `/`; escribir en UTF-8 con `File.open(ruta, 'w:UTF-8') { |f| f.write(texto) }` (sirve en todas las versiones). Ojo: en Windows la ruta de la carpeta de plugins puede traer tildes o eñes del nombre de usuario; en Ruby 2.2 hacer `ruta.force_encoding('UTF-8')` antes de usarla.

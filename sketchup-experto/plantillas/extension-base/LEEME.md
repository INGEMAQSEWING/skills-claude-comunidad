# EDWIN CNC Hola (plugin de ejemplo para SketchUp)

Qué hace: en **Extensiones ▸ EDWIN CNC ▸ Hola** cuenta las caras seleccionadas
(también las que están dentro de grupos o componentes seleccionados) y muestra el
área total en mm² y m². También aparece con clic derecho.

Funciona en SketchUp 2017 (incluido Make 2017, Ruby 2.2) y en versiones nuevas.

## Instalar
1. En esta carpeta: `py -3 -I empaquetar.py` → crea `dist\edwin_cnc_hola-1.0.0.rbz`.
2. En SketchUp: *Ventana ▸ Administrador de extensiones ▸ Instalar extensión* y elegir el `.rbz`.
3. Seleccionar unas caras → *Extensiones ▸ EDWIN CNC ▸ Hola*.

## Probar
- Sin nada seleccionado: debe avisar y no fallar.
- Un rectángulo de 100 × 50 mm: 5.000,00 mm².
- El mismo rectángulo dentro de un grupo escalado al doble: 20.000,00 mm².
- *Marcar caras (ejemplo)* y luego Ctrl+Z: debe deshacerse de un solo paso.

## Archivos
- `edwin_cnc_hola.rb`: cargador (solo registra la extensión).
- `edwin_cnc_hola/main.rb`: menús y acciones.
- `edwin_cnc_hola/calculos.rb`: cálculos (mm, áreas).
- `tests/`: pruebas para TestUp 2 (no van en el .rbz).

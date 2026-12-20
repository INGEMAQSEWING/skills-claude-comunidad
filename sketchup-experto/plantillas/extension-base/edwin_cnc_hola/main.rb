# encoding: UTF-8
# Copyright 2026 EDWIN CNC
#
# Código principal del plugin "EDWIN CNC Hola".
# Menú: Extensiones > EDWIN CNC > Hola   (y clic derecho sobre caras).
# Cuenta las caras seleccionadas (también dentro de grupos/componentes
# seleccionados) y muestra el área total en mm².
#
# Este plugin solo LEE el modelo, por eso no abre operación (start_operation).
# Si un plugin CAMBIA el modelo, ver el método de ejemplo marcar_caras más abajo.

require 'sketchup.rb'
Sketchup.require 'edwin_cnc_hola/calculos'   # sin ".rb" (necesario si se encripta)

module EdwinCNC
  # Submenú compartido por todos los plugins EDWIN CNC (evita duplicados).
  def self.submenu
    @submenu ||= UI.menu('Plugins').add_submenu('EDWIN CNC')
  end

  module Hola

    DICCIONARIO = 'EdwinCNC'.freeze

    # --- Acción del menú ---------------------------------------------------
    def self.hola
      model = Sketchup.active_model
      seleccion = model.selection.to_a

      if seleccion.empty?
        UI.messagebox("Selecciona una o más caras (o un grupo) y vuelve a intentar.")
        return
      end

      datos = Calculos.resumen(seleccion)

      if datos[:caras].zero?
        UI.messagebox("En la selección no hay caras.\nSelecciona caras, grupos o componentes.")
        return
      end

      area = Calculos.formato_numero(datos[:area_mm2])
      m2   = Calculos.formato_numero(datos[:area_mm2] / 1_000_000.0, 4)
      UI.messagebox("¡Hola desde EDWIN CNC!\n\n" \
                    "Caras: #{datos[:caras]}\n" \
                    "Área total: #{area} mm²  (#{m2} m²)")
    rescue StandardError => e
      UI.messagebox("EDWIN CNC Hola tuvo un problema:\n#{e.message}")
    end

    # --- Ejemplo de acción que SÍ cambia el modelo ---------------------------
    # Guarda un atributo en cada cara seleccionada. Todo va en UNA operación:
    # el usuario lo deshace con un solo Ctrl+Z.
    def self.marcar_caras
      model = Sketchup.active_model
      caras = model.selection.grep(Sketchup::Face)
      return UI.messagebox('Selecciona caras primero.') if caras.empty?

      model.start_operation('Marcar caras EDWIN CNC', true)
      begin
        caras.each { |c| c.set_attribute(DICCIONARIO, 'marcada', true) }
        model.commit_operation
      rescue StandardError => e
        model.abort_operation
        UI.messagebox("No se pudieron marcar las caras:\n#{e.message}")
        return
      end
      UI.messagebox("Caras marcadas: #{caras.length}")
    end

    # ¿Hay algo útil seleccionado? (para gris/activo en menús)
    def self.hay_seleccion?
      Sketchup.active_model.selection.any? do |e|
        e.is_a?(Sketchup::Face) || e.is_a?(Sketchup::Group) ||
          e.is_a?(Sketchup::ComponentInstance)
      end
    end

    # --- Menús (una sola vez, aunque se recargue el archivo) ---------------
    unless file_loaded?(__FILE__)
      cmd_hola = UI::Command.new('Hola') { self.hola }
      cmd_hola.tooltip = 'Hola (contar caras y área)'
      cmd_hola.status_bar_text = 'Cuenta las caras seleccionadas y suma su área en mm².'
      cmd_hola.set_validation_proc { hay_seleccion? ? MF_ENABLED : MF_GRAYED }

      cmd_marcar = UI::Command.new('Marcar caras (ejemplo)') { self.marcar_caras }
      cmd_marcar.status_bar_text = 'Guarda una marca en las caras seleccionadas (se deshace con Ctrl+Z).'

      # 'Plugins' es el nombre viejo del menú Extensiones: funciona en 2017 y en 2024+.
      submenu = EdwinCNC.submenu
      submenu.add_item(cmd_hola)
      submenu.add_item(cmd_marcar)

      UI.add_context_menu_handler do |menu|
        next unless hay_seleccion?
        menu.add_separator
        menu.add_item(cmd_hola)
      end

      file_loaded(__FILE__)
    end

  end # module Hola
end # module EdwinCNC

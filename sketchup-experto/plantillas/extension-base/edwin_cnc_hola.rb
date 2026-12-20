# encoding: UTF-8
# Copyright 2026 EDWIN CNC
#
# Archivo CARGADOR (va suelto en la carpeta Plugins de SketchUp).
# Solo registra la extensión. No carga nada más ni tiene lógica:
# el código real está en la carpeta edwin_cnc_hola/ (mismo nombre).
#
# Compatible con SketchUp 2017 (Ruby 2.2) en adelante.

require 'sketchup.rb'
require 'extensions.rb'

module EdwinCNC
  module Hola

    unless file_loaded?(__FILE__)
      ext = SketchupExtension.new('EDWIN CNC Hola', 'edwin_cnc_hola/main')
      ext.description = 'Cuenta las caras seleccionadas y suma su área en mm². ' \
                        'Ejemplo base para los plugins de EDWIN CNC.'
      ext.version     = '1.0.0'
      ext.copyright   = 'EDWIN CNC 2026'
      ext.creator     = 'EDWIN CNC'
      Sketchup.register_extension(ext, true)
      file_loaded(__FILE__)
    end

  end # module Hola
end # module EdwinCNC

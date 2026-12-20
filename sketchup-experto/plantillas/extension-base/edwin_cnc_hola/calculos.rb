# encoding: UTF-8
# Copyright 2026 EDWIN CNC
#
# Cálculos puros: no tocan la pantalla ni cambian el modelo.
# Así se pueden probar con TestUp sin hacer clics.

module EdwinCNC
  module Hola
    module Calculos

      # 1 pulgada = 25,4 mm  ->  1 pulgada² = 645,16 mm²
      MM2_POR_PULG2 = 645.16

      # Convierte un área interna de SketchUp (pulgadas²) a mm².
      def self.pulg2_a_mm2(area_pulg2)
        area_pulg2.to_f * MM2_POR_PULG2
      end

      # Junta las caras de una lista de entidades.
      # Entra en grupos y componentes y acumula su transformación,
      # para que un grupo escalado dé el área real.
      # Devuelve un arreglo de pares [cara, transformacion].
      def self.caras_con_transformacion(entidades, trans = Geom::Transformation.new, prof = 0)
        resultado = []
        return resultado if prof > 50 # protección contra anidamientos raros

        entidades.each do |e|
          next unless e.valid?
          if e.is_a?(Sketchup::Face)
            resultado << [e, trans]
          elsif e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
            hijo = trans * e.transformation
            resultado.concat(caras_con_transformacion(e.definition.entities, hijo, prof + 1))
          end
        end
        resultado
      end

      # Resumen: cantidad de caras y área total en mm².
      # Devuelve un Hash { :caras => Integer, :area_mm2 => Float }.
      def self.resumen(entidades)
        pares = caras_con_transformacion(entidades)
        total = 0.0
        pares.each { |cara, t| total += cara.area(t) }
        { :caras => pares.length, :area_mm2 => pulg2_a_mm2(total) }
      end

      # Número con separador de miles (punto) y coma decimal, estilo Colombia.
      # Ejemplo: 1234567.891 -> "1.234.567,89"
      def self.formato_numero(valor, decimales = 2)
        texto = format("%.#{decimales}f", valor.to_f)
        entero, fraccion = texto.split('.')
        signo = entero.start_with?('-') ? '-' : ''
        entero = entero.delete('-')
        entero = entero.reverse.scan(/\d{1,3}/).join('.').reverse
        fraccion ? "#{signo}#{entero},#{fraccion}" : "#{signo}#{entero}"
      end

    end # module Calculos
  end # module Hola
end # module EdwinCNC

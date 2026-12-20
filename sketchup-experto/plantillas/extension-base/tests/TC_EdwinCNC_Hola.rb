# encoding: UTF-8
# Copyright 2026 EDWIN CNC
#
# Pruebas con TestUp 2 (corren DENTRO de SketchUp, no en Ruby suelto).
# TestUp: https://github.com/SketchUp/testup-2  (MIT)
# En TestUp, agregar la carpeta "tests" de este proyecto y pulsar Run.

require 'testup/testcase'
Sketchup.require 'edwin_cnc_hola/calculos'

module EdwinCNC
  module Tests
    class TC_Hola < TestUp::TestCase

      def setup
        start_with_empty_model
      end

      def test_pulg2_a_mm2_una_pulgada
        assert_in_delta(645.16, Hola::Calculos.pulg2_a_mm2(1.0), 1e-9)
      end

      def test_formato_numero_miles_y_decimales
        assert_equal('1.234.567,89', Hola::Calculos.formato_numero(1_234_567.891))
      end

      def test_resumen_cara_suelta_100x50
        cara = dibujar_rectangulo(Sketchup.active_model.entities, 100.mm, 50.mm)

        datos = Hola::Calculos.resumen([cara])

        assert_equal(1, datos[:caras])
        assert_in_delta(5000.0, datos[:area_mm2], 0.01)
      end

      def test_resumen_entra_en_grupo_escalado
        grupo = Sketchup.active_model.entities.add_group
        dibujar_rectangulo(grupo.entities, 100.mm, 50.mm)
        grupo.transform!(Geom::Transformation.scaling(2.0))   # el doble de ancho y de alto

        datos = Hola::Calculos.resumen([grupo])

        assert_equal(1, datos[:caras])
        assert_in_delta(20_000.0, datos[:area_mm2], 0.01)
      end

      def test_resumen_sin_caras
        linea = Sketchup.active_model.entities.add_line([0, 0, 0], [10.mm, 0, 0])

        datos = Hola::Calculos.resumen([linea])

        assert_equal(0, datos[:caras])
        assert_in_delta(0.0, datos[:area_mm2], 1e-9)
      end

      private

      def dibujar_rectangulo(entidades, ancho, alto)
        entidades.add_face([0, 0, 0], [ancho, 0, 0], [ancho, alto, 0], [0, alto, 0])
      end

    end
  end
end

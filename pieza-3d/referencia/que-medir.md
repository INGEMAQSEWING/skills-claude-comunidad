# Qué medidas pedir (una sola tanda, de 3 a 8)

## Orden
0. **Códigos y conteos**: número del rodamiento, tornillo, dientes, agujeros.
1. **Una medida total** (largo o diámetro exterior): da la escala y sirve de control.
2. **Lo que encaja** (con calibrador): ejes y agujeros, distancia entre centros, espesores, profundidades
   que no se ven, paso de rosca, diámetro exterior del engranaje, recorrido de lo que se mueve.
3. **Uso**: carga, temperatura, sol/intemperie, cerca del plasma, material de la original.

## Cómo medir (para explicarle al usuario)
- Diámetro de un agujero: puntas de adentro del calibrador, girando hasta la medida más grande.
- Distancia entre centros de dos agujeros iguales: medir de borde exterior a borde exterior y restar un diámetro.
- Profundidad: la varilla del final del calibrador.
- Paso de rosca: medir 10 hilos y dividir entre 10 (o usar un peine de roscas).
- Si la pieza está gastada o rota, medir en la parte sana; avisar qué está gastado.

## Por tipo de pieza
| Pieza | Medidas mínimas |
|---|---|
| Soporte / escuadra | largo de cada ala, ancho, espesor, agujeros (diámetro y entre centros) |
| Buje / casquillo | diámetro interior, exterior, largo; pestaña (diámetro y espesor) si tiene |
| Chumacera / alojamiento | código del rodamiento, altura del eje, entre tornillos |
| Engranaje | dientes (contar), diámetro exterior, ancho, eje (diámetro y si tiene plano o cuña) |
| Polea | dientes o diámetro, ancho de la correa, eje |
| Tapa | diámetro o lados, alto, espesor, cómo cierra (rosca, clip, a presión) |
| Perilla / manija | eje (diámetro y forma), alto, diámetro exterior |

## Tablas de piezas estándar
**Rodamientos (interior × exterior × ancho, mm):** 608 = 8×22×7 · 625 = 5×16×5 · 626 = 6×19×6 ·
6000 = 10×26×8 · 6001 = 12×28×8 · 6200 = 10×30×9 · 6201 = 12×32×10 · 6202 = 15×35×11 · 6203 = 17×40×12 ·
6204 = 20×47×14 · 6205 = 25×52×15. (En bd_warehouse: `SingleRowDeepGrooveBallBearing("M8-22-7")`.)

**Tornillos métricos ISO (diámetro – paso grueso):** M3-0,5 · M4-0,7 · M5-0,8 · M6-1 · M8-1,25 · M10-1,5 · M12-1,75.
Cabeza Allen (ISO 4762): diámetro de cabeza ≈ 1,5–1,7 × d; alto de cabeza = d.
Tuerca hexagonal (ISO 4032), entre caras: M3 5,5 · M4 7 · M5 8 · M6 10 · M8 13 · M10 16 · M12 18.

**Pulgadas:** si las medidas dan números redondos en pulgadas (6,35 = 1/4"; 9,525 = 3/8"; 12,7 = 1/2";
19,05 = 3/4"; 25,4 = 1"), la pieza se diseñó en pulgadas: usar esos valores exactos.

**Engranajes:** módulo m = diámetro exterior ÷ (dientes + 2). Diámetro primitivo = m × dientes.
Distancia entre ejes de dos engranajes = m × (z1 + z2) ÷ 2. Módulos comunes: 0,5 · 0,8 · 1 · 1,25 · 1,5 · 2 · 2,5 · 3.

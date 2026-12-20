# Reglas de diseño para impresión 3D por filamento (FDM), boquilla 0,4 mm

Reglas de partida. Cada impresora es distinta: con el **cupón de holguras** impreso en la máquina real
se ajustan (por ejemplo, si el pasador de 5 mm gira suave en el agujero de 5,1 en vez de 5,2).

## Holguras (agujero respecto al eje o pieza que entra)
| Caso | Regla |
|---|---|
| Eje que gira o desliza | agujero **+0,2 mm** |
| Ajuste a presión (rodamiento, buje, pasador) | agujero **−0,1 mm** |
| Dos piezas impresas que se mueven entre sí | **0,3 mm** o más por lado |
| Paso libre de tornillo Mx | **x + 0,5 mm** (M3 → 3,5 · M4 → 4,5 · M5 → 5,5 · M6 → 6,6 · M8 → 8,8) |
| Inserto de latón M3 (calor) | agujero **3,9 mm**, pared alrededor 2 mm, 1 mm más profundo que el inserto |
| Tuerca hexagonal atrapada | entre caras + 0,3 mm |
| Agujeros horizontales (acostados) | salen más chicos y "ovalados": +0,2 mm extra o forma de gota |

## Formas
| Regla | Valor |
|---|---|
| Pared mínima, pieza funcional | 1,6 mm (4 perímetros de 0,4) |
| Pared mínima, pieza de forma | 1,2 mm |
| Voladizo sin soporte | hasta 45° desde la vertical |
| Puentes (techos planos entre dos apoyos) | hasta ~10 mm sin soporte |
| Detalle mínimo / texto en relieve | 0,8 mm de ancho, letra de 3 mm o más |
| Esquinas que reciben carga | redondear (filete) 1–3 mm |
| Techo de un agujero acostado grande | forma de gota o chaflán de 45° |

## Resistencia y orientación
- La pieza es **más débil entre capas** (en Z). Orientar para que la fuerza principal vaya a lo largo de las capas.
- Ganchos, pestañas y clips: que la parte que se dobla quede acostada en la cama.
- Agujeros que deben quedar redondos y precisos: con el eje en vertical (Z).

## Engranajes impresos
- Módulo 1,5 o más (dientes más grandes aguantan mejor). Ángulo de presión 20° (25° si es muy cargado).
- Juego entre dientes: 0,1–0,2 mm. Ancho del diente ≥ 8 × módulo si transmite fuerza.
- Material: nylon (mejor) o PETG. Nunca PLA en algo que se caliente.

## Materiales
| Material | Para qué | Temp. aprox. | Notas |
|---|---|---|---|
| PLA | probar la forma, piezas sin carga | se ablanda a ~55 °C | fácil de imprimir |
| PETG | piezas funcionales del taller | ~70 °C | tenaz, el más recomendado para empezar |
| ASA | sol, intemperie, **cerca del plasma** | ~90 °C | impresora cerrada |
| ABS | calor | ~90 °C | se tuerce; mejor ASA |
| Nylon (PA) | engranajes, bujes, roce, golpes | ~80–100 °C | hay que secarlo |
| TPU | piezas flexibles (topes, empaques) | — | imprimir lento |

## Parámetros sugeridos para la ficha
- Funcional: capa 0,2 mm · 4 perímetros · 5 capas arriba/abajo · relleno 40 % giroide.
- Crítica (si se insiste en imprimirla): 6 perímetros · relleno 60–100 %.
- Forma: capa 0,2–0,28 · 2–3 perímetros · relleno 15 %.

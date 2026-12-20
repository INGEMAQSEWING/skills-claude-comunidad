# Diccionario de formas (palabras del taller → cómo se hace en build123d)

| Palabra del taller | Qué es | En build123d |
|---|---|---|
| Ala, oreja, pestaña | lámina que sale de la pieza, casi siempre con agujero | `Box` + `Hole`, o perfil en `BuildSketch` + `extrude` |
| Escuadra, ele | dos alas a 90° | perfil en L (`Polyline`) + `extrude`; filete en el doblez interior |
| Nervio, costilla | refuerzo delgado triangular entre dos caras | `Polyline` triangular + `extrude(amount=espesor, both=True)` |
| Buje, casquillo | tubo corto | `Cylinder` − `Hole` |
| Pestaña de buje, brida | disco en un extremo | `Cylinder` más ancho y delgado |
| Chaflán | esquina cortada a 45° | `chamfer(aristas, d)` |
| Filete, redondeo | esquina redonda | `fillet(aristas, r)` |
| Avellanado | agujero en cono para tornillo de cabeza plana | `CounterSinkHole` |
| Caja de tornillo, cajera | agujero escalonado para cabeza Allen | `CounterBoreHole` |
| Ranura, colisa | agujero alargado para ajustar | `SlotCenterToCenter` + `extrude(mode=Mode.SUBTRACT)` |
| Cuñero, chavetero | ranura rectangular en el eje o en el agujero | `Rectangle` + corte |
| Eje en D, plano | eje redondo con una cara plana | círculo − rectángulo (ver ejemplo 3) |
| Moleteado | textura para agarrar | ranuras repetidas con `PolarLocations` (o dejarlo liso) |
| Clip, gancho | pestaña flexible que encaja | brazo delgado (1,5–2 mm) con diente al final; imprimir acostado |
| Rosca | tornillo o tuerca | `bd_warehouse.thread` (mejor: inserto de latón o tuerca atrapada) |
| Alojamiento | hueco donde entra un rodamiento o tuerca | `Hole` con la holgura a presión |
| Cubo | parte central gruesa de una rueda o engranaje | `Cylinder` sobre la cara |
| Patrón circular | agujeros repetidos alrededor | `PolarLocations(radio, cantidad)` |
| Patrón en fila | agujeros repetidos en línea | `GridLocations(dx, dy, nx, ny)` |
| Vaciado, aligeramiento | quitar material de adentro | `offset(amount=-pared, openings=cara)` |

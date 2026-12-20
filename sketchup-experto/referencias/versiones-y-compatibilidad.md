# Versiones de SketchUp, Ruby y formato de archivo

## 1. Qué Ruby trae cada SketchUp (notas oficiales de la API)

| SketchUp | Ruby | Navegador de HtmlDialog (CEF) | Novedades útiles de la API |
|---|---|---|---|
| 8 | 1.8.6 (Win) | — | — |
| 2014 | 2.0.0 | — | Ruby moderno, `.rbz` |
| 2015 | 2.0 | — | menú "Plugins" pasa a llamarse "Extensions" (el nombre viejo sigue sirviendo), `Group#definition` |
| **2017** (y **Make 2017**) | **2.2.4** | 52 | **UI::HtmlDialog**, `Sketchup::Http`, `UI::Notification`, `Entity#persistent_id`, `InstancePath`, Administrador de extensiones; **solo 64 bits** (verificar) |
| 2018 | 2.2.4 | 56 | API de LayOut, `ImageRep`, `Materials#unique_name` |
| 2019 | 2.5.1 (2019.2: 2.5.5) | 64 | Estilos de línea, `Tool#onMouseWheel` (2019.2), `Selection#invert` |
| 2020 | 2.5.5 | — | "Capas" pasan a llamarse "Etiquetas" (en Ruby siguen siendo `Layer`); `Entities#weld` (2020.1) |
| 2021 | 2.7.1 (2021.1: 2.7.2) | 88 (2021.1) | **Formato de archivo nuevo**, `LayerFolder` (carpetas de etiquetas), menú Developer (2021.1) |
| 2022 | 2.7 | — | `Sketchup::EntitiesBuilder` (crear mucha geometría rápido), `UI::Command#proc` |
| 2023 | 2.7 | — | `Sketchup::Overlay` (dibujar encima de la vista), `Sketchup.require` ignora `.rbs` |
| **2024** | **3.2.2** | 112 | Motor gráfico nuevo |
| 2025 | 3.2 | 128 | OpenSSL 3.3.1 |
| 2026 | 3.2 | 137 | `HtmlDialog#hide` para modales (2026.1) |
| 2027 | 3.4.9 | 149 | Callbacks de HtmlDialog devuelven arreglos/hash a JS |

Para saberlo en el equipo: Consola Ruby → `Sketchup.version` y `RUBY_VERSION`.

## 2. SketchUp Make 2017

- Fue la última versión de escritorio sin costo de Trimble, **solo para uso personal / no comercial** según su licencia. Un taller que vende piezas es uso comercial: avisar al usuario (decisión suya). Revisar la licencia que muestra el instalador.
- API Ruby = la de SketchUp 2017 completa: **sí tiene `UI::HtmlDialog`** (Chromium 52), Administrador de extensiones e instalación de `.rbz`. Ruby 2.2.4.
- No trae los exportadores/importadores de la versión Pro (DWG/DXF, etc.); para DXF de corte hay que escribirlo con Ruby (ver `desdoblar-caras.md`) o pasar por EDWIN CNC 3D.
- Guarda en formato **clásico** (pre-2021). Un `.skp` 2021+ **no abre** en Make 2017: guardarlo como versión 2017 desde un SketchUp nuevo (*Archivo ▸ Guardar como ▸ versión*), o abrirlo en EDWIN CNC 3D (openskp lee ambos).
- Ya no recibe actualizaciones; el acceso a Extension Warehouse / 3D Warehouse desde dentro del programa puede fallar (no verificado). Descargar modelos desde el navegador y abrirlos.
- SketchUp para navegador (SketchUp Free / Web) **no** ejecuta plugins Ruby.

## 3. Escribir Ruby que corra en 2.2 (Make 2017) y en 3.x (2024+)

| Evitar (no existe en Ruby 2.2) | Usar en su lugar |
|---|---|
| `obj&.metodo` (2.3) | `obj && obj.metodo` |
| `<<~TEXTO` (2.3) | `<<-TEXTO` o concatenar con `\` |
| `arr.sum` (2.4) | `arr.inject(0.0) { |s, x| s + x }` |
| `hash.transform_values` (2.4) | `Hash[hash.map { |k, v| [k, f(v)] }]` |
| `valor.clamp(a, b)` (2.4) | `[[valor, a].max, b].min` |
| `hash.dig` / `arr.dig` (2.3) | acceso paso a paso |
| `then` / `yield_self` (2.6 / 2.5) | variable intermedia |
| `filter_map` (2.7), `_1` (2.7), `...` (2.7) | `map` + `compact`, nombres de bloque |
| `rescue` dentro de `do…end` sin `begin` (2.5) | `begin … rescue … end` dentro del bloque |
| `Hash#except` (3.0), `=>` en una línea (3.0) | `reject { |k, _| … }` |
| `Integer` vs `Fixnum` | en 2.2 existen `Fixnum`/`Bignum`; preguntar siempre `is_a?(Integer)` (funciona en las dos) |

Al revés (3.x estricto):
- Argumentos de palabra clave: en Ruby 3 un `Hash` ya no se convierte solo en `clave:`. Llamar con `metodo(**opciones)` o pasar las claves explícitas.
- Cadenas literales pueden venir congeladas si el archivo tiene `# frozen_string_literal: true`: usar `+''` o `String.new` para construir texto.
- `File.exists?` ya no existe en 3.2: usar `File.exist?` (también sirve en 2.2).

Detección segura de funciones nuevas: `if Sketchup::Entities.method_defined?(:build)` (EntitiesBuilder) o `if defined?(UI::HtmlDialog)`. Versión: `Sketchup.version.to_i >= 17`.

## 4. Formato de archivo .skp / .skb

| Época | Cómo es por dentro | Lo lee openskp |
|---|---|---|
| 2013–2020 ("clásico") | Cabecera `FF FE FF 0E` + texto UTF-16 "SketchUp Model" + flujo binario MFC (CArchive) | Sí (`legacy.py`) |
| 2021 en adelante | **Misma cabecera** + un **ZIP** adentro (`model.dat`, `meta/meta.dat`, texturas) | Sí (`_core.py`) |

- Por eso un .skp 2021+ "es un ZIP": 7-Zip o Python `zipfile` lo abren aunque tenga la cabecera delante. Útil para sacar texturas a mano.
- **.skb** = respaldo automático que SketchUp guarda al lado del .skp (la versión anterior). Mismo formato: **copiarlo** con extensión `.skp` para abrirlo (en SketchUp o en openskp). No renombrar el original: copiar.
- Saber de qué tipo es un archivo: `plantillas/openskp/leer_skp.py` lo dice (busca `PK\x03\x04` en los primeros 4 KB).
- Versiones viejas no abren archivos nuevos. SketchUp nuevo sí abre los viejos.
- 3D Warehouse ofrece descargar cada modelo en varias versiones (ej. "SketchUp 2017"): para Make 2017 escoger esa.

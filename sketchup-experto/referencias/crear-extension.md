# Crear una extensión (plugin) de SketchUp paso a paso

## 1. Cómo es una extensión por dentro

```
Plugins/                                  ← carpeta de plugins de SketchUp
├─ edwin_cnc_hola.rb                      ← CARGADOR: solo registra (nombre, versión, autor)
└─ edwin_cnc_hola/                        ← carpeta con el MISMO nombre (mayúsculas iguales)
   ├─ main.rb                             ← código principal: menús, acciones
   ├─ calculos.rb                         ← lógica pura (fácil de probar)
   ├─ iconos/hola_16.png, hola_24.png     ← (opcional) íconos de barra
   └─ html/…                              ← (opcional) páginas para UI::HtmlDialog
```

- El **.rbz** es un ZIP renombrado que contiene **exactamente** esas dos cosas: el `.rb` cargador y su carpeta.
- Nombre con prefijo propio para no chocar con otros: `edwin_cnc_<algo>`. Módulo: `EdwinCNC::<Algo>`. No usar "SketchUp" ni "Trimble" en el nombre del archivo ni de la extensión (Extension Warehouse lo rechaza).

## 2. Plantilla lista

Copiar `plantillas/extension-base/` (código propio de EDWIN CNC, sin código GPL):

| Archivo | Para qué |
|---|---|
| `edwin_cnc_hola.rb` | Cargador. `SketchupExtension.new('EDWIN CNC Hola', 'edwin_cnc_hola/main')` + `Sketchup.register_extension(ext, true)` dentro de `unless file_loaded?(__FILE__)` |
| `edwin_cnc_hola/main.rb` | Menú *Extensiones ▸ EDWIN CNC ▸ Hola* y clic derecho. Cuenta caras (también dentro de grupos/componentes) y muestra el área en mm². Trae un segundo ejemplo, *Marcar caras*, que sí cambia el modelo dentro de una operación |
| `edwin_cnc_hola/calculos.rb` | Funciones puras: `pulg2_a_mm2`, `caras_con_transformacion`, `resumen`, `formato_numero` |
| `tests/TC_EdwinCNC_Hola.rb` | Pruebas TestUp 2 (no van dentro del .rbz) |
| `.rubocop.yml` | Reglas de SketchUp para RuboCop (objetivo SketchUp 2017 / Ruby 2.2) |
| `empaquetar.py` | Arma `dist/edwin_cnc_hola-<versión>.rbz` con rutas `/` correctas |
| `LEEME.md` | Cómo instalar y probar, para el usuario |

Para un plugin nuevo: renombrar los tres nombres (archivo, carpeta, módulo) y el texto de `SketchupExtension.new`. Buscar y reemplazar `edwin_cnc_hola` → `edwin_cnc_nuevo` y `Hola` → `Nuevo`.

## 3. Reglas del cargador (archivo raíz)

1. `require 'sketchup.rb'` y `require 'extensions.rb'`.
2. Todo dentro del módulo propio.
3. Solo crea el `SketchupExtension`, le pone `description`, `version`, `copyright`, `creator`, y registra con `true` (carga por defecto).
4. La ruta va **sin `.rb`** (`'edwin_cnc_hola/main'`), así funciona aunque Extension Warehouse lo encripte (`.rbe`).
5. **No** carga otros archivos, **no** revisa la versión de SketchUp, **no** crea menús. Si hace falta exigir versión, hacerlo en `main.rb` con un mensaje claro.

## 4. Reglas del código principal

- Cargar archivos propios con `Sketchup.require 'edwin_cnc_hola/calculos'` (sin extensión). Para la biblioteca de Ruby (`json`, `set`) sí se usa `require`.
- Menús y barras dentro de `unless file_loaded?(__FILE__) … file_loaded(__FILE__) end`.
- Acciones que cambian el modelo: `start_operation` / `commit_operation` / `abort_operation` (ver `api-ruby-esencial.md` §3).
- Atrapar errores en cada acción del menú (`rescue StandardError => e` + `UI.messagebox`) para que un error no deje una operación abierta.
- Constantes y estado dentro del módulo (`@ultima_carpeta`, `DICCIONARIO = 'EdwinCNC'.freeze`), nunca `$variables`.
- Preferencias del usuario: `Sketchup.write_default('EdwinCNC_Hola', 'clave', valor)`.
- No escribir en la carpeta de instalación del plugin (puede no tener permiso); guardar en una carpeta que elija el usuario o en `Sketchup.temp_dir` (2016+).

## 5. Dónde van los plugins (Windows)

| Versión | Carpeta Plugins |
|---|---|
| 2017 (y Make 2017) | `%AppData%\SketchUp\SketchUp 2017\SketchUp\Plugins` |
| 2024 | `%AppData%\SketchUp\SketchUp 2024\SketchUp\Plugins` |
| Regla general | `Sketchup.find_support_file('Plugins')` en la Consola Ruby lo dice exacto |

## 6. Instalar y probar

1. Empaquetar: `py -3 -I empaquetar.py` → `dist\edwin_cnc_hola-1.0.0.rbz`.
2. En SketchUp: *Ventana ▸ Administrador de extensiones ▸ Instalar extensión* → elegir el `.rbz` (2017+). En versiones viejas: *Preferencias ▸ Extensiones ▸ Instalar extensión*.
3. Durante el desarrollo es más cómodo copiar el `.rb` y la carpeta directo a Plugins, y recargar desde la Consola Ruby (*Ventana ▸ Consola Ruby*): `load 'edwin_cnc_hola/main.rb'` (gracias a `file_loaded?` no se duplican los menús, pero los cambios en métodos sí se aplican).
4. Consola Ruby útil: `Sketchup.version`, `RUBY_VERSION`, `Sketchup.active_model.selection.to_a`.
5. Probar: sin selección, solo líneas, caras sueltas, grupo escalado, componente repetido, Ctrl+Z después de la acción, cerrar y abrir SketchUp.

## 7. Pruebas automáticas (TestUp 2)

- TestUp 2 (MIT, github.com/SketchUp/testup-2) se instala como extensión `.rbz` y corre pruebas Minitest **dentro** de SketchUp. Clases `TC_*` que heredan de `TestUp::TestCase`; `start_with_empty_model` en `setup`.
- Esquema Preparar / Actuar / Comprobar separados por una línea en blanco; una prueba = un comportamiento; flotantes con `assert_in_delta`.
- En Make 2017 debería funcionar (es Ruby + Minitest), pero **no está verificado**; si pide la gem minitest, la página de TestUp explica cómo.

## 8. Proyecto completo para VS Code (opcional)

La plantilla oficial `github.com/SketchUp/sketchup-extension-vscode-project` (MIT) trae: `src/` con el plugin, `tests/`, `.rubocop.yml`, `.vscode/` (tareas para depurar con el depurador de Ruby de SketchUp), `Gemfile` (rubocop-sketchup, sketchup-api-stubs para autocompletar), `DEBUGGING.md`, y **reglas para Claude** en `.claude/rules/` (fundamentos, operaciones, geometría, herramientas, rendimiento, pruebas, HtmlDialog). Si el usuario instala Ruby algún día, conviene partir de ahí. Hoy no hay Ruby en el PC: se escribe el código con cuidado y se prueba directamente en SketchUp.

## 9. Encriptar / firmar

- Extension Warehouse encripta solo al publicar; **no** pre-encriptar.
- Fuera de Extension Warehouse se puede firmar en el *Extension Signing Portal* de SketchUp para que no salga la advertencia de "extensión sin firma" (la política de carga se ve en el Administrador de extensiones ▸ engranaje; si está en "solo firmadas", cambiarla a "identificar sin firma" para probar; el nombre exacto de la opción en Make 2017 está por verificar). Para pruebas propias no hace falta.

# Reglas de calidad (lo que revisa Extension Warehouse y RuboCop-SketchUp)

Fuentes: requisitos oficiales https://ruby.sketchup.com/file.extension_requirements.html y las reglas `SketchupRequirements` de github.com/SketchUp/rubocop-sketchup (MIT). Aunque el usuario no publique en Extension Warehouse, seguirlas evita chocar con otros plugins del mismo PC.

## A. Requisitos (si no se cumplen, rechazan el plugin)

| Regla (nombre en RuboCop) | Qué significa en sencillo |
|---|---|
| FileStructure | El .rbz trae solo el `.rb` raíz y su carpeta del mismo nombre (mayúsculas iguales) |
| MinimalRegistration | El `.rb` raíz no carga otros archivos; solo registra |
| SketchupExtension / RegisterExtension | Un solo `SketchupExtension` por plugin, creado en el `.rb` raíz, registrado con carga por defecto (`true`) |
| SketchupRequire | Cargar archivos propios con `Sketchup.require` y **sin** `.rb` (por la encriptación `.rbe`) |
| ExtensionNamespace | Todo el código dentro de **un solo** módulo raíz propio (`EdwinCNC`) |
| GlobalConstants / GlobalMethods / GlobalInclude | No definir constantes ni métodos fuera del módulo, ni `include` en el nivel global |
| GlobalVariables / LanguageHandlerGlobals | Sin `$variables` propias |
| ApiNamespace / RubyCoreNamespace / RubyStdLibNamespace / ShippedExtensionsNamespace | No modificar clases de SketchUp, de Ruby, de su biblioteca estándar ni las extensiones que trae SketchUp |
| LoadPath | No tocar `$LOAD_PATH` |
| (requisito) | No tocar `ENV` |
| Exit | Nada de `exit` / `exit!`; usar `return`, `next`, `break` o `raise` |
| DebugMode | No cambiar el modo de depuración de SketchUp |
| GemInstall | No instalar gems; si hace falta código de una gem, copiarlo dentro del propio módulo (respetando su licencia) |
| InitializeEntity | No hacer `Sketchup::Face.new` etc.; usar `entities.add_*` |
| ObserversStartOperation | Si un observador cambia el modelo, la operación debe ser transparente (4.º argumento `true`) |
| GetExtensionLicense | (Plugins de pago) la revisión de licencia en el mismo método que la lógica, con el ID escrito ahí |

Otros requisitos del documento oficial:
- Funcionar como se anuncia, ser seguro y **legible** (sin ofuscar, sin binarios compilados).
- Sin `puts`/`print`/`p` sueltos en la versión final (sí detrás de una bandera de depuración).
- Sin `eval`. Sin `UI::WebDialog` (usar `UI::HtmlDialog`).
- **Deshacer**: varias llamadas de dibujo = una sola operación; cambios de atributos también en operación con nombre claro.
- No perder datos: no borrar, sobrescribir, **guardar** ni **purgar** el modelo sin preguntar.
- No auto-actualizarse (descargar e instalar versiones nuevas por su cuenta).
- No pre-encriptar; título y versión del formulario = los del `SketchupExtension`.
- No se aceptan "librerías" que solo sirven a otros plugins.

## B. Otras observaciones que suelen hacer los revisores

(Resumen de la guía de revisión que trae la plantilla oficial de VS Code.)
- Inyección de código: al pasar datos a `execute_script` usar `JSON.generate`; en HTML usar `textContent` o escapar; nunca `innerHTML` con texto del usuario.
- Comandos del sistema: forma de arreglo (`system('programa', arg1, arg2)`) para que el shell no interprete caracteres.
- Recursos remotos (internet) dentro de páginas `file://` dan problemas.
- Nombres de comandos con Mayúscula Inicial; títulos sin guiones bajos.
- Íconos vectoriales (SVG en Windows, PDF en Mac) mejor que PNG; fondo transparente.
- `rescue` vacío que se traga errores: mal. Al menos avisar.
- No reinventar `Length`: usar `to_l`, `format_length`, `.mm`.
- Espacio de nombres demasiado corto (iniciales como `EC`): mejor `EdwinCNC`.
- Año de copyright fijo y actual (no calculado con `Time.now`).
- No escribir dentro de la carpeta de instalación del plugin.

## C. Rendimiento (SketchupPerformance)

- `grep(Sketchup::Face)` en vez de recorrer y preguntar.
- `is_a?` en vez de `typename`.
- Borrar en bloque con `erase_entities`; nunca borrar mientras se recorre la misma colección (usar `.to_a`).
- `start_operation(nombre, true)` para no redibujar a cada paso.
- `selection.add(lista)` de una vez, no uno por uno.
- Métodos de `Geom` (C++) en vez de cuentas a mano: `vector_to`, `offset`, `distance`, `Geom.linear_combination`.

## D. Lista rápida antes de entregar un plugin EDWIN CNC

- [ ] Archivo raíz `edwin_cnc_<x>.rb` + carpeta `edwin_cnc_<x>/`, módulo `EdwinCNC::<X>`.
- [ ] `Sketchup.require` sin `.rb`; ningún `require_relative`.
- [ ] Sin `$`, sin `puts`, sin `eval`, sin `exit`, sin tocar `ENV`/`$LOAD_PATH`.
- [ ] Toda acción que cambia el modelo en una operación con nombre en español claro; `abort_operation` en el `rescue`.
- [ ] Menús con `file_loaded?`.
- [ ] Unidades: entradas con `.mm`, salidas con `.to_mm` / × 645.16 para áreas.
- [ ] Funciona en Ruby 2.2 si el destino es Make 2017 (ver `versiones-y-compatibilidad.md`).
- [ ] Probado: sin selección, selección rara, grupos escalados, deshacer, recargar.
- [ ] Textos públicos sin la palabra "gratis".
- [ ] Licencia clara en cada archivo (código propio: Copyright EDWIN CNC; si se toma código GPL, el plugin entero debe ser GPL-3).

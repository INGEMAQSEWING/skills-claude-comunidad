# Fuentes (leídas el 2026-11-22) y sus licencias

Solo se leyeron en la web; no se instaló ni se clonó nada. El código de la plantilla `plantillas/extension-base/` es propio de EDWIN CNC (no copia código de estas fuentes).

| Fuente | Enlace | Licencia | Qué se tomó |
|---|---|---|---|
| Documentación oficial de la API Ruby | https://ruby.sketchup.com/ | Documentación de Trimble (consulta) | Firmas de métodos (`Face#area(trans)`, `start_operation`, `UI.menu`, `HtmlDialog`), versiones de Ruby y CEF |
| Notas de versión de la API | https://ruby.sketchup.com/file.ReleaseNotes.html | Documentación de Trimble | Tabla Ruby por versión, novedades por año |
| Requisitos de Extension Warehouse | https://ruby.sketchup.com/file.extension_requirements.html | Documentación de Trimble | Lista de requisitos (`reglas-calidad.md`) |
| Tutoriales y ejemplos oficiales | https://github.com/SketchUp/sketchup-ruby-api-tutorials | MIT | Patrón cargador + `main.rb` (Hello Cube), herramientas, VCB, inferencias |
| RuboCop-SketchUp | https://github.com/SketchUp/rubocop-sketchup (manual: `manual/cops_requirements.md`) | MIT | Nombres y sentido de las reglas `SketchupRequirements`, `.rubocop.yml` |
| Plantilla de proyecto VS Code | https://github.com/SketchUp/sketchup-extension-vscode-project | MIT | Estructura `src/ tests/`, `.rubocop.yml`, reglas `.claude/rules/*` (fundamentos, operaciones, geometría, herramientas, rendimiento, pruebas), guía de revisión |
| TestUp 2 | https://github.com/SketchUp/testup-2 | MIT | Pruebas Minitest dentro de SketchUp (`TestUp::TestCase`, `start_with_empty_model`) |
| Ejemplos de HtmlDialog | https://github.com/SketchUp/htmldialog-examples | (ver repo) | Referencia citada por la plantilla oficial; no se leyó a fondo |
| sketchup-ai-skill (euphraetes) | https://github.com/euphraetes/sketchup-ai-skill | MIT | Ideas: validar geometría, observadores diferidos, guardas de versión, lista de errores conocidos. Varios "bugs conocidos" que menciona (área con componentes pegados 2023–24, Enter en 2026, `fetch` en HtmlDialog 2024) **no están verificados**. Su ejemplo de observador usa `return` dentro de `UI.start_timer { }`: en Ruby eso da error; usar `next` |
| Unwrap and Flatten Faces (Alex Schreyer) | https://github.com/alexschreyer/SketchUp-Flatten-Plugin · https://www.alexschreyer.net/projects/flatten-faces-plugin/ | **GPL-3** (dice `license.txt`) | Explicación del algoritmo (cadena aleatoria + giro sobre la arista común). No se copió código |
| openskp | https://github.com/iamahsanmehmood/openskp · PyPI `openskp` | MIT | Código local leído (v1.6.0): `SkpFile`, `SkpModel`, `build_scene`, exportadores |
| IngeTrazo / EDWIN CNC 3D | https://github.com/ingelibre/ingetrazo · https://github.com/INGEMAQSEWING/edwin-cnc-3d | GPL-3.0-or-later | Arquitectura Python + PySide6, `formats/skp_openskp.py`, `core/edwin_desdoblar.py` |

## Para seguir aprendiendo

- Foro oficial de desarrolladores: https://forums.sketchup.com/c/developers/ruby-api
- SketchUcation (plugins y foro clásico): https://sketchucation.com
- Stubs para autocompletar en un editor: gem `sketchup-api-stubs` (MIT).
- Otros desdobladores para comparar ideas: Flattery (papercraft, SketchUcation), Export Paper Model de Blender (GPL), Boundary First Flattening (superficies no desarrollables).

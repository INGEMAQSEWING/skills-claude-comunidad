# Skills de Claude Code para la comunidad

Cinco skills en español, hechas por EDWIN CNC y usadas en trabajos reales. Una skill es un conjunto de instrucciones y programas que le enseña a [Claude Code](https://claude.com/claude-code) a hacer un trabajo.

| Skill | Para qué sirve | Qué necesita |
|---|---|---|
| `corel11` | Manejar CorelDRAW 11 desde Python: medir, acomodar, vectorizar y exportar | Windows, CorelDRAW 11, Python con pywin32 |
| `pieza-3d` | Pasar una pieza real a 3D con fotos y medidas de calibrador, y sacar STL, 3MF, STEP o DXF | Windows; correr `pieza-3d/scripts/instalar.ps1`. Blender es opcional |
| `render-realista` | Imágenes 3D tipo foto, hechas por código | Blender |
| `sketchup-experto` | Crear plugins de SketchUp, leer archivos .skp y desdoblar lámina | Python con openskp para leer .skp |
| `redes-sociales` | Publicaciones, guiones y calendarios, con un perfil por marca | Nada más |

## Cómo instalarlas

1. Descarga el repositorio: botón verde **Code → Download ZIP**, y descomprímelo.
2. Copia las carpetas que quieras a la carpeta `.claude/skills` de tu usuario. En Windows: `C:\Users\TU-USUARIO\.claude\skills\`.
3. Cierra y abre Claude Code.

Luego pídele el trabajo con tus palabras. Por ejemplo: «hazme el repuesto de esta pieza», con las fotos.

## Ten en cuenta

- Trabaja siempre sobre copias de tus archivos.
- En `pieza-3d`, mide con calibrador lo que encaja. Una pieza impresa no reemplaza una pieza de seguridad.
- Las fuentes y licencias consultadas para SketchUp están en `sketchup-experto/referencias/fuentes.md`.
- Son proyectos independientes, sin relación con Corel, Trimble, Blender ni las redes sociales mencionadas.

## Licencia

[MIT](LICENSE) © 2026 EDWIN CNC. Puedes usarlas, modificarlas y compartirlas conservando el aviso de licencia. Se entregan sin garantía.

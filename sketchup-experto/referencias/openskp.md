# openskp: leer .skp sin SketchUp (Python)

- Paquete: **openskp** 1.6.0, licencia **MIT**, autor Ahsan Mehmood.
- **Instalar SOLO** desde PyPI (`pip install openskp`) o desde `github.com/iamahsanmehmood/openskp`. Hay copias en GitHub/PyPI con nombres parecidos que traen **malware**: revisar autor y enlace antes de instalar cualquier cosa "openskp".
- Conviene un entorno propio (`python -m venv`). Usar: `python -I script.py`.
- EDWIN CNC 3D lo usa fijado a un commit de `github.com/iamahsanmehmood/openskp` (ver `requirements.txt` del repo) desde `formats/skp_openskp.py` → `openskp.SkpFile.open(str(ruta)).parse()`.
- Lee archivos **2013 a 2026** (clásicos y 2021+). También **escribe** .skp (`openskp.create`, `open_existing`), pero EDWIN CNC 3D tiene la exportación a .skp apagada.

## 1. Abrir y leer (datos crudos)

```python
from openskp import SkpFile

skp = SkpFile.open("tolva.skp")      # exige extensión .skp (si es .skb, copiarlo a .skp)
m = skp.parse()                      # SkpModel, liviano

m.version          # '{17.2.2555}' (versión de SketchUp que lo guardó)
m.units            # 'Millimeter' en archivos 2021+; None en clásicos
m.layers           # [Layer(name=...)]  (capas = "etiquetas")
m.materials, m.materials_by_id
m.root             # Definition implícita = lo dibujado en la raíz del modelo
m.definitions      # {id: Definition} grupos y componentes
```

`Definition`: `name`, `is_group` (grupo o componente), `vertices` {id: Vertex(x, y, z)} en **pulgadas**, `edges` {id: Edge(v1_id, v2_id, soft, smooth, hidden, curve_id)}, `faces` {id: Face}, `instances` (hijos colocados), `arcs` {curve_id: ArcCurve} (arcos analíticos reales), `attribute_dictionaries` (2021+).

`Face`: `loops` = lista de lazos; el primero es el borde exterior, los demás huecos; cada lazo = `[(edge_id, sentido), ...]`. `normal`, `material_id`, `back_material_id`, `hidden`, `layer`.
**Ojo**: no confiar en `sentido` (cambió entre versiones); encadenar las aristas por sus vértices, como hace EDWIN CNC 3D (`_ring_raw`) y el ejemplo `plantillas/openskp/leer_skp.py`.

`Instance`: `name`, `ref_idx` (id de la definición), `matrix` = **13 números**: 0–8 giro/escala por filas, 9–11 traslación, 12 = factor `s`:

```python
def transformar(m, x, y, z):
    s = m[12]
    return (s * (m[0]*x + m[1]*y + m[2]*z + m[9]),
            s * (m[3]*x + m[4]*y + m[5]*z + m[10]),
            s * (m[6]*x + m[7]*y + m[8]*z + m[11]))
```

Para el mundo real: recorrer `m.root.instances` → `m.definitions[inst.ref_idx]` → sus `instances`, multiplicando matrices (o usar `build_scene`).

## 2. Escena lista (triángulos en coordenadas del mundo)

```python
escena = skp.build_scene()           # vuelve a leer el archivo; más pesado
escena.glb_primitives                # mallas: positions (METROS, **Y arriba**), normals, uvs, indices
escena.mesh_index                    # nombre, capa, definición de cada malla
escena.curve_sets                    # líneas sueltas (sin cara): points_m, closed, arc
escena.scene_hierarchy               # árbol de instancias (InstanceNode)
```

- Unidades: **metros** y eje **Y arriba** (estilo glTF), a diferencia de `parse()` (pulgadas, Z arriba). Para volver a Z arriba: (x, y, z)glTF → (x, −z, y).
- Componentes repetidos muchas veces: `skp.build_instanced_scene()` guarda la geometría una sola vez + transformaciones.

## 3. Exportar

```python
from openskp.export import stl, dxf, obj, glb, ply, ifc, json_export

stl.export(escena, "pieza.stl", binary=True, scale=1000.0)   # metros → mm
dxf.export(escena, "pieza.dxf", scale=1000.0)                # DXF 3D R2000 (polyface) en mm; ¡por defecto sale en PULGADAS!
dxf.export(escena, "pieza.dxf", scale=1000.0, mode="3dface") # alternativa con 3DFACE
obj.export(escena, "pieza.obj")                              # + pieza.mtl, en metros
glb.export(skp, "pieza.glb")                                 # recibe el SkpFile (ya con parse()), en mm, Y arriba
json_export.export(m, "pieza.json", scene=escena)            # todos los datos
```

- El DXF de openskp es **3D** (mallas): sirve para ver/medir, **no** para cortar. Para plasma hay que desdoblar primero (EDWIN CNC 3D) y sacar el DXF 2D con capas CORTE/MARCADO.
- `glb.export` necesita `trimesh`; con `textures=True` necesita Pillow.

## 4. Ejemplo probado

`plantillas/openskp/leer_skp.py` (probado el 2026-11-22): dice si el archivo es clásico o 2021+, resume definiciones y capas, imprime la primera cara en mm y escribe STL/DXF/OBJ.

```
python -I leer_skp.py "C:\ruta\modelo.skb" "C:\ruta\salida"
```

## 5. Errores típicos

| Error | Causa / arreglo |
|---|---|
| `ValueError: Expected a .skp file` | Es `.skb` u otra extensión: copiar a `.skp` |
| `SkpParseError: bad header magic` | No es un archivo de SketchUp (o está dañado) |
| `SkpParseError: No ZIP container found` | Archivo 2021+ cortado/incompleto |
| Piezas 25,4 veces más grandes o chicas | Mezcla de pulgadas (`parse`) con metros (`build_scene`) |
| Modelo "acostado" | Se tomó Y como altura de un dato de `build_scene` sin convertir |
| Modelo de 3D Warehouse muy pesado | `parse()` primero (liviano); `build_scene()` solo si hace falta; archivos de cientos de MB pueden usar varios GB de RAM (el PC tiene 8 GB) |

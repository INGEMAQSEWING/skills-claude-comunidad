"""Corre DENTRO de Blender (blender -b --factory-startup --python vistas_blender.py -- trabajo.json).
Importa un STL, lo pone en gris mate con luces de estudio y saca una imagen por ángulo
(azimut, elevación en grados), para que Claude compare con las fotos del usuario."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

trabajo = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
try:
    bpy.ops.wm.stl_import(filepath=trabajo["stl"])
except AttributeError:
    bpy.ops.import_mesh.stl(filepath=trabajo["stl"])
obj = [o for o in sc.objects if o.type == "MESH"][0]
mat = bpy.data.materials.new("gris")
if hasattr(mat, "use_nodes"):
    mat.use_nodes = True
b = mat.node_tree.nodes.get("Principled BSDF")
b.inputs["Base Color"].default_value = (0.42, 0.45, 0.48, 1)
b.inputs["Roughness"].default_value = 0.55
obj.data.materials.append(mat)
# bordes marcados para leer la forma
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
try:
    bpy.ops.object.shade_auto_smooth(angle=0.6)        # curvas suaves, aristas vivas
except Exception:
    try:
        obj.data.shade_flat()
    except Exception:
        pass

# centro y tamaño
pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centro, tam = (lo + hi) / 2, max((hi - lo).length, 1.0)

world = bpy.data.worlds.new("w"); sc.world = world
if hasattr(world, "use_nodes"):
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.78, 0.78, 0.78, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
for nombre, rot, energia in (("sol1", (50, 10, 30), 2.2), ("sol2", (60, -10, 200), 0.8), ("sol3", (-40, 0, 120), 0.5)):
    l = bpy.data.lights.new(nombre, "SUN"); l.energy = energia
    o = bpy.data.objects.new(nombre, l); sc.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam); sc.camera = cam
cam_d.type = "ORTHO"; cam_d.ortho_scale = tam * 1.15
for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = name; break
    except TypeError:
        continue
sc.render.resolution_x, sc.render.resolution_y = 900, 700
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = "Standard"
except TypeError:
    pass

for nombre, az, el in trabajo["angulos"]:
    a, e = math.radians(az), math.radians(el)
    # azimut 0 = mirando desde -Y (frente), 90 = desde +X (lado derecho)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centro + d * tam * 3
    cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(Path(trabajo["salida"]) / f"{nombre}.png")
    bpy.ops.render.render(write_still=True)
    print("VISTA", nombre)

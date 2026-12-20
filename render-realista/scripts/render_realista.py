# Render realista "todo por código" (skill render-realista, 2026-12-05).
# Se corre con Blender SIN ventana:
#   blender.exe -b --factory-startup --python render_realista.py -- --receta logo --texto MARCA --acabado oro --salida C:/ruta/prueba
# Recetas: logo | raqueta | glb (importa un modelo .glb/.obj/.stl con --modelo)
# Modos:   final | maqueta | ambos   (maqueta = todo gris arcilla, para el "antes y después")
# Nada se descarga: piso, luces, madera, goma e imperfecciones salen de nodos procedurales.
import bpy, sys, os, math, argparse, random
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--receta', default='logo', choices=['logo', 'raqueta', 'glb'])
ap.add_argument('--texto', default='MARCA')
ap.add_argument('--acabado', default='oro', help='oro, cromo, inox_cepillado, cobre, bronce, aluminio, pintura_brillante...')
ap.add_argument('--color', default='0.75,0.05,0.05', help='color RGB 0-1 para pinturas/placa')
ap.add_argument('--modelo', default='')
ap.add_argument('--modo', default='ambos', choices=['final', 'maqueta', 'ambos'])
ap.add_argument('--ambiente', default='estudio', choices=['estudio', 'taller', 'noche'])
ap.add_argument('--muestras', type=int, default=96)
ap.add_argument('--tam', default='1280x720')
ap.add_argument('--motor', default='CYCLES', choices=['CYCLES', 'EEVEE'])
ap.add_argument('--salida', required=True)
ap.add_argument('--semilla', type=int, default=7)
ap.add_argument('--acercar', type=float, default=1.0, help='>1 acerca la cámara (el objeto llena más la foto)')
ap.add_argument('--nombre', default='', help='nombre del archivo de salida (por defecto la receta)')
A = ap.parse_args(ARGS)
random.seed(A.semilla)
os.makedirs(A.salida, exist_ok=True)
COLOR = tuple(float(x) for x in A.color.split(','))

# Materiales EDWIN (EDWIN CNC 3D) si la variable EDWIN_MATERIALES apunta a su carpeta: metales y pinturas ya afinados.
EDWIN = None
for p in [os.environ.get('EDWIN_MATERIALES', '')]:
    if os.path.isdir(p):
        sys.path.insert(0, p)
        try:
            import edwin_materiales_blender as EDWIN
        except Exception as e:
            print('[render-realista] sin Materiales EDWIN:', e)


def say(*a):
    print('[render-realista]', *a, flush=True)


# ------------------------------------------------------------------ utilidades de nodos
def inp(node, *names):
    for n in names:
        s = node.inputs.get(n)
        if s is not None:
            return s
    return None


def nuevo_mat(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, b


def ruido(nt, escala, detalle=6.0, coords=None):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = escala
    n.inputs['Detail'].default_value = detalle
    if coords is not None:
        nt.links.new(coords, n.inputs['Vector'])
    return n


def rango(nt, sal, a, b, c, d):
    m = nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(sal, m.inputs['Value'])
    m.inputs['From Min'].default_value, m.inputs['From Max'].default_value = a, b
    m.inputs['To Min'].default_value, m.inputs['To Max'].default_value = c, d
    return m.outputs['Result']


def imperfecciones(mat, bsdf, rug_min=None, rug_max=None, huellas=True, relieve=0.02):
    """Lo que hace que algo parezca FOTO: la rugosidad nunca es pareja
    (polvo, huellas, micro rayas) y la superficie tiene un relieve mínimo."""
    nt = mat.node_tree
    s = inp(bsdf, 'Roughness')
    base = s.default_value if not s.links else 0.3
    lo = rug_min if rug_min is not None else max(0.02, base * 0.6)
    hi = rug_max if rug_max is not None else min(1.0, base * 1.6 + 0.05)
    tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    n1 = ruido(nt, 18.0, 8.0, tc)
    fac = rango(nt, n1.outputs['Fac'], 0.35, 0.75, lo, hi)
    if huellas:   # manchas grandes y suaves (huellas, grasa) que suben la rugosidad
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 3.0
        nt.links.new(tc, v.inputs['Vector'])
        man = rango(nt, v.outputs['Distance'], 0.0, 0.35, 0.18, 0.0)
        suma = nt.nodes.new('ShaderNodeMath'); suma.operation = 'ADD'; suma.use_clamp = True
        nt.links.new(fac, suma.inputs[0]); nt.links.new(man, suma.inputs[1]); fac = suma.outputs[0]
    if not s.links:
        nt.links.new(fac, s)
    if relieve > 0 and not inp(bsdf, 'Normal').links:
        n2 = ruido(nt, 140.0, 4.0, tc)
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = relieve
        nt.links.new(n2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], inp(bsdf, 'Normal'))


def mat_acabado(clave, color=None):
    m, b = nuevo_mat('acabado ' + clave)
    if EDWIN is not None and clave in getattr(EDWIN, 'CLAVES', ()):
        if color is not None:
            inp(b, 'Base Color').default_value = (*color, 1)
        try:
            EDWIN.aplicar(m, b, clave)
            return m
        except Exception as e:
            say('Materiales EDWIN falló, uso respaldo:', e)
    metal = not clave.startswith('pintura')
    col = {'oro': (1.0, 0.77, 0.34), 'cromo': (0.86, 0.87, 0.88), 'cobre': (0.95, 0.64, 0.54)}.get(clave, color or (0.7, 0.7, 0.7))
    inp(b, 'Base Color').default_value = (*col, 1)
    inp(b, 'Metallic').default_value = 1.0 if metal else 0.0
    inp(b, 'Roughness').default_value = 0.18 if metal else 0.3
    if not metal:
        c = inp(b, 'Coat Weight', 'Clearcoat')
        if c: c.default_value = 0.6
    imperfecciones(m, b)
    return m


def mat_madera(nombre='madera', clara=True):
    m, b = nuevo_mat(nombre); nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 6.0, 1.0)
    nt.links.new(tc, mp.inputs['Vector'])
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'
    w.inputs['Scale'].default_value = 9.0; w.inputs['Distortion'].default_value = 6.0; w.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs['Vector'], w.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    a, c = ((0.62, 0.43, 0.25), (0.82, 0.64, 0.42)) if clara else ((0.30, 0.17, 0.08), (0.48, 0.30, 0.15))
    cr.color_ramp.elements[0].color = (*a, 1); cr.color_ramp.elements[1].color = (*c, 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], inp(b, 'Base Color'))
    inp(b, 'Roughness').default_value = 0.45
    imperfecciones(m, b, 0.38, 0.6, huellas=False, relieve=0.04)
    return m


def mat_goma(color):
    """Goma de tenis de mesa: casi mate, brillo suave y una textura finísima."""
    m, b = nuevo_mat('goma'); nt = m.node_tree
    inp(b, 'Base Color').default_value = (*color, 1)
    inp(b, 'Roughness').default_value = 0.42
    sh = inp(b, 'Sheen Weight', 'Sheen')
    if sh: sh.default_value = 0.25
    imperfecciones(m, b, 0.32, 0.55, huellas=True, relieve=0.01)
    return m


def mat_arcilla():
    m, b = nuevo_mat('maqueta arcilla')
    inp(b, 'Base Color').default_value = (0.42, 0.42, 0.42, 1)
    inp(b, 'Roughness').default_value = 0.65
    return m


# ------------------------------------------------------------------ escena
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def bisel(obj, ancho, seg=3):
    md = obj.modifiers.new('bisel', 'BEVEL'); md.width = ancho; md.segments = seg
    md.limit_method = 'ANGLE'


def receta_logo():
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object; t.data.body = A.texto
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    t.data.extrude = 0.06; t.data.bevel_depth = 0.012; t.data.bevel_resolution = 3
    t.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.convert(target='MESH')
    t = bpy.context.object; t.name = 'logo'
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object, 'shade_smooth_by_angle') else None
    t.data.materials.append(mat_acabado(A.acabado))
    ancho = t.dimensions.x
    t.location.z += -min((t.matrix_world @ Vector(c)).z for c in t.bound_box) + 0.12
    # placa pintada detrás
    bpy.ops.mesh.primitive_cube_add(size=1)
    p = bpy.context.object; p.name = 'placa'
    alto_t = t.dimensions.z
    p.scale = (ancho * 1.18, 0.05, alto_t * 1.9)
    p.location = (0, t.dimensions.y / 2 + 0.03, 0.12 + alto_t / 2)
    bpy.ops.object.transform_apply(scale=True); bisel(p, 0.02, 4)
    p.data.materials.append(mat_acabado('pintura_brillante', COLOR))
    return [t, p]


def receta_raqueta():
    """Raqueta con medidas reales: hoja 157x150 mm, madera 5,8 mm, gomas 2,1 mm, mango FL."""
    objs = []
    def hoja(nombre, grosor, y, mat):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.075, depth=grosor, location=(0, y, 0.1785))
        o = bpy.context.object; o.name = nombre
        o.rotation_euler = (math.radians(90), 0, 0); o.scale = (1.0, 157 / 150, 1.0)
        bpy.ops.object.transform_apply(rotation=True, scale=True)
        bisel(o, grosor * 0.35, 3); o.data.materials.append(mat); objs.append(o); return o
    hoja('madera', 0.0058, 0, mat_madera('madera hoja'))
    hoja('goma roja', 0.0021, -0.0058 / 2 - 0.00105, mat_goma((0.62, 0.02, 0.02)))
    hoja('goma negra', 0.0021, 0.0058 / 2 + 0.00105, mat_goma((0.015, 0.015, 0.016)))
    # mango FL (cóncavo, más ancho abajo)
    bpy.ops.mesh.primitive_cube_add(size=1)
    h = bpy.context.object; h.name = 'mango'
    h.scale = (0.025, 0.0225, 0.1); h.location = (0, 0, 0.05)
    bpy.ops.object.transform_apply(scale=True)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.05], cuts=8)
    for v in bm.verts:   # flare: ancho 34 mm abajo, 25 mm al centro
        z = v.co.z / 0.1 + 0.5
        k = 1.0 + 0.35 * max(0.0, 0.35 - z) / 0.35
        v.co.x *= k
    bm.to_mesh(h.data); bm.free()
    bisel(h, 0.004, 4); h.data.materials.append(mat_madera('madera mango', clara=False)); objs.append(h)
    sub = h.modifiers.new('suave', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    for o in objs:   # de pie, un poco girada para que se vean las dos caras
        o.rotation_euler.z += math.radians(55)
    return objs


def receta_glb():
    ext = os.path.splitext(A.modelo)[1].lower()
    if ext in ('.glb', '.gltf'): bpy.ops.import_scene.gltf(filepath=A.modelo)
    elif ext == '.obj': bpy.ops.wm.obj_import(filepath=A.modelo)
    elif ext == '.stl': bpy.ops.wm.stl_import(filepath=A.modelo)
    else: raise SystemExit('formato no soportado: ' + ext)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in objs:
        for s in o.material_slots:
            if s.material and s.material.use_nodes:
                b = next((n for n in s.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if b: imperfecciones(s.material, b)
        if not o.material_slots:
            o.data.materials.append(mat_acabado(A.acabado, COLOR))
    return objs


def caja(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def ambiente(scene, objs, ojo):
    lo, hi = caja(objs)
    tam = max((hi - lo).length, 0.05)
    # piso: un ciclorama simple (piso que se curva hacia una pared) para que no haya horizonte
    import bmesh
    me = bpy.data.meshes.new('ciclorama'); bm = bmesh.new()
    centro = (lo + hi) / 2; piso = lo.z
    perfil = [(-tam * 8, 0.0)] + [(tam * 1.5 + tam * math.cos(math.radians(-90 + 90 * i / 16)), tam + tam * math.sin(math.radians(-90 + 90 * i / 16))) for i in range(17)] + [(tam * 2.5, tam * 6)]
    filas = []
    for s in (-1, 1):
        filas.append([bm.verts.new((centro.x + s * tam * 10, centro.y + u, piso + v)) for (u, v) in perfil])
    for i in range(len(perfil) - 1):
        f = bm.faces.new((filas[0][i], filas[0][i + 1], filas[1][i + 1], filas[1][i])); f.smooth = True
    bm.to_mesh(me); bm.free()
    fondo = bpy.data.objects.new('ciclorama', me); scene.collection.objects.link(fondo)
    fm, fb = nuevo_mat('fondo')
    tonos = {'estudio': (0.30, 0.30, 0.31), 'taller': (0.20, 0.19, 0.18), 'noche': (0.03, 0.035, 0.045)}
    inp(fb, 'Base Color').default_value = (*tonos[A.ambiente], 1); inp(fb, 'Roughness').default_value = 0.55
    if A.ambiente == 'taller':   # concreto: manchas grandes de humedad y poros
        imperfecciones(fm, fb, 0.5, 0.85, huellas=False, relieve=0.05)
    fondo.data.materials.append(fm)

    # tres luces: principal (grande, suave), relleno (débil) y contraluz (dibuja el borde)
    def luz(nombre, pos, potencia, tam_l, color=(1, 1, 1)):
        d = bpy.data.lights.new(nombre, 'AREA'); d.energy = potencia; d.size = tam_l; d.color = color
        o = bpy.data.objects.new(nombre, d); scene.collection.objects.link(o)
        o.location = centro + Vector(pos) * tam
        o.rotation_euler = (centro - o.location).to_track_quat('-Z', 'Y').to_euler()
    k = tam * tam * 0.12
    calido = (1.0, 0.93, 0.85) if A.ambiente != 'noche' else (0.75, 0.85, 1.0)
    luz('principal', (-1.6, -1.8, 1.6), 900 * k, tam * 1.6, calido)
    luz('relleno', (1.9, -1.2, 0.6), 220 * k, tam * 2.2, (0.9, 0.95, 1.0))
    luz('contraluz', (0.6, 2.0, 1.4), 700 * k, tam * 0.8)
    luz('franja', (0.0, -0.4, 2.6), 300 * k, tam * 2.5)   # se refleja larga en los metales
    w = bpy.data.worlds.new('mundo'); scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg: bg.inputs['Strength'].default_value = 0.08 if A.ambiente != 'noche' else 0.02


def camara(scene, objs):
    lo, hi = caja(objs); centro = (lo + hi) / 2; tam = (hi - lo).length
    d = bpy.data.cameras.new('cam'); d.lens = 85
    c = bpy.data.objects.new('cam', d); scene.collection.objects.link(c); scene.camera = c
    ancho, alto = (int(x) for x in A.tam.lower().split('x'))
    dist = tam * 3.1 * max(1.0, alto / ancho) / A.acercar
    c.location = centro + Vector((0.35, -1.0, 0.28)).normalized() * dist
    c.rotation_euler = (centro - c.location).to_track_quat('-Z', 'Y').to_euler()
    d.dof.use_dof = True; d.dof.focus_distance = (centro - c.location).length; d.dof.aperture_fstop = 4.0
    return c


def motor(scene):
    ancho, alto = (int(x) for x in A.tam.lower().split('x'))
    scene.render.resolution_x, scene.render.resolution_y = ancho, alto
    if A.motor == 'CYCLES':
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = A.muestras; scene.cycles.use_denoising = True
        scene.cycles.device = 'CPU'
    else:
        for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try: scene.render.engine = e; break
            except TypeError: pass
    for vt in ('Khronos PBR Neutral', 'AgX', 'Filmic'):
        try: scene.view_settings.view_transform = vt; break
        except TypeError: pass
    scene.render.image_settings.file_format = 'PNG'


def render(scene, nombre):
    ruta = os.path.join(A.salida, nombre + '.png')
    scene.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    say('guardado', ruta)
    return ruta


limpiar()
scene = bpy.context.scene
objs = {'logo': receta_logo, 'raqueta': receta_raqueta, 'glb': receta_glb}[A.receta]()
cam = camara(scene, objs)
ambiente(scene, objs, cam.location)
motor(scene)
hechos = []
if A.modo in ('maqueta', 'ambos'):
    scene.view_layers[0].material_override = mat_arcilla()
    hechos.append(render(scene, (A.nombre or A.receta) + '-maqueta'))
    scene.view_layers[0].material_override = None
if A.modo in ('final', 'ambos'):
    hechos.append(render(scene, (A.nombre or A.receta) + '-final'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(A.salida, (A.nombre or A.receta) + '.blend'))
say('LISTO', ' | '.join(hechos))

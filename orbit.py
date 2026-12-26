"""mouse-orbit: renders a turntable that looks like a person dragging the view with a mouse.
Uneven pulls, quick start, soft stop, short pauses, one small slip back. The model stays still, the camera moves.

  blender -b -P orbit.py -- --model thing.glb --out frames                 .blend .glb .gltf .fbx .obj .stl
  blender -b -P orbit.py -- --model thing.glb --out test --still 0,25,60   a few test frames first
Without --model it uses Blender's monkey. Same frame number, same picture.
"""
import bpy, sys, os, math, argparse
from mathutils import Vector
ap = argparse.ArgumentParser()
ap.add_argument('--model', default=''); ap.add_argument('--out', required=True); ap.add_argument('--frames', type=int, default=110)
ap.add_argument('--still', default=''); ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=0); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--width', type=int, default=806); ap.add_argument('--height', type=int, default=956); ap.add_argument('--samples', type=int, default=24)
ap.add_argument('--moves', default='3,24,80,3;28,46,90,8;49,55,-6,0;59,82,108,-12;86,108,88,1', help='pulls as start,end,degrees,tilt for a 110 frame turn')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); A.model = os.path.abspath(A.model) if A.model else ''; A.out = os.path.abspath(A.out)
MOVES = [tuple(float(v) for v in m.split(',')) for m in A.moves.split(';')]
R = math.radians

def drag(f, moves):                                # view turned by hand: quick start, soft stop, pauses, slips, small tremor
    az = p = 0
    for a, b, da, dp in moves:
        u = min(max((f - a) / (b - a), 0), 1); s = min(u / .18, 1); e = (1 - (1 - u) ** 2.1) * (s * s * (3 - 2 * s)) ** .8; az += da * e; p += dp * (1 - (1 - u) ** 1.6) * (s * s * (3 - 2 * s))
        if 0 < u < 1: g = math.sin(math.pi * u); az += g * (.8 * math.sin(f * .9 + a) + .5 * math.sin(f * 1.7 + b)); p += g * (.45 * math.sin(f * 1.1 + b) + .25 * math.sin(f * 2.1))
    return az, p

ext = os.path.splitext(A.model)[1].lower()
if ext == '.blend': bpy.ops.wm.open_mainfile(filepath=A.model)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not A.model: bpy.ops.mesh.primitive_monkey_add(size=2); o = bpy.context.object; o.modifiers.new('s', 'SUBSURF').render_levels = 2; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    elif ext in ('.glb', '.gltf'): bpy.ops.import_scene.gltf(filepath=A.model)
    elif ext == '.fbx': bpy.ops.import_scene.fbx(filepath=A.model)
    elif ext == '.obj': bpy.ops.wm.obj_import(filepath=A.model)
    elif ext == '.stl': bpy.ops.wm.stl_import(filepath=A.model)
    else: sys.exit('Unknown model type ' + ext)
sc = bpy.context.scene; bpy.context.view_layer.update()
P = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
if not P: sys.exit('No visible mesh in the model')
lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); mid = (lo + hi) / 2; rad = (hi - lo).length / 2; s = rad / 1.1

def studio():                                      # dark round room, warm key against cold rim; sizes follow the model
    prof = [(.001, 0), (6, 0), (11, 0)] + [(11 + 5 * math.sin(k * math.pi / 24), 5 - 5 * math.cos(k * math.pi / 24)) for k in range(1, 13)] + [(16, 18)]; n = 96
    V = [(mid.x + r * s * math.cos(2 * math.pi * i / n), mid.y + r * s * math.sin(2 * math.pi * i / n), lo.z + z * s) for r, z in prof for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new('Floor'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); m = bpy.data.materials.new('Floor'); m.use_nodes = True
    q = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED').inputs; q['Base Color'].default_value = (.045, .052, .068, 1); q['Roughness'].default_value = .7; q['Emission Color'].default_value = (.009, .014, .026, 1); q['Emission Strength'].default_value = 1
    me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('Floor', me))
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; next(k for k in w.node_tree.nodes if k.type == 'BACKGROUND').inputs[0].default_value = (.012, .017, .029, 1)
    rig = bpy.data.objects.new('Rig', None); sc.collection.objects.link(rig); rig.location = mid
    for name, loc, e, size, col in (('Key', (3.4, -4.6, 3.4), 860, 1.6, (1, .80, .60)), ('Rim', (-3.0, 3.2, 2.4), 1000, 1.6, (.45, .68, 1)), ('Fill', (-3.8, -5.0, 1.0), 190, 4, (.60, .75, 1)), ('Back', (2.8, 3.0, 3.2), 620, 2.2, (.60, .78, 1))):
        d = bpy.data.lights.new(name, 'AREA'); d.energy = e * s * s; d.size = size * s; d.color = col; o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = rig; o.location = Vector(loc) * s; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('Cam'); c.lens = 70; c.clip_end = 100 * s; o = bpy.data.objects.new('Cam', c); sc.collection.objects.link(o); sc.camera = o; return rig, o
rig, cam = studio()
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = A.width, A.height, 100; sc.render.image_settings.file_format = 'PNG'
half = math.atan(18 / 70 * min(A.width, A.height) / max(A.width, A.height)); DIST = rad * 1.05 / math.sin(half)
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.eevee.taa_render_samples = A.samples
for attr, v in (('view_transform', 'AgX'), ('look', 'AgX - Punchy')):
    try: setattr(sc.view_settings, attr, v)
    except TypeError: pass

def shoot(f, path):
    az, tilt = drag(f * 110 / A.frames, MOVES); a, e = R(az - 90), R(8 + tilt); v = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * DIST
    cam.location = mid + v; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); rig.rotation_euler[2] = R(az); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
os.makedirs(A.out, exist_ok=True)
for f in ([int(x) for x in A.still.split(',')] if A.still else range(A.start, A.end or A.frames, A.step)):
    p = os.path.join(A.out, f'{f:04d}.png')
    if A.still or not os.path.exists(p): shoot(f, p)      # finished frames are kept, so a stopped render can go on
print('DONE', A.out)
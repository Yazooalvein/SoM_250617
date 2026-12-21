# Rend 4 vues (face, profil, dos, 3/4) de SM_<Nom> dans un .blend ; Usage : run_in_blender.py --blend X.blend prop_preview.py -- <dossier>
import bpy, math, os, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
ob = next(o for o in bpy.data.objects if o.name.startswith("SM_") or o.name.startswith("SK_") and not o.name.endswith("_high"))
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not ob: o.hide_render = True
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
mn = Vector([min(c[i] for c in bb) for i in range(3)]); mx = Vector([max(c[i] for c in bb) for i in range(3)])
ctr = (mn + mx) / 2; size = max(mx - mn)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = int(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 512
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.77, 1)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.1
sc.collection.objects.link(cam); sc.camera = cam
for name, d in {"1face": (0, -1, 0), "2profil": (1, 0, 0), "3dos": (0, 1, 0), "4tq": (0.7, -0.7, 0.3)}.items():
    d = Vector(d).normalized(); cam.location = ctr + d * size * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, name + ".png"); bpy.ops.render.render(write_still=True)
print("@@JSON@@" + "{\"ok\": true}")

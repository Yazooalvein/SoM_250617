# Rendus de controle d'un objet (face, 3/4, dos, buste face, buste 3/4) -- utilitaire Hero T07
# Usage : run_in_blender.py --blend X.blend t07_00_rendus.py -- <objet> <dossier_rendus> <prefixe>
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector

nom, rdir, pre = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(rdir, exist_ok=True)
ob = bpy.data.objects[nom]
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = o is not ob
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 1024
sc.view_settings.view_transform = 'Standard'
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.77, 1)
sun = bpy.data.objects.new("SunR", bpy.data.lights.new("SunR", 'SUN'))
sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("CamR", bpy.data.cameras.new("CamR")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
c = np.array([ev.matrix_world @ v.co for v in me.vertices]); ev.to_mesh_clear()
mn, mx = c.min(0), c.max(0); ctr = Vector((mn + mx) / 2); size = float((mx - mn).max()); zt = float(mx[2])
rendus = []
for name, dv, s_, zc in (("face", (0, -1, 0), 1.1, None), ("trois_quarts", (0.7, -0.7, 0.15), 1.1, None),
                         ("dos", (0, 1, 0), 1.1, None), ("buste_face", (0, -1, 0), 0.32, zt - 0.12 * size),
                         ("buste_34", (0.7, -0.7, 0.1), 0.32, zt - 0.12 * size), ("buste_profil", (1, 0, 0), 0.32, zt - 0.12 * size)):
    dv = Vector(dv).normalized()
    p = Vector((ctr.x, ctr.y, zc if zc is not None else ctr.z))
    cam.data.ortho_scale = size * s_; cam.location = p + dv * size * 3
    cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"{pre}_{name}.png")
    bpy.ops.render.render(write_still=True); rendus.append(sc.render.filepath)
print("@@JSON@@" + json.dumps({"ok": True, "rendus": rendus}))

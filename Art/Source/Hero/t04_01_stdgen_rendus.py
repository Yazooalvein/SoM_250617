# t04_01 : import des pieces StdGEN (out_0/1/2.glb) + rendus de controle
# usage : run_in_blender.py --empty t04_01_stdgen_rendus.py -- <dossier_refined> <out.blend> <dossier_rendus>
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector

src, out, rdir = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(rdir, exist_ok=True)

pieces = []
for i in range(3):
    p = os.path.join(src, f"out_{i}.glb")
    if not os.path.exists(p):
        continue
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        o.name = f"StdGEN_{i}"
        me = o.data
        info = {"piece": i, "obj": o.name, "verts": len(me.vertices), "tris": sum(len(pl.vertices) - 2 for pl in me.polygons),
                "attrs": [a.name for a in me.color_attributes], "mats": [m.name for m in me.materials if m]}
        # couleur par sommet -> materiau si pas de texture image
        has_img = any(n.type == 'TEX_IMAGE' for m in me.materials if m and m.use_nodes for n in m.node_tree.nodes)
        if me.color_attributes and not has_img:
            m = bpy.data.materials.new(f"M_vcol_{i}"); m.use_nodes = True
            nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
            ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = me.color_attributes[0].name
            nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.8
            me.materials.clear(); me.materials.append(m)
        info["texture"] = has_img
        pieces.append((o, info))

bpy.ops.wm.save_as_mainfile(filepath=out)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 1024
sc.view_settings.view_transform = 'Standard'
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.77, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.2
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 2.0; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'

def bounds(objs):
    c = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in objs])
    return c.min(0), c.max(0)

def shoot(name, objs, dv, zoom=1.1, zc=None, frac=None):
    for o, _ in pieces:
        o.hide_render = o not in objs
    mn, mx = bounds(objs); size = float((mx - mn).max())
    ctr = Vector((mn + mx) / 2)
    if frac:  # gros plan sur le haut (tete)
        ctr.z = float(mx[2]) - frac * size
    dv = Vector(dv).normalized()
    cam.location = ctr - dv * size * 3
    cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler() if False else dv.to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = size * zoom
    cam.data.clip_end = size * 10
    sc.render.filepath = os.path.join(rdir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath

allo = [o for o, _ in pieces]
rendus = []
for nm, dv in (("face", (0, 1, 0)), ("trois_quarts", (-0.7, 0.7, -0.15)), ("profil", (-1, 0, 0)), ("dos", (0, -1, 0))):
    rendus.append(shoot(f"tout_{nm}", allo, dv))
for nm, dv in (("face", (0, 1, 0)), ("trois_quarts", (-0.7, 0.7, -0.1)), ("profil", (-1, 0, 0))):
    rendus.append(shoot(f"tete_{nm}", allo, dv, zoom=0.22, frac=0.1))
for o, info in pieces:
    rendus.append(shoot(f"piece{info['piece']}_face", [o], (0, 1, 0)))

print(json.dumps({"ok": True, "pieces": [i for _, i in pieces], "dims": [round(float(x), 3) for x in (bounds(allo)[1] - bounds(allo)[0])], "rendus": len(rendus)}))

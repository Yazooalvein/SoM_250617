# Met la V2 a l'echelle / dans l'axe de la V1, re-exporte le FBX et rend une planche V1 (gauche) / V2 (droite).
# Usage : run_in_blender.py --blend SK_<N>_T12_export.blend ajuste.py -- <N> <V1> <target json> <planche.png>
import bpy, json, math, os, sys
from mathutils import Matrix, Vector

n, v1, target, planche = sys.argv[sys.argv.index("--") + 1:][:4]
target = json.loads(target)
ob = bpy.data.objects["SM_" + n]


def bbox(o):
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector([min(p[i] for p in P) for i in range(3)]); mx = Vector([max(p[i] for p in P) for i in range(3)])
    return mn, mx


before = set(bpy.data.objects)
fbx = f"C:/AI/Blender/{v1}/export/SM_{v1}.fbx"
ref = None
if os.path.exists(fbx):
    bpy.ops.import_scene.fbx(filepath=fbx)
    ref = next(o for o in set(bpy.data.objects) - before if o.type == 'MESH')
mn, mx = bbox(ob); d = mx - mn
rot = 0
if ref:
    r0, r1 = bbox(ref); rd = r1 - r0
    # grand axe horizontal de la V1 respecte
    if (rd.x - rd.y) * (d.x - d.y) < 0 and max(rd.x, rd.y) > 1.3 * min(rd.x, rd.y):
        ob.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z')); ob.data.update(); rot = 90
        mn, mx = bbox(ob); d = mx - mn
k = 1.0
if "z" in target: k = target["z"] / d.z
elif "xy" in target: k = target["xy"] / max(d.x, d.y)
elif ref: k = max(rd) / max(d)
ob.data.transform(Matrix.Scale(k, 4)); ob.data.update()
mn, mx = bbox(ob)
bpy.ops.wm.save_mainfile()

# planche V1 / V2
objs = [ob]
if ref:
    tex = f"C:/AI/Blender/{v1}/export/T_{v1}_BC.png"
    if os.path.exists(tex):
        m = bpy.data.materials.new("V1"); m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex)
        m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        ref.data.materials.clear(); ref.data.materials.append(m)
    r0, r1 = bbox(ref)
    ref.location.x += -(r1.x - r0.x) / 2 - max(r1 - r0) * 0.05 - (r0.x + r1.x) / 2
    ob.location.x += (mx.x - mn.x) / 2 + max(mx - mn) * 0.05
    objs = [ref, ob]
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in objs: o.hide_render = True
bpy.context.view_layer.update()
pts = [p for o in objs for p in bbox(o)]
a = Vector([min(p[i] for p in pts) for i in range(3)]); b = Vector([max(p[i] for p in pts) for i in range(3)])
ctr = (a + b) / 2; size = max((b - a).x, (b - a).z * 1.62, (b - a).y)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1100; sc.render.resolution_y = 700
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.55, 0.55, 0.58, 1)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 2.5
sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.12
sc.collection.objects.link(cam); sc.camera = cam
v = Vector((0.25, -1, 0.3)).normalized(); cam.location = ctr + v * size * 4
cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = planche; bpy.ops.render.render(write_still=True)
print("@@JSON@@" + json.dumps({"dims": [round(x, 3) for x in mx - mn], "tris": len(ob.data.polygons), "rot": rot}))

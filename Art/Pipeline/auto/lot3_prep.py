# Lot 3 : glb TRELLIS -> maillage allege qui garde les UV et la texture d'origine (pas de bake : les taches
# venaient de la projection sur les surfaces fines : feuilles contre jambes, tablier contre pantalon).
# Usage : run_in_blender.py --empty lot3_prep.py -- <N> <glb> <hauteur_m> <tris>
import bpy, bmesh, json, os, sys
import numpy as np
from mathutils import Matrix, Vector

N, src, H, cible = sys.argv[sys.argv.index("--") + 1:][:4]
H, cible = float(H), int(cible)
B = "C:/AI/Blender/%s/" % N
os.makedirs(B + "textures", exist_ok=True); os.makedirs(B + "export", exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in ms:
    o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1:
    bpy.ops.object.join()
o = bpy.context.view_layer.objects.active
o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
for x in [x for x in bpy.data.objects if x != o]:
    bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in o.data.vertices])
lo, hi = co.min(0), co.max(0)
k = H / (hi[2] - lo[2])
o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
o.name = o.data.name = "SK_" + N

# souder les doublons de position (les UV restent par coin de face)
bm = bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=H * 2e-5)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(o.data); bm.free()
avant = len(o.data.polygons)
if avant > cible:
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / avant; m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="d")
bpy.ops.object.shade_smooth()

# textures d'origine
mat = o.data.materials[0]
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")


def image_de(entree):
    vus, pile = set(), [l.from_node for l in bsdf.inputs[entree].links]
    while pile:
        n = pile.pop()
        if n in vus:
            continue
        vus.add(n)
        if n.type == "TEX_IMAGE" and n.image:
            return n.image
        pile += [l.from_node for i in n.inputs for l in i.links]
    return None


def pixels(im):
    w, h = im.size
    return np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)


def sauver(nom, data, srgb):
    h, w = data.shape[:2]
    im = bpy.data.images.new(nom, w, h, alpha=False)
    if not srgb:
        im.colorspace_settings.name = "Non-Color"
    im.pixels = data.astype(np.float32).ravel()
    im.filepath_raw = B + "textures/%s.png" % nom; im.file_format = "PNG"; im.save()
    return im


bc = pixels(image_de("Base Color")); bc[..., 3] = 1
T_bc = sauver("T_%s_BC" % N, bc, True)
mr = image_de("Roughness") or image_de("Metallic")
orm = np.ones_like(bc)
if mr:
    p = pixels(mr); orm = np.ones_like(p); orm[..., 1] = p[..., 1]; orm[..., 2] = p[..., 2]
else:
    orm[..., 1] = .75; orm[..., 2] = 0
T_orm = sauver("T_%s_ORM" % N, orm, False)
nm = image_de("Normal")
plat = np.ones((64, 64, 4)); plat[..., 0] = .5; plat[..., 1] = .5
T_n = sauver("T_%s_N" % N, pixels(nm) if nm else plat, False)

neuf = bpy.data.materials.new("M_" + N); neuf.use_nodes = True
nt = neuf.node_tree; b = nt.nodes["Principled BSDF"]
t = nt.nodes.new("ShaderNodeTexImage"); t.image = T_bc
nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = T_orm
sep = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(t2.outputs["Color"], sep.inputs["Color"])
nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
o.data.materials.clear(); o.data.materials.append(neuf)
bpy.ops.wm.save_as_mainfile(filepath=B + "SK_%s_T05_final.blend" % N)
for n in ("BC", "N", "ORM"):
    import shutil
    shutil.copy(B + "textures/T_%s_%s.png" % (N, n), B + "export/")
print("@@JSON@@" + json.dumps({"tris_avant": avant, "tris": len(o.data.polygons), "bc": list(T_bc.size), "normal": bool(nm), "orm": bool(mr)}))

# Hero T07 etape 1 -- nettoyage + low poly + cuisson de la couleur
#   high : corps + tete assembles (T06), coutures soudees, miettes retirees, echelle HAUTEUR, origine au sol au centre
#   low  : copie decimee a TRIS triangles, UV redeplies, texture T_Hero_BC cuite depuis le high (Cycles, selected to active)
# Usage : run_in_blender.py --blend SK_Hero_T06_assemblage.blend t07_01_nettoyage.py -- <blend_sortie> <dossier_textures> [hauteur_m] [tris] [taille_tex]
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out, tex = args[0], args[1]
HAUTEUR = float(args[2]) if len(args) > 2 else 1.78     # proche du Mannequin UE (retarget plus simple)
TRIS = int(args[3]) if len(args) > 3 else 30000
TS = int(args[4]) if len(args) > 4 else 2048
os.makedirs(tex, exist_ok=True)
rep = {}

for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]:
    bpy.data.objects.remove(o, do_unlink=True)
corps = bpy.data.objects["SK_Hero_Corps"]; tete = bpy.data.objects["SK_Hero_Tete"]

def nettoie(ob, min_verts=12):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.verts.ensure_lookup_table()
    seen, small = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, c = [v], []; seen.add(v.index)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        if len(c) < min_verts: small += c
    bmesh.ops.delete(bm, geom=small, context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return n0 - len(ob.data.vertices)
rep["retires"] = {"corps": nettoie(corps), "tete": nettoie(tete)}

# transforms appliques, jointure en un seul high
for o in bpy.context.view_layer.objects: o.select_set(False)
for o in (corps, tete):
    o.select_set(True)
bpy.context.view_layer.objects.active = corps
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join()
hi = bpy.context.view_layer.objects.active; hi.name = "SK_Hero_high"

# echelle + origine au sol au centre
co = [v.co for v in hi.data.vertices]
zmin = min(c.z for c in co); zmax = max(c.z for c in co)
cx = (min(c.x for c in co) + max(c.x for c in co)) / 2; cy = (min(c.y for c in co) + max(c.y for c in co)) / 2
k = HAUTEUR / (zmax - zmin)
hi.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-cx, -cy, -zmin)))
hi.data.update(); hi.location = (0, 0, 0)
rep["echelle"] = round(k, 4)

# low : copie decimee
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = "SK_Hero"
bpy.context.scene.collection.objects.link(lo)
tris = sum(len(p.vertices) - 2 for p in lo.data.polygons)
dec = lo.modifiers.new("Dec", 'DECIMATE'); dec.ratio = TRIS / tris; dec.use_collapse_triangulate = True
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
bpy.ops.object.modifier_apply(modifier=dec.name)
rep["tris_high"] = tris; rep["tris_low"] = sum(len(p.vertices) - 2 for p in lo.data.polygons)

# UV neufs
while lo.data.uv_layers:
    lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')

# materiau du low avec l'image de cuisson
img = bpy.data.images.new("T_Hero_BC", TS, TS, alpha=False)
mat = bpy.data.materials.new("M_Hero"); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.8
lo.data.materials.clear(); lo.data.materials.append(mat)
nt.nodes.active = tn

# cuisson couleur high -> low
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for dvc in prefs.devices: dvc.use = True
    sc.cycles.device = 'GPU'
except Exception:
    pass
sc.cycles.samples = 1
bk = sc.render.bake
bk.use_selected_to_active = True; bk.cage_extrusion = 0.01 * HAUTEUR; bk.max_ray_distance = 0.03 * HAUTEUR
bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bk.margin = 8
for o in bpy.context.view_layer.objects: o.select_set(False)
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
bpy.ops.object.bake(type='DIFFUSE')
img.filepath_raw = os.path.join(tex, "T_Hero_BC.png"); img.file_format = 'PNG'; img.save()
hi.hide_render = True; hi.hide_set(True)

bpy.ops.wm.save_as_mainfile(filepath=out)
d = [round(max(v.co[i] for v in lo.data.vertices) - min(v.co[i] for v in lo.data.vertices), 3) for i in range(3)]
rep.update({"ok": True, "dimensions_m": d, "texture": img.filepath_raw})
print("@@JSON@@" + json.dumps(rep))

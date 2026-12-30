# Recuit relief (normales) + ombrage (AO) depuis les hauts de fiche_greffe sur le low rigge (memes UV), et fabrique BC / N / ORM.
# blender -b -P fiche_matiere.py -- corps.glb tete.glb sortie_dir greffe.json low.blend couleur.png
import sys, os, bpy
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
low_f, bc_f = argv[4], argv[5]; sys.argv = sys.argv[:sys.argv.index('--') + 1] + argv[:4]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fiche_greffe.py'), encoding='utf-8').read()
exec(src.split('def alleger(o, cible):')[0])          # hauts : corps et tete places, etêtes, coupes
with bpy.data.libraries.load(low_f) as (a_, b_): b_.objects = ['SK_Hero']
low = b_.objects[0]; sc.collection.objects.link(low)
for o in (corps, tete): bpy.data.objects.remove(o)
zmin = lambda o: min(v.co.z for v in o.data.vertices)
dz = zmin(low) - zmin(hauts['corps'])
for o in hauts.values():
    for v in o.data.vertices: v.co.z += dz
    for p in o.data.polygons: p.use_smooth = True
print('CALAGE dz', round(dz, 4))
for p in low.data.polygons: p.use_smooth = True
mat = bpy.data.materials.new('cuisson'); mat.use_nodes = True
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); mat.node_tree.nodes.active = tex
low.data.materials.clear(); low.data.materials.append(mat)
for p in low.data.polygons: p.material_index = 0
for k in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow'): setattr(low, 'visible_' + k, False)
sc.render.engine = 'CYCLES'
w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 0.12
bpy.ops.object.select_all(action='DESELECT')
for o in hauts.values(): o.select_set(True)
low.select_set(True); bpy.context.view_layer.objects.active = low
def cuire(type_, samples):
    im = bpy.data.images.new(type_, 2048, 2048); im.colorspace_settings.name = 'Non-Color'
    if type_ == 'NORMAL': im.generated_color = (0.5, 0.5, 1, 1)
    else: im.generated_color = (1, 1, 1, 1)
    tex.image = im; sc.cycles.samples = samples
    bpy.ops.object.bake(type=type_, use_selected_to_active=True, cage_extrusion=0.012, max_ray_distance=0.03, margin=8, use_clear=False)
    px = np.empty(2048 * 2048 * 4, dtype=np.float32); im.pixels.foreach_get(px)
    print('CUIT', type_); return px.reshape(2048, 2048, 4)
def ecrire(nom, rgb):
    im = bpy.data.images.new(nom, 2048, 2048); im.colorspace_settings.name = 'Non-Color'
    p = np.ones((2048, 2048, 4), dtype=np.float32); p[..., :3] = np.clip(rgb, 0, 1)
    im.pixels.foreach_set(p.ravel()); im.filepath_raw = out + '/' + nom + '.png'; im.file_format = 'PNG'; im.save()
nrm = cuire('NORMAL', 4); ao = cuire('AO', 48)[..., 0]
# couleur : valeurs sRVB du fichier, sans conversion
im = bpy.data.images.load(bc_f); im.colorspace_settings.name = 'Non-Color'
px = np.empty(2048 * 2048 * 4, dtype=np.float32); im.pixels.foreach_get(px); c = px.reshape(2048, 2048, 4)[..., :3]
r, g_, b = c[..., 0], c[..., 1], c[..., 2]
v = c.max(-1); sat = (v - c.min(-1)) / np.maximum(v, 1e-5)
# rugosite par famille de couleur : tout mat, le cuir brun un peu moins
rug = np.full(v.shape, 0.86, dtype=np.float32)                      # tissu (noir, rouge)
rug[(sat < 0.2) & (v > 0.5)] = 0.78                                   # blancs
rug[(r > g_) & (g_ >= b) & (sat > 0.25) & (v < 0.5)] = 0.66          # cuir, cheveux
rug[(r > g_) & (g_ > b) & (sat > 0.3) & (v >= 0.5) & (g_ > 0.5 * r)] = 0.72   # peau
ecrire('T_Hero_Fiche_ORM', np.stack([0.3 + 0.7 * ao, rug, np.zeros_like(ao)], -1))
ecrire('T_Hero_Fiche_N', nrm[..., :3])
ecrire('T_Hero_Fiche_BC', c * (0.68 + 0.32 * ao)[..., None])          # creux assombris dans la couleur
print('MATIERE OK, AO moyen', round(float(ao.mean()), 2))

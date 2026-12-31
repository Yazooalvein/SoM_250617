# blender -b -P cuire.py -- dossier nom hauteur [tris]
# corps.glb (face vers -Y) -> final.blend + T_<nom>_{BC,N,ORM}.png. Si visage_hd.png + visage.json : retouche du visage seul.
import bpy, bmesh, sys, math, json, os
import numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]
W, nom, H = a[0], a[1], float(a[2]); TRIS = int(a[3]) if len(a) > 3 else 60000
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=W + '/corps.glb')
ms = [o for o in sc.objects if o.type == 'MESH']
for o in ms:
    m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
hi = bpy.context.active_object; hi.name = 'haut'
for o in list(sc.objects):
    if o != hi: bpy.data.objects.remove(o)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = hi.data
co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
lo, up = co.min(0), co.max(0); s = H / (up[2] - lo[2])
me.transform(Matrix.Scale(s, 4) @ Matrix.Translation((-(lo[0] + up[0]) / 2, -(lo[1] + up[1]) / 2, -lo[2])))
src = None
for n in me.materials[0].node_tree.nodes:
    if n.type == 'TEX_IMAGE' and any(l.to_socket.name in ('Base Color', 'A', 'B', 'Color1') for l in n.outputs['Color'].links):
        src = n.image
if src is None:
    b = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    x_ = b.inputs['Base Color'].links[0].from_node
    while x_.type != 'TEX_IMAGE': x_ = next(i for i in x_.inputs if i.is_linked).links[0].from_node
    src = x_.image

if os.path.exists(W + '/cape.json'):   # ecarter la cape (rouge, dans le dos) du torse, sinon elle est traversee apres allegement
    dy, rayon_y = json.load(open(W + '/cape.json'))
    w_, h_ = src.size; tex = np.empty(w_ * h_ * 4, dtype=np.float32); src.pixels.foreach_get(tex); tex = tex.reshape(h_, w_, 4)
    nl = len(me.loops); uv = np.empty(nl * 2, dtype=np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(nl, 2) % 1.0
    vi = np.empty(nl, dtype=np.int32); me.loops.foreach_get('vertex_index', vi)
    cl = tex[(uv[:, 1] * (h_ - 1)).astype(int), (uv[:, 0] * (w_ - 1)).astype(int), :3]
    col = np.zeros((len(me.vertices), 3)); nb = np.zeros(len(me.vertices)); np.add.at(col, vi, cl); np.add.at(nb, vi, 1); col /= np.maximum(nb, 1)[:, None]
    p = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)
    rouge = (col[:, 0] > 0.3) & (col[:, 1] < col[:, 0] * 0.85) & (col[:, 2] < col[:, 0] * 0.5)
    cape = rouge & (p[:, 1] > rayon_y)
    p[cape, 1] += dy
    me.vertices.foreach_set('co', p.ravel()); me.update()
    print('CAPE sommets', int(cape.sum()))
face = os.path.exists(W + '/visage_hd.png')
if face:
    bm = bmesh.new(); bm.from_mesh(me)
    ed = [e for e in bm.edges if all(v.co.z > H * 0.73 and abs(v.co.x) < 0.11 and v.co.y < 0.0 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True); bm.to_mesh(me); bm.free()
    def pixels(p, size=None):
        im = bpy.data.images.load(p)
        if size: im.scale(size, size)
        w, h = im.size; x = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(x); return x.reshape(h, w, 4)[::-1, :, :3].copy()
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.array([v.normal[:] for v in me.vertices])
    hd = pixels(W + '/visage_hd.png'); m = pixels(W + '/m_front.png', 1024)[:, :, 0] > 0.5
    cols = np.where(m.sum(0) > 3)[0]; rows = np.where(m.sum(1) > 3)[0]
    x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
    rx0, ry0, rx1, ry1 = json.load(open(W + '/visage.json')); zone = json.load(open(W + '/zone.json'))   # fx0, fx1, fy0, fy1
    px = x0 + (co[:, 0] - co[:, 0].min()) / np.ptp(co[:, 0]) * (x1 - x0); py = y1 - co[:, 2] / H * (y1 - y0)
    fx = (px - rx0) / (rx1 - rx0); fy = (py - ry0) / (ry1 - ry0)
    bord = np.minimum(np.minimum(fx - zone[0], zone[1] - fx), np.minimum(fy - zone[2], zone[3] - fy))
    prof = co[:, 1] < np.percentile(co[(np.abs(co[:, 0]) < 0.05) & (co[:, 2] > H * 0.84), 1], 2) + 0.09
    w = np.clip(bord / 0.04, 0, 1) * np.clip((-no[:, 1] - 0.1) / 0.3, 0, 1) * prof
    c = hd[np.clip((fy * (hd.shape[0] - 1)).astype(int), 0, hd.shape[0] - 1), np.clip((fx * (hd.shape[1] - 1)).astype(int), 0, hd.shape[1] - 1)]
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    if os.path.exists(W + '/torse.json'):   # motif de poitrine repris du dessin de face
        t0, u0, t1, u1 = json.load(open(W + '/torse.json'))
        im = pixels(W + '/v_front.png', 1024)
        b2 = np.minimum(np.minimum(px - t0, t1 - px), np.minimum(py - u0, u1 - py))
        dans = (b2 > 0) & (no[:, 1] < -0.1) & (co[:, 1] < -0.04)
        w2 = np.clip(b2 / 6.0, 0, 1) * dans
        c2 = im[np.clip(py.astype(int), 0, 1023), np.clip(px.astype(int), 0, 1023)]
        l2 = np.where(c2 <= 0.04045, c2 / 12.92, ((c2 + 0.055) / 1.055) ** 2.4)
        lin = np.where((w2 > w)[:, None], l2, lin); w = np.maximum(w, w2)
    at = me.color_attributes.new('visage', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.c_[lin, w].astype(np.float32).ravel())
    print('VISAGE sommets', int((w > 0.5).sum()))

mh = bpy.data.materials.new('h'); mh.use_nodes = True; nt = mh.node_tree; nt.nodes.clear()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = src
em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(em.outputs[0], ou.inputs[0])
if face:
    vc = nt.nodes.new('ShaderNodeAttribute'); vc.attribute_name = 'visage'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(vc.outputs['Alpha'], mx.inputs['Factor']); nt.links.new(tx.outputs['Color'], mx.inputs[6]); nt.links.new(vc.outputs['Color'], mx.inputs[7])
    nt.links.new(mx.outputs[2], em.inputs[0])
else:
    nt.links.new(tx.outputs['Color'], em.inputs[0])
me.materials.clear(); me.materials.append(mh)
for p in me.polygons: p.material_index = 0; p.use_smooth = True

lo_ = hi.copy(); lo_.data = hi.data.copy(); sc.collection.objects.link(lo_); lo_.name = nom
bpy.ops.object.select_all(action='DESELECT'); lo_.select_set(True); bpy.context.view_layer.objects.active = lo_
bm = bmesh.new(); bm.from_mesh(lo_.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bm.to_mesh(lo_.data); bm.free()
if lo_.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
md = lo_.modifiers.new('d', 'DECIMATE'); md.ratio = TRIS / sum(len(p.vertices) - 2 for p in lo_.data.polygons); md.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=md.name)
while lo_.data.uv_layers: lo_.data.uv_layers.remove(lo_.data.uv_layers[0])
while lo_.data.color_attributes: lo_.data.color_attributes.remove(lo_.data.color_attributes[0])
lo_.data.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.0015)
bpy.ops.object.mode_set(mode='OBJECT')
img = bpy.data.images.new(f'T_{nom}_BC', 2048, 2048, alpha=False)
ml = bpy.data.materials.new('M_' + nom); ml.use_nodes = True
t2 = ml.node_tree.nodes.new('ShaderNodeTexImage'); t2.image = img; ml.node_tree.nodes.active = t2
lo_.data.materials.clear(); lo_.data.materials.append(ml)
for p in lo_.data.polygons: p.material_index = 0
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for dd in pr.devices: dd.use = True
    sc.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
hi.select_set(True)
bpy.ops.object.bake(type='EMIT', use_selected_to_active=True, cage_extrusion=float(os.environ.get('CAGE', 0.004)), max_ray_distance=float(os.environ.get('RAYON', 0.015)), margin=8)
img.filepath_raw = f'{W}/T_{nom}_BC.png'; img.file_format = 'PNG'; img.save()
for suf, val in (('N', (0.5, 0.5, 1.0, 1)), ('ORM', (1.0, 0.75, 0.0, 1))):
    im = bpy.data.images.new(f'T_{nom}_{suf}', 16, 16, alpha=False); im.generated_color = val
    im.filepath_raw = f'{W}/T_{nom}_{suf}.png'; im.file_format = 'PNG'; im.save()
ml.node_tree.links.new(t2.outputs[0], ml.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
ml.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.75
bpy.data.objects.remove(hi)
bpy.ops.wm.save_as_mainfile(filepath=W + '/final.blend')
print('TRIS', len(lo_.data.polygons), 'H', H)

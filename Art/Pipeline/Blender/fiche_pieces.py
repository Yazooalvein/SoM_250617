# Essai "corps + equipement" : bottes et epaulettes decoupees dans le corps habille, pantalon tire de la surface du corps.
# blender -b rig_03b.blend -P fiche_pieces.py -- corps_habille.glb sortie_dir
import bpy, bmesh, sys, math, mathutils
import numpy as np
hab_f, out = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene; arm = bpy.data.objects['Armature']; corps = bpy.data.objects['SK_Hero']
H = 1.80
avant = set(sc.objects); bpy.ops.import_scene.gltf(filepath=hab_f)
ms = [o for o in sc.objects if o not in avant and o.type == 'MESH']
for o in ms: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
hab = bpy.context.active_object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(hab.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(hab.data); bm.free()
co = np.array([v.co[:] for v in hab.data.vertices]); lo, hi = co.min(0), co.max(0); s = H / (hi[2] - lo[2]); c = (lo + hi) / 2
zc = min(v.co.z for v in corps.data.vertices)
for v in hab.data.vertices: v.co = mathutils.Vector(((v.co.x - c[0]) * s, (v.co.y - c[1]) * s, (v.co.z - lo[2]) * s + zc))
# calage avant / arriere et lateral sur les chevilles
def milieu(o, z0, z1, signe):
    p = np.array([v.co[:] for v in o.data.vertices if z0 < v.co.z < z1 and v.co.x * signe > 0.02 and abs(v.co.x) < 0.35])
    return (p.min(0) + p.max(0)) / 2
dy = np.mean([milieu(corps, 0.25, 0.40, k)[1] - milieu(hab, 0.25, 0.40, k)[1] for k in (1, -1)])
for v in hab.data.vertices: v.co.y += dy
print('CALAGE y', round(float(dy), 3))
# couleur par face (pour isoler les plaques claires des epaules)
mat = hab.data.materials[0]
tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)).image
W, Hh = tex.size; px = np.empty(W * Hh * 4, dtype=np.float32); tex.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
uv = hab.data.uv_layers.active.data
def couleur(p):
    q = sum((uv[l].uv for l in p.loop_indices), mathutils.Vector((0, 0))) / p.loop_total
    return px[int(min(max(q.y, 0), .9999) * Hh), int(min(max(q.x, 0), .9999) * W), :3]
def extraire(nom, garder, cible):
    o = hab.copy(); o.data = hab.data.copy(); o.name = nom; sc.collection.objects.link(o)
    ok = [garder(p, p.center) for p in hab.data.polygons]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not ok[f.index]], context='FACES')
    # ne garder que les morceaux significatifs
    vus = set(); iles = []
    for f in bm.faces:
        if f in vus: continue
        pile = [f]; vus.add(f); ile = []
        while pile:
            g = pile.pop(); ile.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in vus: vus.add(h); pile.append(h)
        iles.append(ile)
    bmesh.ops.delete(bm, geom=[f for i in iles if len(i) < 150 for f in i], context='FACES')
    bm.to_mesh(o.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, cible / max(1, len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier=m.name)
    print(nom, len(o.data.polygons), 'faces'); return o
bottes = extraire('Bottes', lambda p, x: x.z < zc + 0.50 and abs(x.x) < 0.40, 8000)
def plaque(p, x):
    if not (0.12 < abs(x.x) < 0.31 and x.z > H * 0.755): return False
    r = couleur(p); v = r.max()
    return bool(v > 0.42 and (v - r.min()) / max(v, 1e-5) < 0.22)
epaules = extraire('Epaulettes', plaque, 3000)
bpy.data.objects.remove(hab)
def lier(o):
    mo = o.modifiers.new('a', 'ARMATURE'); mo.object = arm; o.parent = arm
# bottes : poids copies depuis la surface du corps
for g in corps.vertex_groups: bottes.vertex_groups.new(name=g.name)
bpy.ops.object.select_all(action='DESELECT'); bottes.select_set(True); bpy.context.view_layer.objects.active = bottes
m = bottes.modifiers.new('t', 'DATA_TRANSFER'); m.object = corps; m.use_vert_data = True; m.data_types_verts = {'VGROUP_WEIGHTS'}
m.vert_mapping = 'POLYINTERP_NEAREST'; m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.modifier_apply(modifier=m.name); lier(bottes)
# epaulettes : rigides, moitie clavicule moitie bras
for k, sfx in ((1, 'l'), (-1, 'r')):
    ids = [v.index for v in epaules.data.vertices if v.co.x * k > 0]
    for n, w in (('clavicle_' + sfx, 0.5), ('upperarm_' + sfx, 0.5)):
        (epaules.vertex_groups.get(n) or epaules.vertex_groups.new(name=n)).add(ids, w, 'REPLACE')
lier(epaules)
# pantalon : faces du corps entre le mollet et la taille, decollees le long des normales (memes poids)
pant = corps.copy(); pant.data = corps.data.copy(); pant.name = 'Pantalon'; sc.collection.objects.link(pant)
bm = bmesh.new(); bm.from_mesh(pant.data)
for z, no in ((zc + 0.36, -1), (H * 0.60, 1)):   # bords nets : coupe au plan
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, no), clear_outer=True)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) >= 0.30], context='FACES')
bm.normal_update()
for v in bm.verts: v.co += v.normal * (0.007 + 0.006 * max(0, min(1, (H * 0.5 - v.co.z) / 0.4)))
bm.to_mesh(pant.data); bm.free()
cuir = bpy.data.materials.new('pantalon'); cuir.use_nodes = True
im = bpy.data.images.new('pant', 8, 8); im.generated_color = (0.13, 0.09, 0.075, 1); im.pack()
t = cuir.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; cuir.node_tree.nodes.active = t
b = next(n for n in cuir.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); cuir.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9; cuir.roughness = 0.9
pant.data.materials.clear(); pant.data.materials.append(cuir)
for p in pant.data.polygons: p.material_index = 0
print('Pantalon', len(pant.data.polygons), 'faces')
# le bas des jambes est cache par les bottes : on le retire pour qu'il ne les traverse pas
bm = bmesh.new(); bm.from_mesh(corps.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < zc + 0.42 and abs(f.calc_center_median().x) < 0.45], context='FACES'); bm.to_mesh(corps.data); bm.free()
for m_ in bpy.data.materials: m_.roughness = 0.9
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_equipe.blend')
# controle : repos + memes poses que le test de skin
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 768
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.cameras.new('cq'); cam.type = 'ORTHO'; co_ = bpy.data.objects.new('cq', cam); sc.collection.objects.link(co_); sc.camera = co_
arm.hide_render = True
def rot(bone, axe, deg):
    pb = arm.pose.bones[bone]; m = arm.matrix_world @ pb.bone.matrix_local
    ax = (m.to_3x3().inverted() @ mathutils.Vector(axe)).normalized(); pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = mathutils.Quaternion(ax, math.radians(deg)) @ pb.rotation_quaternion
def voir(nom, az):
    a = math.radians(az); d = mathutils.Vector((math.sin(a), -math.cos(a), 0))
    cam.ortho_scale = 1.95; co_.location = mathutils.Vector((0, 0, 0.92)) + d * 6; co_.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/eq_{nom}.png'; bpy.ops.render.render(write_still=True)
def repos():
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
repos(); voir('0_face', 0); voir('1_quart', 315); voir('2_dos', 180)
# bras baisses
rot('upperarm_l', (0, 1, 0), 50); rot('upperarm_r', (0, 1, 0), -50); voir('3_bras', 0); voir('4_bras_q', 315)
repos()
# course
rot('thigh_l', (1, 0, 0), -55); rot('calf_l', (1, 0, 0), 70); rot('thigh_r', (1, 0, 0), 25); rot('calf_r', (1, 0, 0), 30)
rot('upperarm_l', (0, 1, 0), 60); rot('upperarm_r', (0, 1, 0), -60); rot('upperarm_l', (1, 0, 0), 30); rot('upperarm_r', (1, 0, 0), -35)
rot('lowerarm_l', (1, 0, 0), -60); rot('lowerarm_r', (1, 0, 0), -60)
voir('5_course', 0); voir('6_course_q', 315); voir('7_course_p', 90)

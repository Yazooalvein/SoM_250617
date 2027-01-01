# blender -b -P fiche_greffe.py -- corps.glb tete.glb sortie_dir [greffe.json] [--outil]
# --outil : prepare seulement Hero_fiche_outil.blend pour le placement a la main (Outil Greffe).
# Greffe la tete (buste) sur le corps, allege (corps 30k + tete 10k tris) et recuit la couleur dans un atlas 2048.
# Cotes en fraction de la hauteur du personnage, mesurees sur les references 1024 px (fiche).
import bpy, bmesh, sys, mathutils
import os, json, math
args = sys.argv[sys.argv.index('--') + 1:]
outil = '--outil' in args; args = [x for x in args if x != '--outil']
corps_f, tete_f, out = args[:3]; reglage_f = args[3] if len(args) > 3 else ''
H = 1.80
TETE_H = 0.178      # hauteur du buste (pointe des cheveux -> bas du socle) / H
MENTON = 0.135      # pointe des cheveux -> menton / H
COUPE_TETE = 0.156  # pointe des cheveux -> base du cou gardee sur le buste / H
COUPE_CORPS = 0.135 # pointe des cheveux -> coupe du corps / H

# autres personnages (01/01/2027) : cotes surchargees par variables d'environnement, defauts = heros
TETE_H, MENTON, COUPE_TETE, COUPE_CORPS = (float(os.environ.get(n, d)) for n, d in (('TETE_H', TETE_H), ('MENTON', MENTON), ('COUPE_TETE', COUPE_TETE), ('COUPE_CORPS', COUPE_CORPS)))
TETE_DESSUS = float(os.environ.get('TETE_DESSUS', 0))   # pointe des cheveux du buste au-dessus de celle du corps / H

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def importer(f, nom):
    avant = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    nouveaux = [o for o in sc.objects if o not in avant]
    ms = [o for o in nouveaux if o.type == 'MESH']
    for o in ms:
        m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = nom
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for x in nouveaux:
        try:
            if x.type != 'MESH': bpy.data.objects.remove(x)
        except ReferenceError: pass
    # le GLB arrive decoupe aux coutures (UV, normales) : ressouder, sinon la decimation ouvre des fissures
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    if o.data.has_custom_normals:
        bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    return o

def bornes(o):
    pts = [v.co for v in o.data.vertices]
    return (mathutils.Vector([min(p[i] for p in pts) for i in range(3)]),
            mathutils.Vector([max(p[i] for p in pts) for i in range(3)]))

def cadrer(o, hauteur, dessus):
    lo, hi = bornes(o); s = hauteur / (hi.z - lo.z)
    c = (lo + hi) / 2
    for v in o.data.vertices:
        v.co = mathutils.Vector(((v.co.x - c.x) * s, (v.co.y - c.y) * s, (v.co.z - hi.z) * s + dessus))

def centre_tranche(o, z, dz, rx):
    pts = [v.co for v in o.data.vertices if abs(v.co.z - z) < dz and abs(v.co.x) < rx]
    return mathutils.Vector((sum(p.x for p in pts) / len(pts), (min(p.y for p in pts) + max(p.y for p in pts)) / 2, z))

def couper(o, z, garder_dessus):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                           clear_inner=garder_dessus, clear_outer=not garder_dessus)
    bm.to_mesh(o.data); bm.free()

corps = importer(corps_f, 'corps'); tete = importer(tete_f, 'tete')
cadrer(corps, H, H); cadrer(tete, TETE_H * H, H * (1 + TETE_DESSUS))
# recalage horizontal sur le profil du visage (menton)
zm = H - MENTON * H
a = centre_tranche(corps, zm + 0.02, 0.01, 0.05); b = centre_tranche(tete, zm + 0.02, 0.01, 0.05)
def nez(o): return min(v.co.y for v in o.data.vertices if abs(v.co.z - (zm + 0.035)) < 0.01 and abs(v.co.x) < 0.015)
decal = mathutils.Vector((a.x - b.x, nez(corps) - nez(tete), 0))
for v in tete.data.vertices: v.co += decal
print('DECAL', [round(x, 4) for x in decal])
p0 = mathutils.Vector((a.x, a.y, zm))   # pivot de l'Outil Greffe : menton, sur l'axe du cou

def etêter_avant(o):
    z = H - COUPE_CORPS * H
    bm = bmesh.new(); bm.from_mesh(o.data)
    loin = [v for v in bm.verts if v.co.z > z + 0.04 or (v.co.z > z - 0.004 and (((v.co.x - a.x) ** 2 + (v.co.y - a.y) ** 2) < 0.065 ** 2 or (abs(v.co.x - a.x) < 0.055 and -0.14 < v.co.y - a.y < 0)))]
    if os.environ.get('FICHE_BRUT') == '1':
        loin = [v for v in bm.verts if v.co.z > z + 0.02 or (v.co.z > z - 0.004 and (v.co.x - a.x) ** 2 + (v.co.y - a.y) ** 2 < 0.13 ** 2)]
    bmesh.ops.delete(bm, geom=loin, context='VERTS'); bm.to_mesh(o.data); bm.free()

if outil:
    etêter_avant(corps); couper(tete, H - COUPE_TETE * H, True)
    for o, n in ((corps, 150000), (tete, 150000)):
        bpy.context.view_layer.objects.active = o
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier=m.name)
    corps.name = 'SK_Hero_Corps'; tete.name = 'SK_Hero_Tete'
    piv = bpy.data.objects.new('Greffe_Pivot', None); sc.collection.objects.link(piv); piv.location = p0
    piv['p0'] = list(p0); piv['cm'] = 0.01; piv.empty_display_size = 0.05
    bpy.context.view_layer.update()
    tete.parent = piv; tete.matrix_parent_inverse = piv.matrix_world.inverted()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_fiche_outil.blend')
    print('OUTIL OK'); sys.exit(0)

if reglage_f and os.path.exists(reglage_f):
    g = json.load(open(reglage_f, encoding='utf-8'))
    off = mathutils.Vector((g['lateral_cm'], -g['avance_cm'], g['hauteur_cm'])) * 0.01
    R = mathutils.Euler((math.radians(g['incl_avant_deg']), math.radians(g['incl_laterale_deg']), 0)).to_matrix()
    for v in tete.data.vertices: v.co = p0 + off + R @ ((v.co - p0) * g['echelle'])
    print('REGLAGE', g)

hauts = {o.name: o.copy() for o in (corps, tete)}
for n, o in hauts.items():
    o.data = bpy.data.objects[n].data.copy(); o.name = n + '_haut'; sc.collection.objects.link(o)
def etêter(o):
    # retire la tete du corps sans raser les pointes du col : tout au-dessus de la coupe pres de l'axe du cou, et tout au-dela de 4 cm
    z = H - COUPE_CORPS * H
    bm = bmesh.new(); bm.from_mesh(o.data)
    loin = [v for v in bm.verts if v.co.z > z + 0.04 or (v.co.z > z - 0.004 and (((v.co.x - a.x) ** 2 + (v.co.y - a.y) ** 2) < 0.065 ** 2 or (abs(v.co.x - a.x) < 0.055 and -0.14 < v.co.y - a.y < 0)))]
    if os.environ.get('FICHE_BRUT') == '1':   # corps de base : col simple, rien a garder au-dessus de la coupe
        loin = [v for v in bm.verts if v.co.z > z + 0.02 or (v.co.z > z - 0.004 and (v.co.x - a.x) ** 2 + (v.co.y - a.y) ** 2 < 0.13 ** 2)]
    bmesh.ops.delete(bm, geom=loin, context='VERTS'); bm.to_mesh(o.data); bm.free()
for o in (corps, hauts['corps']): etêter(o)
couper(tete, H - COUPE_TETE * H, True); couper(hauts['tete'], H - COUPE_TETE * H, True)
def raccorder_col(c, t):
    # FICHE_COL=1 : bord du cou du corps coupe net puis plaque sur le cou de la tete (plus de dents de scie)
    z = H - COUPE_CORPS * H
    bm = bmesh.new(); bm.from_mesh(c.data)
    pres = lambda p: (p.x - a.x) ** 2 + (p.y - a.y) ** 2 < 0.13 ** 2
    geo = [f for f in bm.faces if f.calc_center_median().z > z - 0.06 and pres(f.calc_center_median())]
    geo = list({x for f in geo for x in [f, *f.edges, *f.verts]})
    bmesh.ops.bisect_plane(bm, geom=geo, plane_co=(0, 0, z - 0.008), plane_no=(0, 0, 1))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > z - 0.0079 and pres(v.co)], context='VERTS')
    bord = {v for e in bm.edges if e.is_boundary for v in e.verts if v.co.z > z - 0.04 and pres(v.co)}
    voisins = {e.other_vert(v) for v in bord for e in v.link_edges} - bord
    for verts, poids in ((bord, 1.0), (voisins, 0.5)):
        for v in verts:
            ok, loc, nor, _ = t.closest_point_on_mesh(v.co)
            if ok and (loc - v.co).length < 0.035: v.co = v.co.lerp(loc - nor * 0.0006, poids)
    print('COL', len(bord), 'sommets de bord')
    bm.to_mesh(c.data); bm.free()
if os.environ.get('FICHE_COL') == '1':
    bpy.context.view_layer.update()
    for c, t in ((corps, tete), (hauts['corps'], hauts['tete'])): raccorder_col(c, t)

def alleger(o, cible):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, cible / n)
    bpy.ops.object.modifier_apply(modifier=m.name)
    o.data.materials.clear()
    for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)

alleger(corps, 30000); alleger(tete, 10000)
for o, v in ((corps, False), (tete, True)):
    at = o.data.attributes.new('est_tete', 'BOOLEAN', 'FACE'); at.data.foreach_set('value', [v] * len(o.data.polygons))
for o in (corps, tete): o.select_set(True)
bpy.context.view_layer.objects.active = corps; bpy.ops.object.join()
perso = corps; perso.name = 'SK_Hero_fiche'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002); bpy.ops.object.mode_set(mode='OBJECT')
img = bpy.data.images.new('T_Hero_fiche_BC', 2048, 2048)
mat = bpy.data.materials.new('M_fiche'); mat.use_nodes = True
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = img; mat.node_tree.nodes.active = tex
perso.data.materials.append(mat)
# couleur des sources en emission pour une cuisson sans eclairage
for o in hauts.values():
    for m in o.data.materials:
        nt = m.node_tree
        bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); sortie = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        e = nt.nodes.new('ShaderNodeEmission')
        lien = bsdf.inputs['Base Color'].links
        if lien: nt.links.new(lien[0].from_socket, e.inputs['Color'])
        else: e.inputs['Color'].default_value = bsdf.inputs['Base Color'].default_value
        nt.links.new(e.outputs[0], sortie.inputs['Surface'])
# retouche des couleurs sources (29/12) : blancs rosis du corps -> blanc casse ; peau de la tete eclaircie
import numpy as np
def retoucher(o, partie):
    for m in o.data.materials:
        e = next(n for n in m.node_tree.nodes if n.type == 'EMISSION')
        if not e.inputs['Color'].links: continue
        im = e.inputs['Color'].links[0].from_node.image
        px = np.empty(len(im.pixels), dtype=np.float32); im.pixels.foreach_get(px)
        p = px.reshape(-1, 4); r, g_, b = p[:, 0].copy(), p[:, 1].copy(), p[:, 2].copy()
        v = np.maximum(np.maximum(r, g_), b); mn = np.minimum(np.minimum(r, g_), b)
        sat = (v - mn) / np.maximum(v, 1e-5)
        if partie == 'corps':
            sel = (v > 0.45) & (sat > 0.04) & (sat < 0.34) & (r >= g_) & (r >= b) & (g_ - b < 0.06)
            gris = np.minimum(0.299 * r + 0.587 * g_ + 0.114 * b + 0.06, 0.93)[sel]
            p[sel, 0] = gris; p[sel, 1] = gris * 0.985; p[sel, 2] = gris * 0.955
        else:
            sel = (v > 0.35) & (sat > 0.3) & (sat < 0.75) & (r > g_) & (g_ > b) & (g_ > 0.5 * r)
            p[sel, 0] = np.minimum(r[sel] * 1.12, 1); p[sel, 1] = np.minimum(g_[sel] * 1.17, 1); p[sel, 2] = np.minimum(b[sel] * 1.25, 1)
        print('RETOUCHE', partie, int(sel.sum()), 'px')
        im.pixels.foreach_set(px); im.update()
BRUT = os.environ.get('FICHE_BRUT') == '1'   # corps de base : pas de retouches propres a l'ancienne tenue
for n, o in hauts.items():
    if not (BRUT and n == 'corps') and os.environ.get('FICHE_SANS_RETOUCHE') != '1': retoucher(o, n)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1
bpy.ops.object.select_all(action='DESELECT')
for o in hauts.values(): o.select_set(True)
perso.select_set(True); bpy.context.view_layer.objects.active = perso
bpy.ops.object.bake(type='EMIT', use_selected_to_active=True, cage_extrusion=0.012, max_ray_distance=0.03, margin=8)
# retouche du raccord, ciblee par la position 3D : chemise (bavures rouges, plaque rose) et tache claire de la machoire
def raccord():
    me = perso.data; me.calc_loop_triangles()
    uv = me.uv_layers.active.data; est = me.attributes['est_tete'].data
    W = img.size[0]
    px = np.empty(W * W * 4, dtype=np.float32); img.pixels.foreach_get(px); p = px.reshape(W, W, 4)
    n = [0, 0]
    for t in me.loop_triangles:
        c = sum((me.vertices[i].co for i in t.vertices), mathutils.Vector()) / 3
        dx, dy, dz = c.x - a.x, c.y - a.y, c.z - zm
        col = abs(dx) < 0.048 and dy < 0.02 and -0.17 < dz < 0.012 and not est[t.polygon_index].value
        joue = abs(dx) < 0.09 and dy < 0.03 and -0.02 < dz < 0.075 and est[t.polygon_index].value
        if not (col or joue): continue
        q = np.array([uv[l].uv for l in t.loops]) * W
        x0, y0 = np.clip(np.floor(q.min(0)).astype(int) - 1, 0, W - 1); x1, y1 = np.clip(np.ceil(q.max(0)).astype(int) + 1, 0, W - 1)
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        l0 = ((q[1, 1] - q[2, 1]) * (gx - q[2, 0]) + (q[2, 0] - q[1, 0]) * (gy - q[2, 1])) / d
        l1 = ((q[2, 1] - q[0, 1]) * (gx - q[2, 0]) + (q[0, 0] - q[2, 0]) * (gy - q[2, 1])) / d
        dedans = (l0 > -0.08) & (l1 > -0.08) & (1 - l0 - l1 > -0.08)
        bloc = p[y0:y1 + 1, x0:x1 + 1]
        r, g_, b = bloc[..., 0], bloc[..., 1], bloc[..., 2]
        v = np.maximum(np.maximum(r, g_), b)
        if col:
            sel = dedans & (v > 0.22) & (r - g_ > 0.05)
            bloc[sel, :3] = (0.76, 0.75, 0.73); n[0] += int(sel.sum())
        else:
            sel = dedans & (v > 0.62) & (r - g_ > 0.04) & (g_ - b < 0.07)
            bloc[sel, :3] = (0.70, 0.52, 0.36); n[1] += int(sel.sum())
    img.pixels.foreach_set(px); img.update()
    print('RACCORD col', n[0], 'joue', n[1])
if not BRUT and os.environ.get('FICHE_SANS_RETOUCHE') != '1': raccord()
img.filepath_raw = out + '/T_Hero_fiche_BC.png'; img.file_format = 'PNG'; img.save()
for o in hauts.values(): bpy.data.objects.remove(o)
nt = mat.node_tree
nt.links.new(tex.outputs['Color'], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = 0.85
mat.roughness = 0.85
bpy.ops.object.shade_smooth()
print('TRIS', sum(len(p.vertices) - 2 for p in perso.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_fiche.blend')
# controle : 4 vues en pied + 2 gros plans
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 1000
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
sc.view_settings.view_transform = 'Standard'
import math
for nom, az, z, ech in (('face', 0, H / 2, 1.95), ('profil', 90, H / 2, 1.95), ('dos', 180, H / 2, 1.95), ('quart', 315, H / 2, 1.95),
                        ('tete_face', 0, H - 0.16, 0.42), ('tete_quart', 315, H - 0.16, 0.42)):
    a = math.radians(az); d = mathutils.Vector((math.sin(a), -math.cos(a), 0))
    cam.ortho_scale = ech; co.location = mathutils.Vector((0, 0, z)) + d * 5
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/greffe_{nom}.png'; bpy.ops.render.render(write_still=True)

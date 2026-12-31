# blender -b <perso>/final.blend -P rig.py -- config.json
# Reprend le squelette du Hero (rig_04, metres), l'adapte par reperes, calcule des poids par zones,
# exporte le FBX en cm et rend des poses de test.
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector, Quaternion
cfg = json.load(open(sys.argv[sys.argv.index('--') + 1]))
W, nom = cfg['dossier'], cfg['nom']
o = bpy.data.objects[nom]; me = o.data
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
with bpy.data.libraries.load('C:/AI/Blender/Hero_corps/v2/export/rig_04.blend') as (src, dst):
    dst.objects = [n for n in src.objects if n == 'Armature']
arm = dst.objects[0]; bpy.context.scene.collection.objects.link(arm)
arm.matrix_world.identity()

# reperes du perso : z (hero -> perso), bras |x| et y, jambes
ZH = [0, 0.099, 0.513, 0.927, 0.967, 1.398, 1.55, 1.80]; Z = [0] + cfg['z']
XH = [0, 0.03, 0.18, 0.422, 0.663, 0.853]; X = [0, 0.03] + cfg['bras_x']
AX = cfg['bras_x']; AY = cfg['bras_y']; AZ = cfg['bras_z']
yc = cfg['yc']; jx = cfg['jambe_x']; jy = cfg['jambe_y']
BRAS = ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')
def place(n, p):
    p = Vector(p); s = 1 if p.x >= 0 else -1; base = n.split('_')[0]
    if base in BRAS:
        x = float(np.interp(abs(p.x), XH, X))
        hz = float(np.interp(abs(p.x), [0.18, 0.422, 0.663, 0.853], [1.411, 1.401, 1.38, 1.38]))
        return Vector((s * x, float(np.interp(x, AX, AY)) + (p.y - float(np.interp(abs(p.x), [0.18, 0.422, 0.663], [0.038, 0.054, 0.012]))) * 0.85,
                       float(np.interp(x, AX, AZ)) + (p.z - hz) * 0.85))
    z = float(np.interp(p.z, ZH, Z))
    if base in ('thigh', 'calf', 'foot', 'ball'):
        i = {0.927: 0, 0.513: 1, 0.099: 2, 0.02: 3}[min((0.927, 0.513, 0.099, 0.02), key=lambda v: abs(v - p.z))]
        y = [jy[0], jy[1], jy[2], jy[3]][i] if not (i == 3 and base == 'ball' and p.y < -0.1) else jy[4]
        y -= s * cfg.get('jambe_dy', [0] * 5)[4 if y == jy[4] else i]   # appui decale : un pied devant
        return Vector((s * jx[i], y, z))
    if base == 'clavicle':
        return Vector((s * (0.03 if abs(p.x) < 0.1 else AX[0]), yc - 0.02 if abs(p.x) < 0.1 else AY[0], AZ[0] - 0.01 if abs(p.x) < 0.1 else AZ[0]))
    if n == 'root': return p
    return Vector((0, p.y - 0.012 + yc, z))
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for b in eb: b.use_connect = False
pts = {b.name: (b.head.copy(), b.tail.copy()) for b in eb}
for b in eb:
    h, t = pts[b.name]; b.head = place(b.name, h); b.tail = place(b.name, t)
    if (b.tail - b.head).length < 0.005: b.tail = b.head + Vector((0, 0, 0.02))
bpy.ops.object.mode_set(mode='OBJECT')
B = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in arm.data.bones}

# ---- poids ----
if cfg.get('suppr'):   # eclats parasites : au-dela de |x| et au-dessus de z
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    sx, sz = cfg['suppr']
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) > sx and v.co.z > sz], context='VERTS')
    bm.to_mesh(me); bm.free()
CAPEBAS = None
if cfg.get('cape') and not cfg.get('jupe'):   # ce qui est loin des os de jambe est la cape : on la detache
    import bmesh
    segs = []
    for sfx in 'lr':
        for k, ray in (('thigh_', 0.19), ('calf_', 0.135), ('foot_', 0.15), ('ball_', 0.14)):
            b_ = arm.data.bones[k + sfx]; segs.append((b_.head_local.copy(), b_.tail_local.copy(), ray))
    zpel = arm.data.bones['pelvis'].head_local.z
    def dist_jambe(c):
        m_ = 9.0
        for a_, b_, ray in segs:
            d_ = b_ - a_; t = max(0.0, min(1.0, (c - a_).dot(d_) / d_.length_squared))
            m_ = min(m_, (c - a_ - d_ * t).length)
        return m_
    img_ = next(nd for nd in me.materials[0].node_tree.nodes if nd.type == 'TEX_IMAGE').image
    w_, h_ = img_.size; px_ = np.empty(w_ * h_ * 4, dtype=np.float32); img_.pixels.foreach_get(px_); px_ = px_.reshape(h_, w_, 4)
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    def feu(f):   # rouge / orange / jaune
        u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
        r_, g_, b_ = px_[int(min(max(v, 0), .9999) * h_), int(min(max(u, 0), .9999) * w_), :3]
        return r_ > 0.45 and b_ < r_ * 0.45
    g = set()
    for f in bm.faces:
        c = f.calc_center_median()
        if c.z < zpel - 0.03:
            d = dist_jambe(c)
            if d > 0.26 or (d > 0.11 and feu(f)): g.add(f)
    for it in range(4):   # pas de confettis : une face suit la majorite de ses voisines
        for f in bm.faces:
            if f.calc_center_median().z >= zpel - 0.03: continue
            v_ = [x for e in f.edges for x in e.link_faces if x != f]
            k = sum(x in g for x in v_)
            if k >= 2: g.add(f)
            elif k == 0: g.discard(f)
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len({f in g for f in e.link_faces}) == 2 and (e.verts[0].co.z + e.verts[1].co.z) / 2 < zpel - 0.08])
    bm.verts.ensure_lookup_table()
    liste = [bool(v.link_faces) and all(f in g for f in v.link_faces) for v in bm.verts]
    bm.to_mesh(me); bm.free()
    CAPEBAS = np.array(liste)
if cfg.get('jupe'):   # detacher les bottes du tissu : sinon la jupe est tiree en traine
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    def dans(f):
        c = f.calc_center_median()
        return c.z < cfg.get('botte_z', 0.36) and abs(abs(c.x) - jx[2]) < cfg.get('botte_r', 0.045) and jy[4] - 0.05 < c.y < jy[2] + cfg.get('botte_dy', 0.035)
    g = {f for f in bm.faces if dans(f)}
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len({f in g for f in e.link_faces}) == 2])
    bm.verts.ensure_lookup_table()
    liste = [bool(v.link_faces) and all(f in g for f in v.link_faces) for v in bm.verts]
    bm.to_mesh(me); bm.free()
    BOTTE = np.array(liste)
n = len(me.vertices)
C = np.array([v.co[:] for v in me.vertices])
x, y, z = C[:, 0], C[:, 1], C[:, 2]; ax = np.abs(x)
img = next(nd for nd in me.materials[0].node_tree.nodes if nd.type == 'TEX_IMAGE').image
w_, h_ = img.size; px = np.empty(w_ * h_ * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(h_, w_, 4)
col = np.zeros((n, 3)); nb = np.zeros(n)
for lp in me.loops:
    u, v = me.uv_layers[0].data[lp.index].uv
    col[lp.vertex_index] += px[int(min(max(v, 0), .9999) * h_), int(min(max(u, 0), .9999) * w_), :3]; nb[lp.vertex_index] += 1
col /= np.maximum(nb, 1)[:, None]
def seg(name):
    a, b = B[name]; d = b - a
    t = np.clip(((C - a) @ d) / max(d @ d, 1e-9), 0, 1)
    return np.linalg.norm(C - (a + t[:, None] * d), axis=1)
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
noms = [b.name for b in arm.data.bones]
P = {k: np.zeros(n) for k in noms}
fait = np.zeros(n, bool)

# tete et cou
hz = B['head'][0][2]
# buste (base) : interpolation le long de la colonne
chaine = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head']
centres = [(B[k][0][2] + B[k][1][2]) / 2 for k in chaine[:-1]] + [hz + 0.02]
for i, k in enumerate(chaine):
    fp = np.zeros(len(chaine)); fp[i] = 1
    P[k] = np.interp(z, centres, fp)
# cou fin : la tete doit rester entiere
tete = z > hz + 0.01
for k in chaine: P[k][tete] = 1.0 if k == 'head' else 0.0
# epaules
ep = smooth((ax - 0.06) / (AX[0] - 0.04)) * smooth((z - (AZ[0] - 0.14)) / 0.08) * (z < hz)
for s, sfx in ((1, 'l'), (-1, 'r')):
    m = (x * s > 0)
    v = 0.75 * ep * m
    for k in chaine: P[k] *= (1 - v)
    P['clavicle_' + sfx] += v

# cheveux longs : suivent la tete puis le dos
if cfg.get('cheveux'):
    hr, hg, hb = col[:, 0], col[:, 1], col[:, 2]
    poil = (hb > hg + 0.04) & (hb >= hr - 0.02) & (hr < 0.72) & (z > cfg['cheveux_bas']) & (z < hz + 0.02) & (ax < 0.30) & ~((y < yc - 0.07) & (z < 1.2))
    t = smooth((hz + 0.02 - z) / 0.30)
    for k in noms: P[k][poil] = 0
    P['head'][poil] = (1 - t)[poil]
    bas = np.interp(z, [B['spine_02'][0][2], B['spine_05'][1][2]], [0, 1])
    P['spine_05'][poil] = (t * bas)[poil]; P['spine_03'][poil] = (t * (1 - bas))[poil]
    fait |= poil

# cape : suit le dos, pas les jambes
if cfg.get('cape'):
    r_, g_, b_ = col[:, 0], col[:, 1], col[:, 2]
    cape = (r_ > 0.3) & (g_ < r_ * 0.95) & (b_ < r_ * 0.45) & (y > cfg['cape']) & (z < AZ[0] + 0.12) & ~fait
    zs_ = [B['pelvis'][0][2] - 0.15, B['spine_02'][0][2], B['spine_05'][0][2] + 0.05]
    for k in noms: P[k][cape] = 0
    for i_, k in enumerate(('pelvis', 'spine_02', 'spine_05')):
        fp = [0, 0, 0]; fp[i_] = 1
        P[k][cape] = np.interp(z, zs_, fp)[cape]
    fait |= cape
    print('CAPE', int(cape.sum()))

if CAPEBAS is not None:
    cb = CAPEBAS & ~fait & (ax < AX[1])
    for k in noms: P[k][cb] = 0
    P['pelvis'][cb] = 1.0; fait |= cb
    print('CAPE_BAS', int(cb.sum()))

# bras
bras_m = (ax > AX[0] - 0.015) & (z > AZ[0] - cfg.get('bras_h', 0.13)) & (z < AZ[0] + cfg.get('bras_h', 0.13)) & ~fait
bras_m &= ~((ax < AX[0] + 0.05) & (y > yc + 0.09))
for s, sfx in ((1, 'l'), (-1, 'r')):
    m = bras_m & (x * s > 0)
    if not m.any(): continue
    main = [k for k in noms if k.endswith('_' + sfx) and k.split('_')[0] in BRAS[2:]]
    D = np.stack([seg(k) for k in main], 1)
    Wm = 1 / (D + 0.004) ** 6; Wm /= Wm.sum(1)[:, None]
    xa = ax; el, wr = AX[1], AX[2]
    s_up = 1 - smooth((xa - (el - 0.05)) / 0.10); s_main = smooth((xa - (wr - 0.035)) / 0.07)
    s_low = np.clip(1 - s_up - s_main, 0, 1)
    root = 1 - smooth((xa - (AX[0] - 0.015)) / 0.08)    # raccord a l'epaule
    for k in noms: P[k][m] *= root[m]
    P['upperarm_' + sfx][m] += (s_up * (1 - root))[m]
    P['lowerarm_' + sfx][m] += (s_low * (1 - root))[m]
    for i, k in enumerate(main): P[k][m] += (s_main * (1 - root))[m] * Wm[m, i]
    fait |= m

# bas du corps
zp = B['pelvis'][0][2]; zk = B['calf_l'][0][2]; za = B['foot_l'][0][2]
bas = (z < zp + 0.04) & ~fait
if cfg.get('jupe'):
    t = smooth((zp + 0.04 - z) / (zp - zk + 0.10))
    jambe = cfg.get('jupe_suivi', 0.72) * t
    gauche = smooth((x + 0.11) / 0.22)
    cf = smooth((zk + 0.12 - z) / 0.30) * cfg.get('jupe_mollet', 0.2)
    for k in noms: P[k][bas] = 0
    P['pelvis'][bas] = (1 - jambe)[bas]
    for sfx, cote in (('l', gauche), ('r', 1 - gauche)):
        P['thigh_' + sfx][bas] = (jambe * cote * (1 - cf))[bas]
        P['calf_' + sfx][bas] = (jambe * cote * cf)[bas]
    # bottes : collees aux os de jambe
    for s, sfx in ((1, 'l'), (-1, 'r')):
        d = np.minimum(np.minimum(seg('calf_' + sfx), seg('foot_' + sfx)), seg('ball_' + sfx))
        botte = BOTTE & (x * s > 0)
        for k in noms: P[k][botte] = 0
        cheville = smooth((z - (za - 0.04)) / 0.09)
        P['calf_' + sfx][botte] = cheville[botte]
        orteil = smooth((B['ball_' + sfx][0][1] + 0.03 - y) / 0.06)
        P['foot_' + sfx][botte] = ((1 - cheville) * (1 - orteil))[botte]
        P['ball_' + sfx][botte] = ((1 - cheville) * orteil)[botte]
else:
    for s, sfx in ((1, 'l'), (-1, 'r')):
        m = bas & (x * s > 0)
        hanche = smooth((zp + 0.02 - z) / 0.12)
        genou = smooth((zk + 0.05 - z) / 0.10); chev = smooth((za + 0.05 - z) / 0.07)
        orteil = smooth((B['ball_' + sfx][0][1] + 0.03 - y) / 0.06)
        for k in noms: P[k][m] = 0
        P['pelvis'][m] = (1 - hanche)[m]
        P['thigh_' + sfx][m] = (hanche * (1 - genou))[m]
        P['calf_' + sfx][m] = (hanche * genou * (1 - chev))[m]
        P['foot_' + sfx][m] = (hanche * genou * chev * (1 - orteil))[m]
        P['ball_' + sfx][m] = (hanche * genou * chev * orteil)[m]

M = np.stack([P[k] for k in noms], 1)
ed = np.empty(len(me.edges) * 2, dtype=np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1)
for it in range(4):
    S = np.zeros_like(M); np.add.at(S, ed[:, 0], M[ed[:, 1]]); np.add.at(S, ed[:, 1], M[ed[:, 0]])
    M = 0.5 * M + 0.5 * np.where(deg[:, None] > 0, S / np.maximum(deg, 1)[:, None], M)
# 4 influences
idx = np.argsort(M, 1)[:, :-4]; np.put_along_axis(M, idx, 0, 1)
M /= np.maximum(M.sum(1), 1e-9)[:, None]
o.vertex_groups.clear()
for j, k in enumerate(noms):
    nz = np.where(M[:, j] > 0.004)[0]
    if not len(nz): continue
    g = o.vertex_groups.new(name=k)
    for i in nz: g.add([int(i)], float(M[i, j]), 'REPLACE')
o.parent = arm
md = o.modifiers.new('a', 'ARMATURE'); md.object = arm
for p in me.polygons: p.use_smooth = True
print('SANS_POIDS', int((M.sum(1) < 0.5).sum()), 'OS', len(noms))
bpy.ops.wm.save_as_mainfile(filepath=W + '/rig.blend')

# ---- poses de test (orientations monde) ----
sc = bpy.context.scene
def tourner(nom_os, axe, deg_):
    pb = arm.pose.bones[nom_os]; bpy.context.view_layer.update()
    R = Quaternion(Vector(axe), math.radians(deg_)).to_matrix().to_4x4()
    h = pb.head.copy()
    from mathutils import Matrix
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
def raz():
    for pb in arm.pose.bones: pb.matrix_basis.identity()
def poseA():   # repos bras bas
    raz(); tourner('upperarm_l', (0, 1, 0), 70); tourner('upperarm_r', (0, 1, 0), -70)
def poseB():   # course
    raz()
    tourner('thigh_l', (1, 0, 0), -35); tourner('calf_l', (1, 0, 0), 30)
    tourner('thigh_r', (1, 0, 0), 25); tourner('calf_r', (1, 0, 0), 45)
    tourner('upperarm_l', (0, 1, 0), 65); tourner('upperarm_r', (0, 1, 0), -65)
    tourner('upperarm_l', (1, 0, 0), 30); tourner('upperarm_r', (1, 0, 0), -30)
    tourner('spine_02', (1, 0, 0), 8); tourner('head', (0, 0, 1), 20)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.05
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'TEXTURE'
sc.view_settings.view_transform = 'Standard'
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.color = (0.18, 0.18, 0.2)
arm.hide_render = True
sc.render.resolution_x = sc.render.resolution_y = 600
tuiles = []
for i, (pose, ang) in enumerate(((poseA, 0), (poseA, 40), (poseB, 0), (poseB, 90), (poseB, 180))):
    pose(); r = math.radians(ang)
    cam.location = Vector((math.sin(r) * 8, -math.cos(r) * 8, 0.9)); cam.rotation_euler = (math.pi / 2, 0, r)
    sc.render.filepath = f'{W}/_p{i}.png'; bpy.ops.render.render(write_still=True); tuiles.append(sc.render.filepath)
ims = []
for p in tuiles:
    im = bpy.data.images.load(p); a_ = np.empty(600 * 600 * 4, dtype=np.float32); im.pixels.foreach_get(a_); ims.append(a_.reshape(600, 600, 4)); os.remove(p)
cat = np.concatenate(ims, 1); res = bpy.data.images.new('pl', 3000, 600, alpha=True); res.pixels.foreach_set(cat.ravel())
res.filepath_raw = W + '/poses.png'; res.file_format = 'PNG'; res.save()

# ---- export FBX en cm ----
raz()
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01
o.parent = None; o.scale = (100,) * 3; arm.scale = (100,) * 3
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
o.parent = arm
bpy.ops.export_scene.fbx(filepath=f'{W}/SK_{nom}.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         mesh_smooth_type='FACE', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y', bake_anim=False)
bpy.ops.wm.save_as_mainfile(filepath=W + '/rig_cm.blend')
print('EXPORT', f'{W}/SK_{nom}.fbx', 'pelvis_cm', [round(v, 1) for v in arm.data.bones['pelvis'].head_local])

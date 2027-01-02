# Ajuste pantalon, chemise, veste et epaulieres aux largeurs de la planche (rapports par hauteur).
# blender -b v2/Hero_tenue.blend -P fiche_ajuste.py -- rapports.json sortie_dir     (l'original n'est pas reecrit)
import bpy, bmesh, sys, math, os, json, mathutils
import numpy as np
V = mathutils.Vector
rf, out = sys.argv[sys.argv.index('--') + 1:][:2]
r = json.load(open(rf)); ZS = np.array(r['z'])
KX = np.clip(r['x'], 0.70, 1.18); KY = np.clip(r['y'], 0.74, 1.15)
lisser = lambda a: np.convolve(np.pad(a, 3, mode='edge'), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, 'valid')
KXv, KYv = lisser(KX), lisser(KY)
# bassin, ceinture et accessoires : UN SEUL facteur au-dessus de 0,62 m (aucune torsion possible)
PX = float(np.clip(np.mean(KX[(ZS > 0.62) & (ZS < 1.12)]), 1.0, 1.06)); PY = float(np.clip(np.mean(KY[(ZS > 0.62) & (ZS < 1.12)]), 0.98, 1.04))
sc = bpy.context.scene
noms = ('Tenue', 'Chemise', 'Veste', 'Epauliere_l', 'Epauliere_r')
obj = {n: bpy.data.objects[n] for n in noms}
arm = bpy.data.objects['Armature']


def doux(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def centres(pts, zs):
    """Milieu de la boite des sommets a chaque hauteur (x, y)."""
    res = []
    for z in zs:
        q = pts[np.abs(pts[:, 2] - z) < 0.03]
        res.append(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2) if len(q) else (np.nan, np.nan))
    a = np.array(res)
    for i in range(2):
        ok = ~np.isnan(a[:, i]); a[:, i] = np.interp(zs, zs[ok], a[ok, i])
    return a


def nuage(ns):
    return np.array([(obj[n].matrix_world @ v.co)[:] for n in ns for v in obj[n].data.vertices])


tenue = nuage(['Tenue']); buste = nuage(['Veste', 'Chemise', 'Tenue'])
jg = centres(tenue[(tenue[:, 0] > 0.005) & (tenue[:, 0] < 0.28)], ZS)
jd = centres(tenue[(tenue[:, 0] < -0.005) & (tenue[:, 0] > -0.28)], ZS)
tr = centres(buste[np.abs(buste[:, 0]) < 0.17], ZS)

for n, o in obj.items():
    for v in o.data.vertices:
        p = v.co.copy(); z = p.z
        if n == 'Veste' and z < 1.33 and abs(p.x) < 0.24:       # ourlet remonte
            z2 = z + 0.07 * max(0.0, min(1.0, (1.33 - z) / 0.165)) * (1 - doux((abs(p.x) - 0.18) / 0.06))
        else:
            z2 = z
        if n == 'Tenue':
            t = doux((z2 - 0.48) / 0.14)
            j = jg if p.x >= 0 else jd
            cx, cj = np.interp(z2, ZS, j[:, 0]), np.interp(z2, ZS, j[:, 1])
            f = doux((z2 - (ZS[0] - 0.08)) / 0.08)
            kx = 1 + (np.interp(z2, ZS, KXv) - 1) * f; ky = 1 + (np.interp(z2, ZS, KYv) - 1) * f
            xj = cx + (p.x - cx) * kx; yj = cj + (p.y - cj) * ky
            cyp = float(np.interp(0.95, ZS, tr[:, 1]))
            v.co = V((xj + (p.x * PX - xj) * t, yj + (cyp + (p.y - cyp) * PY - yj) * t, z2))
            continue
        kx, ky = np.interp(z2, ZS, KXv), np.interp(z2, ZS, KYv)
        if z2 < ZS[0]:                                          # sous la cheville : on ne touche pas
            f = doux((z2 - (ZS[0] - 0.08)) / 0.08); kx, ky = 1 + (kx - 1) * f, 1 + (ky - 1) * f
        # buste : autour de l'axe, effet eteint dans les bras
        a = abs(p.x); s = 1 if p.x >= 0 else -1
        att = 1 - doux((a - 0.17) / 0.19)
        cy = np.interp(z2, ZS, tr[:, 1])
        xt = p.x + (kx - 1) * (p.x if a <= 0.17 else s * 0.17 * att)
        yt = p.y + (ky - 1) * (p.y - cy) * (1.0 if a <= 0.17 else att)
        # jambes : chaque jambe autour de son propre axe
        j = jg if p.x >= 0 else jd
        cx, cj = np.interp(z2, ZS, j[:, 0]), np.interp(z2, ZS, j[:, 1])
        xj = cx + (p.x - cx) * kx; yj = cj + (p.y - cj) * ky
        t = doux((z2 - 0.84) / 0.12) if n == 'Tenue' else 1.0
        v.co = V((xj + (xt - xj) * t, yj + (yt - yj) * t, z2))
    o.data.update()

# ---------------------------------------------------------------- bande de taille : chemise propre sous l'ourlet remonte
ch = obj['Chemise']; toile = bpy.data.materials['toile']
cy = float(np.interp(1.18, ZS, tr[:, 1]))
ref_z = [1.075, 1.13, 1.18, 1.23, 1.285]
niveaux = [(float(z), float(np.interp(z, ref_z, [0.118, 0.115, 0.117, 0.124, 0.126])), float(np.interp(z, ref_z, [0.090, 0.087, 0.089, 0.096, 0.100])))
           for z in np.linspace(1.075, 1.285, 24)]
N = 96


def plis(i, z):
    th = 2 * math.pi * i / N
    return 1 + 0.007 * math.sin(th * 11 + 3 * math.sin(z * 25)) + 0.005 * math.sin(th * 19 - z * 30)
sommets = [(a * plis(i, z) * math.sin(2 * math.pi * i / N), cy - b * plis(i, z) * math.cos(2 * math.pi * i / N), z) for z, a, b in niveaux for i in range(N)]
faces = [(N * k + i, N * k + (i + 1) % N, N * (k + 1) + (i + 1) % N, N * (k + 1) + i) for k in range(len(niveaux) - 1) for i in range(N)]
me = bpy.data.meshes.new('Taille'); me.from_pydata(sommets, [], faces); me.update()
ta = bpy.data.objects.new('Taille', me); sc.collection.objects.link(ta); me.materials.append(toile)
for p in me.polygons:
    p.use_smooth = True
kd = mathutils.kdtree.KDTree(len(ch.data.vertices))
for v in ch.data.vertices:
    kd.insert(v.co, v.index)
kd.balance()
groupes = [g.name for g in ch.vertex_groups]
for v in me.vertices:
    for g in ch.data.vertices[kd.find(v.co)[1]].groups:
        n = groupes[g.group]
        (ta.vertex_groups.get(n) or ta.vertex_groups.new(name=n)).add([v.index], g.weight, 'REPLACE')
ta.modifiers.new('a', 'ARMATURE').object = arm; ta.parent = arm
# la bande remplace le bas de la chemise (bord dechiquete)
bm = bmesh.new(); bm.from_mesh(ch.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.265), plane_no=(0, 0, 1), clear_inner=True)
bm.to_mesh(ch.data); bm.free()
os.makedirs(out, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_ajuste.blend', copy=True)

# ---------------------------------------------------------------- rendus a plat pour le juge
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1400
for o in [o for o in sc.objects if o.type in ('LIGHT', 'CAMERA')]:
    bpy.data.objects.remove(o)
cam = bpy.data.cameras.new('cq'); cam.type = 'ORTHO'; cam.ortho_scale = 1.93
co = bpy.data.objects.new('cq', cam); sc.collection.objects.link(co); sc.camera = co; arm.hide_render = True
for m in [m for m in bpy.data.materials if m.use_nodes]:
    nt = m.node_tree
    so = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None); b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if so and b:
        e = nt.nodes.new('ShaderNodeEmission'); l = b.inputs['Base Color'].links
        if l:
            nt.links.new(l[0].from_socket, e.inputs['Color'])
        else:
            e.inputs['Color'].default_value = b.inputs['Base Color'].default_value
        nt.links.new(e.outputs['Emission'], so.inputs['Surface'])
for nom, az in (('face', 0), ('p090', 90), ('dos', 180), ('p270', 270)):
    a = math.radians(az); d = V((math.sin(a), -math.cos(a), 0))
    co.location = V((0, 0, 0.91)) + d * 6; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/r_{nom}.png'; bpy.ops.render.render(write_still=True)
print('AJUSTE', out)

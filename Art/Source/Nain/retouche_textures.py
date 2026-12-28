# Retouche peinte sur la texture BaseColor, en coordonnees 3D (la generation avait perdu ces details) :
#   Nain         : emblème de montagne du tablier
#   Nain_marteau : joints orange de la tete
# Usage : run_in_blender.py --blend SK_<N>_T05_final.blend retouche_textures.py -- <N>
import bpy, json, sys
import numpy as np

N = sys.argv[sys.argv.index("--") + 1]
o = bpy.data.objects["SK_" + N]; me = o.data
path = "C:/AI/Blender/%s/textures/T_%s_BC.png" % (N, N)
img = bpy.data.images.load(path, check_existing=False)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
co = np.array([v.co[:] for v in me.vertices])
uv = me.uv_layers.active.data
me.calc_loop_triangles()


def seg(p, a, b):
    d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1)


if N == "Nain":
    COUL = np.array([0.86, 0.72, 0.52])
    ligne = [np.array(p) for p in ((-0.082, 0.292), (-0.028, 0.366), (0.0, 0.33), (0.024, 0.35), (0.082, 0.292))]
    front = min(c[1] for c in co if abs(c[0]) < 0.08 and 0.28 < c[2] < 0.38)

    def poids(p, n):
        ok = (p[:, 1] < front + 0.075) & (n[1] < -0.2)
        d = np.min([seg(p[:, [0, 2]], a, b) for a, b in zip(ligne, ligne[1:])], axis=0)
        return np.clip((0.0065 - d) / 0.0025, 0, 1) * ok
else:
    COUL = np.array([1.0, 0.46, 0.06])
    # joints = creux du profil de la tete le long de son grand axe (y)
    tete = co[co[:, 2] > 0.42]
    ymax = np.abs(tete[:, 1]).max()
    ys = np.linspace(-ymax * 0.75, ymax * 0.75, 121)
    prof = np.array([np.abs(tete[np.abs(tete[:, 1] - y) < 0.006, 0]).max(initial=0) for y in ys])
    creux = []
    for i in np.argsort(prof):
        if prof[i] < np.median(prof) - 0.004 and all(abs(ys[i] - c) > 0.04 for c in creux):
            creux.append(ys[i])
    creux = creux[:4] or [-0.07, 0.07]
    zmin = tete[np.abs(tete[:, 1]) > 0.05, 2].min()

    def poids(p, n):
        ok = p[:, 2] > zmin - 0.005
        d = np.min([np.abs(p[:, 1] - c) for c in creux], axis=0)
        bruit = 0.0016 * np.sin(p[:, 2] * 260) * np.cos(p[:, 0] * 310)
        return np.clip((0.0055 + bruit - d) / 0.002, 0, 1) * ok

total = 0
for t in me.loop_triangles:
    a = np.array([uv[i].uv[:] for i in t.loops]) * (W, H)
    lo = np.floor(a.min(0) - 2).astype(int); hi = np.ceil(a.max(0) + 2).astype(int)
    xs, ys_ = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], W)), np.arange(max(lo[1], 0), min(hi[1], H)))
    if not xs.size: continue
    q = np.stack([xs.ravel() + 0.5, ys_.ravel() + 0.5], 1)
    m = np.array([a[1] - a[0], a[2] - a[0]]).T
    det = np.linalg.det(m)
    if abs(det) < 1e-6: continue
    b = np.linalg.solve(m, (q - a[0]).T).T
    w0 = 1 - b[:, 0] - b[:, 1]
    dedans = (b[:, 0] > -0.06) & (b[:, 1] > -0.06) & (w0 > -0.06)
    if not dedans.any(): continue
    v = co[list(t.vertices)]
    p = w0[:, None] * v[0] + b[:, :1] * v[1] + b[:, 1:] * v[2]
    k = poids(p[dedans], np.array(t.normal[:]))
    if not k.any(): continue
    x = xs.ravel()[dedans]; y = ys_.ravel()[dedans]
    s = k > 0
    px[y[s], x[s], :3] = px[y[s], x[s], :3] * (1 - k[s, None]) + COUL * k[s, None]
    total += int(s.sum())
img.pixels = px.ravel()
img.filepath_raw = path; img.file_format = "PNG"; img.save()
print("@@JSON@@" + json.dumps({"ok": True, "texels": total, "creux": [round(float(c), 3) for c in creux] if N != "Nain" else None}))

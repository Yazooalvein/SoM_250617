import json

K = r"C:\AI\Kimodo\kimodo_out\hache"
O = r"C:\AI\Kimodo\kimodo_out\coups"

# rh / rf / lf : repere personnage ; lh : relatif a l'epaule gauche, dans le repere du buste
GARDE = dict(t=0.0, hips=[0, 0, -8], yaw=10, twist=5, lean=8,
             rh=[30, 28, 112], blade=[0, 0.45, 0.9], lh=[6, 27, -27],
             rf=[20, -18, 0], lf=[-18, 20, 0])


def g(t, e="io", **kw):
    return {**GARDE, "t": t, "e": e, **kw}


L1 = [
    g(0.0),
    dict(t=0.20, e="out", hips=[0, -6, -8], yaw=30, twist=20, lean=-4, rh=[44, -12, 170], blade=[0.2, -0.7, 0.7], lh=[4, 34, -20], lf=[-18, 26, 8]),
    dict(t=0.30, e="in", hips=[0, 24, -20], yaw=0, twist=0, lean=24, rh=[18, 60, 108], blade=[0.1, 0.8, -0.55], lh=[-4, 14, -32], lf=[-18, 48, 0]),
    dict(t=0.40, e="out", hips=[0, 28, -22], yaw=-22, twist=-20, lean=26, rh=[-24, 40, 76], blade=[-0.7, 0.55, -0.45], lh=[-12, 2, -40]),
    dict(t=0.55, rh=[-28, 30, 86], blade=[-0.8, 0.3, -0.5]),
    g(0.85),
]

L2 = [
    g(0.0),
    dict(t=0.18, e="out", hips=[0, -2, -12], yaw=-30, twist=-25, lean=10, rh=[-24, 18, 140], blade=[-0.8, -0.35, 0.5], lh=[-6, 18, -34]),
    dict(t=0.29, e="in", hips=[0, 24, -20], yaw=0, twist=5, lean=24, rh=[22, 62, 102], blade=[0.15, 0.85, -0.5], lh=[2, 24, -28], rf=[20, 30, 0], lf=[-18, 6, 0]),
    dict(t=0.40, e="out", hips=[0, 24, -16], yaw=22, twist=25, lean=14, rh=[58, 20, 104], blade=[1.0, -0.2, -0.3], lh=[8, 22, -30]),
    dict(t=0.55, rh=[58, 4, 120], blade=[0.85, -0.5, 0.2]),
    g(0.85),
]

# frappe, accroche, pas de cote (le heros est deplace a gauche par le jeu), traction
CROCHET = [
    g(0.0),
    dict(t=0.22, e="out", hips=[4, -10, -10], yaw=28, twist=18, lean=-6, rh=[38, -8, 172], blade=[0, -0.6, 0.8], lh=[6, 36, -16], lf=[-18, 28, 14]),
    dict(t=0.42, e="in", hips=[0, 28, -20], yaw=-10, twist=-10, lean=22, rh=[14, 76, 135], blade=[0, 0.75, -0.65], lh=[-8, 6, -36], lf=[-18, 62, 0], rf=[20, -22, 0]),
    dict(t=0.52, hips=[0, 30, -24], rh=[14, 72, 118], blade=[0, 0.45, -0.9], lean=26),
    dict(t=0.66, e="out", hips=[-12, 8, -20], yaw=20, twist=12, lean=10, rh=[36, 56, 108], blade=[0.3, 0.6, -0.7], lh=[-12, 14, -30], lf=[-44, 26, 14], rf=[6, -6, 4]),
    dict(t=0.82, e="in", hips=[-2, 0, -28], yaw=45, twist=28, lean=8, rh=[54, 14, 100], blade=[0.6, 0.0, -0.8], lh=[2, 28, -24], lf=[-30, 30, 0], rf=[32, -30, 0]),
    dict(t=1.00, e="out", hips=[6, -10, -18], yaw=72, twist=38, lean=-6, rh=[46, -46, 116], blade=[0.25, -0.95, 0.1], lh=[10, 30, -18], rf=[34, -44, 0], lf=[-22, 24, 0]),
    dict(t=1.16),
    dict(t=1.36, hips=[2, -4, -10], yaw=35, twist=15, lean=4, rh=[44, 4, 108], blade=[0.2, -0.1, 0.95], lh=[8, 28, -25], rf=[24, -26, 10], lf=[-18, 22, 0]),
    g(1.58),
]

L3 = [
    g(0.0),
    dict(t=0.24, e="out", hips=[0, -4, -24], yaw=24, twist=14, lean=14, rh=[36, -6, 128], blade=[0.2, -0.7, 0.6], lh=[0, 30, -24], lf=[-18, 18, 0]),
    dict(t=0.50, e="out", hips=[0, 12, 12], yaw=18, twist=14, lean=-12, rh=[30, 2, 188], blade=[0, -0.45, 0.9], lh=[-10, 30, -6], lf=[-18, 36, 30], rf=[20, -14, 22]),
    dict(t=0.72, e="in", hips=[0, 30, -30], yaw=-8, twist=-10, lean=32, rh=[14, 64, 80], blade=[0, 0.7, -0.7], lh=[-16, -4, -34], lf=[-18, 58, 0], rf=[22, -12, 0]),
    dict(t=0.96, hips=[0, 28, -30]),
    g(1.27),
]

# retouches faites dans editeur_poses.html (elles remplacent les poses ci-dessus)
import os
if os.path.exists("retouches_hache.json"):
    r = json.load(open("retouches_hache.json", encoding="utf-8"))
    L1, L2, CROCHET, L3 = r["hache_l1"], r["hache_l2"], r["hache_crochet2"], r["hache_l3"]

specs = dict(skeleton=K + r"\hache_l1\hache_l1_00.bvh", clips=[
    dict(out=O + r"\hache_l1", keys=L1),
    dict(out=O + r"\hache_l2", keys=L2),
    dict(out=O + r"\hache_crochet2", keys=CROCHET),
    dict(out=O + r"\hache_l3", keys=L3),
])
json.dump(specs, open("hache.json", "w"))

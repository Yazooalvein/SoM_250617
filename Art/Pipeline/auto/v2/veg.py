# Vegetation V2 procedurale (feuilles en geometrie, pensee pour Nanite), marquee par le cataclysme mana.
# Usage : blender -b --factory-startup -P veg.py -- [Nom ...]
# Sorties : C:/AI/Blender/<Nom>_V2/export/SM_<Nom>_V2.fbx ; textures communes C:/AI/Blender/_Veg_V2/ ; planche Art/Source/_V2_planches/
import bpy, bmesh, json, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TEX = "C:/AI/Blender/_Veg_V2"; PLANCHES = os.path.join(ROOT, "Art", "Source", "_V2_planches")
os.makedirs(TEX, exist_ok=True); os.makedirs(PLANCHES, exist_ok=True)

# ------------------------------------------------------------ textures
# palette : 8 bandes (base sombre -> pointe claire)
ROWS = {"leaf": 0, "light": 1, "sick": 2, "grass": 3, "petal_v": 4, "petal_w": 5, "berry": 6, "crystal": 7}
COLS = [((28, 70, 30), (105, 170, 55)), ((70, 115, 50), (175, 210, 100)), ((90, 80, 35), (180, 160, 70)), ((45, 85, 25), (165, 195, 70)),
        ((90, 40, 150), (185, 130, 235)), ((190, 185, 205), (250, 248, 240)), ((120, 20, 25), (225, 60, 45)), ((95, 20, 190), (215, 150, 255))]


def save_png(name, arr):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels = np.dstack([arr / 255.0, np.ones((h, w))]).astype(np.float32).ravel()
    img.filepath_raw = f"{TEX}/{name}.png"; img.file_format = 'PNG'; img.save()
    return img


def palette():
    rng = np.random.default_rng(3)
    a = np.zeros((512, 512, 3))
    for r, (lo, hi) in enumerate(COLS):
        t = np.linspace(0, 1, 64)[:, None, None]
        band = np.array(lo)[None, None, :] * (1 - t) + np.array(hi)[None, None, :] * t
        var = np.repeat(rng.uniform(0.85, 1.15, 32), 16)[None, :, None]
        a[r * 64:(r + 1) * 64] = np.clip(band * var, 0, 255)
    return save_png("T_Veg_Palette", a)


def bark(name, base, vein):
    a = np.zeros((512, 512, 3))
    for y in range(512):
        for x in range(512):
            u = x / 512 * 6.2831853
            p = Vector((math.cos(u) * 4, math.sin(u) * 4, y / 512 * 5))
            n = noise.fractal(p, 0.8, 2.0, 4)
            ridge = abs(noise.noise(Vector((p.x * 2.5, p.y * 2.5, p.z * 0.6))))
            c = np.array(base) * (0.75 + 0.35 * n) * (0.55 + min(ridge * 2.2, 0.55))
            if vein:
                v = abs(noise.noise(Vector((p.x * 0.7 + 9, p.y * 0.7, p.z * 0.9))))
                if v < 0.035: c = np.array((175, 70, 255))
            a[y, x] = np.clip(c, 0, 255)
    return save_png(name, a)


# ------------------------------------------------------------ geometrie
class Build:
    def __init__(self): self.V, self.F, self.U, self.M = [], [], [], []

    def face(self, pts, uvs, mat):
        b = len(self.V); self.V += pts; self.F.append(list(range(b, b + len(pts)))); self.U.append(uvs); self.M.append(mat)

    def pal(self, row, u, t): return (u, (ROWS[row] + 0.08 + 0.84 * t) / 8)

    def tube(self, path, radii, sides=10, cap=True, row=None):
        rings, L = [], 0
        ref = Vector((1, 0, 0))
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            n1 = (ref - d * ref.dot(d)).normalized(); ref = n1; n2 = d.cross(n1)
            if i: L += (p - path[i - 1]).length
            rings.append(([p + (n1 * math.cos(a) + n2 * math.sin(a)) * radii[i] * (1 + 0.18 * noise.noise(p * 3 + Vector((math.cos(a), math.sin(a), 0)) * 2))
                           for a in (6.2831853 * k / sides for k in range(sides))], L))
        for (r0, l0), (r1, l1) in zip(rings, rings[1:]):
            for k in range(sides):
                j = (k + 1) % sides
                uvs = [(k / sides * 2, l0), ((k + 1) / sides * 2, l0), ((k + 1) / sides * 2, l1), (k / sides * 2, l1)]
                if row: uvs = [self.pal(row, 0.3, 0.35)] * 4
                self.face([r0[k], r0[j], r1[j], r1[k]], uvs, 1 if row else 0)
        if cap:
            r, l = rings[-1]
            for k in range(1, sides - 1): self.face([r[0], r[k], r[k + 1]], [self.pal(row, 0.3, 0.35)] * 3 if row else [(0, l), (0.2, l), (0.2, l + 0.1)], 1 if row else 0)

    def leaf(self, pos, d, up, length, width, row):
        d = d.normalized(); s = d.cross(up)
        if s.length < 1e-4: s = d.orthogonal()
        s.normalize(); n = s.cross(d).normalized(); u = random.random()
        a = pos; m1 = pos + d * length * 0.35; m2 = pos + d * length * 0.7; tip = pos + d * length - n * length * 0.12
        fold = n * width * 0.22
        L1, R1, L2, R2 = m1 + s * width / 2 + fold, m1 - s * width / 2 + fold, m2 + s * width * 0.38 + fold, m2 - s * width * 0.38 + fold
        P = lambda t: self.pal(row, u, t)
        self.face([a, L1, m1], [P(0), P(0.35), P(0.25)], 1); self.face([a, m1, R1], [P(0), P(0.25), P(0.35)], 1)
        self.face([m1, L1, L2, m2], [P(0.25), P(0.45), P(0.75), P(0.55)], 1); self.face([m1, m2, R2, R1], [P(0.25), P(0.55), P(0.75), P(0.45)], 1)
        self.face([m2, L2, tip], [P(0.55), P(0.75), P(1)], 1); self.face([m2, tip, R2], [P(0.55), P(1), P(0.75)], 1)

    def crystal(self, pos, d, length, r):
        d = d.normalized(); n1 = d.orthogonal().normalized(); n2 = d.cross(n1); u = random.random()
        ring = lambda h, k: [pos + d * h + (n1 * math.cos(a) + n2 * math.sin(a)) * k for a in (6.2831853 * i / 6 for i in range(6))]
        a, b = ring(-0.1 * length, r * 0.75), ring(length * 0.72, r); tip = pos + d * length
        for i in range(6):
            j = (i + 1) % 6
            self.face([a[i], a[j], b[j], b[i]], [self.pal("crystal", u, 0.1), self.pal("crystal", u + 0.06, 0.1), self.pal("crystal", u + 0.06, 0.7), self.pal("crystal", u, 0.7)], 1)
            self.face([b[i], b[j], tip], [self.pal("crystal", u, 0.7), self.pal("crystal", u + 0.06, 0.7), self.pal("crystal", u, 1)], 1)

    def cluster(self, center, radius, count, size):
        for _ in range(count):
            a = random.uniform(0, 6.283); r = radius * random.uniform(0.6, 1.25)
            self.crystal(center + Vector((math.cos(a) * radius * 0.5, math.sin(a) * radius * 0.5, 0)),
                         Vector((math.cos(a) * random.uniform(0.2, 0.9), math.sin(a) * random.uniform(0.2, 0.9), 1)), size * r / radius * random.uniform(0.6, 1.4), size * 0.17)


def rnd():
    while True:
        v = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        if 0.05 < v.length <= 1: return v


def branch(B, start, d, length, radius, depth, tips, droop=0.0, gnarl=0.25, broken=False):
    path, p, dd = [start], start.copy(), d.normalized()
    n = 6
    for i in range(n):
        dd = (dd + rnd() * gnarl + Vector((0, 0, -droop))).normalized(); p = p + dd * (length / n); path.append(p.copy())
    end_r = radius * (0.55 if depth else 0.12)
    if broken and not depth: end_r = radius * 0.7
    B.tube(path, [radius + (end_r - radius) * i / n for i in range(n + 1)], sides=14 if radius > 0.15 else 7)
    if broken and not depth:  # eclats de bois
        for k in range(5):
            o = p + Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)) * end_r * 0.7
            B.tube([o, o + (dd + rnd() * 0.3) * radius * random.uniform(1, 2.5)], [end_r * 0.25, 0.005], sides=4)
    if not depth: tips.append((p, dd)); return
    for k in range(random.randint(2, 3) if depth > 1 else 3):
        at = path[random.randint(n // 2, n)] if k else p
        a = 6.283 * k / 3 + random.uniform(-0.6, 0.6)
        side = Vector((math.cos(a), math.sin(a), random.uniform(0.0, 0.7)))
        branch(B, at, dd * 0.6 + side, length * random.uniform(0.6, 0.8), end_r * 0.85, depth - 1, tips, droop, gnarl, broken)


def roots(B, r, n=5):
    for k in range(n):
        a = 6.283 * k / n + random.uniform(-0.3, 0.3); d = Vector((math.cos(a), math.sin(a), 0))
        B.tube([d * r * 0.4 + Vector((0, 0, r * 1.5)), d * r * 1.5 + Vector((0, 0, r * 0.35)), d * r * 3.2 + Vector((0, 0, -0.05))], [r * 0.6, r * 0.38, 0.004], sides=8)


def foliage(B, c, rad, count, row, size, droop=0.0):
    for _ in range(count):
        v = rnd()
        if v.length < 0.45: v = v.normalized() * random.uniform(0.6, 1)
        pos = c + Vector((v.x * rad, v.y * rad, v.z * rad * 0.72))
        d = v + rnd() * 0.9 + Vector((0, 0, -droop))
        r = row if random.random() > 0.06 else "petal_v"  # quelques feuilles corrompues
        B.leaf(pos, d, Vector((0, 0, 1)) + rnd() * 0.5, size * random.uniform(0.7, 1.2), size * 0.55, r)


# ------------------------------------------------------------ plantes
def arbre_vivant(B, row, droop, fruits):
    tips = []
    roots(B, 0.3)
    branch(B, Vector((0, 0, 0)), Vector((0.1, 0, 1)), 2.4, 0.32, 3, tips, droop * 0.3, 0.22)
    c = sum((p for p, d in tips), Vector()) / len(tips)
    foliage(B, c + Vector((0, 0, 0.2)), 1.75, 2600, row, 0.24, droop)
    for p, d in tips:
        foliage(B, p, random.uniform(0.65, 1.0), 300, row, 0.22, droop)
        if fruits and random.random() < 0.3: B.cluster(p + Vector((0, 0, -0.45)), 0.05, 2, 0.1)
    B.cluster(Vector((0.55, -0.35, 0)), 0.2, 9, 0.6); B.cluster(Vector((-0.5, 0.4, 0)), 0.12, 5, 0.35)


def saule(B):
    tips = []
    roots(B, 0.24)
    branch(B, Vector(), Vector((0.14, 0, 1)), 2.7, 0.24, 1, tips, 0.02, 0.18)
    for k in range(5):
        a = 6.283 * k / 5
        B.tube([Vector((0.3, 0, 2.6)), Vector((0.2 + math.cos(a) * 0.35, math.sin(a) * 0.35, 3.4)), Vector((0.2 + math.cos(a) * 0.75, math.sin(a) * 0.75, 3.95))], [0.07, 0.045, 0.012], sides=6)
    top = Vector((0.2, 0, 3.9))
    foliage(B, top, 1.15, 1800, "light", 0.2, 0.6)
    for k in range(190):
        a = random.uniform(0, 6.283); r = random.uniform(0.55, 1.45)
        o = top + Vector((math.cos(a) * r, math.sin(a) * r, 0.55 * (1 - (r / 1.5) ** 2) - 0.1))
        L = random.uniform(0.7, 2.1); out = Vector((math.cos(a), math.sin(a), 0))
        row = "light" if k % 14 else "petal_v"
        for i in range(int(L / 0.075)):
            t = i * 0.075 / L
            p = o + out * 0.28 * t - Vector((0, 0, L * t)) + rnd() * 0.035
            B.leaf(p, Vector((0, 0, -1)) + rnd() * 0.55, out, 0.19 * (1 - 0.4 * t), 0.075, row)
    for _ in range(9):
        a = random.uniform(0, 6.283); p = top + Vector((math.cos(a) * 1.35, math.sin(a) * 1.35, random.uniform(-1.1, -0.3)))
        for v in (0, 1): baie(B, p + Vector((v * 0.08, 0, -v * 0.05)), 0.09)
    B.cluster(Vector((0.5, -0.3, 0)), 0.16, 7, 0.45)


def souche_haute(B):
    roots(B, 0.7, 8)
    for k in range(5):  # contreforts
        a = 6.283 * k / 5 + 0.3; d = Vector((math.cos(a), math.sin(a), 0))
        B.tube([d * 0.45 + Vector((0, 0, 1.3)), d * 0.7 + Vector((0, 0, 0.55)), d * 1.35 + Vector((0, 0, 0.02))], [0.14, 0.2, 0.008], sides=10)
    B.tube([Vector((0, 0, 0)), Vector((0, 0, 0.5)), Vector((0.06, 0, 1.3)), Vector((0.1, 0, 2.0))], [0.85, 0.62, 0.55, 0.58], sides=26, cap=True)
    for k in range(17):  # douves eclatees, larges et inegales, autour du creux
        a = 6.283 * k / 17 + random.uniform(-0.1, 0.1); d = Vector((math.cos(a), math.sin(a), 0)); h = random.uniform(2.35, 3.6 if k % 3 else 4.0)
        r = random.uniform(0.12, 0.2)
        B.tube([d * 0.45 + Vector((0, 0, 1.6)), d * 0.47 + Vector((0.1, 0, (1.6 + h) / 2)), d * random.uniform(0.45, 0.68) + Vector((0.12, 0, h))],
               [r, r * 0.8, r * random.uniform(0.1, 0.45)], sides=7)
    for a, h, L in ((0.2, 1.6, 1.5), (2.7, 2.2, 1.3), (4.3, 1.2, 1.0), (1.5, 2.6, 0.8)):
        d = Vector((math.cos(a), math.sin(a), 0))
        tips = []
        branch(B, d * 0.45 + Vector((0, 0, h)), d + Vector((0, 0, 0.45)), L, 0.19, 2, tips, 0, 0.3)
    # noeud creux : bourrelet de bois et lueur mana
    c = Vector((0, -0.58, 1.15))
    B.tube([c + Vector((math.cos(t) * 0.2, 0, math.sin(t) * 0.25)) for t in (6.283 * i / 14 for i in range(15))], [0.065] * 15, sides=8, cap=False)
    for k in range(9):
        B.crystal(c + Vector((random.uniform(-0.08, 0.08), 0.08, random.uniform(-0.12, 0.05))), Vector((random.uniform(-0.4, 0.4), -1, random.uniform(-0.2, 0.6))), 0.22, 0.04)
    B.cluster(Vector((0.05, 0, 2.05)), 0.25, 12, 1.0); B.cluster(Vector((0.95, -0.65, 0)), 0.14, 7, 0.5)


def arbre_mort(B, casse):
    tips = []
    roots(B, 0.32)
    if casse:
        branch(B, Vector(), Vector((0, 0, 1)), 2.6, 0.45, 0, tips, 0, 0.12, True)
        for a, h in ((0.4, 1.3), (3.4, 1.8)):
            branch(B, Vector((0, 0, h)), Vector((math.cos(a), math.sin(a), 0.7)), 0.9, 0.13, 1, tips, 0, 0.4)
        B.cluster(Vector((0, 0, 2.5)), 0.22, 12, 0.8)
    else:
        branch(B, Vector(), Vector((-0.15, 0, 1)), 2.2, 0.3, 3, tips, 0.04, 0.45)
        for p, d in tips[::5]: B.crystal(p - d * 0.05, d + rnd() * 0.4, 0.3, 0.05)
    B.cluster(Vector((0.5, -0.3, 0)), 0.2, 10, 0.65)


def buisson(B, fleurs):
    for _ in range(26):
        a, r = random.uniform(0, 6.283), random.uniform(0, 0.4)
        end = Vector((math.cos(a) * r, math.sin(a) * r, random.uniform(0.3, 0.75) - r * 0.4))
        B.tube([Vector((0, 0, 0)), end * 0.5 + Vector((0, 0, 0.12)), end], [0.03, 0.018, 0.006], sides=5)
        foliage(B, end, 0.24, 130, "light" if fleurs else "leaf", 0.085)
        for _ in range(3 if fleurs else 4):
            v = rnd().normalized(); v.z = abs(v.z); p = end + v * 0.24
            if fleurs: fleur(B, p, v, 0.045, "petal_v")
            else: B.crystal(p, v, 0.035, 0.016) if random.random() < 0.2 else baie(B, p, 0.018)
    B.cluster(Vector((0.38, -0.24, 0)), 0.06, 6, 0.2)


def baie(B, p, r):
    pts = [p + Vector(v) * r for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    u = random.random()
    for i, j, k in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
        B.face([pts[i], pts[j], pts[k]], [B.pal("berry", u, 0.4), B.pal("berry", u, 0.8), B.pal("berry", u, 1)], 1)


def fleur(B, p, n, size, row):
    n = n.normalized(); t = n.orthogonal().normalized(); s = n.cross(t)
    for k in range(6):
        a = 6.283 * k / 6
        B.leaf(p, t * math.cos(a) + s * math.sin(a) + n * 0.35, n, size, size * 0.65, row)
    baie(B, p + n * size * 0.15, size * 0.18)


def brin(B, base, a, h, lean, w, row):
    d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); u = random.random(); n = 7; prev = None
    for i in range(n + 1):
        t = i / n
        p = base + d * (lean * t * t * h) + Vector((0, 0, h * (t - 0.35 * lean * t * t * t)))
        ww = w * (1 - t ** 1.6) + 0.001; cur = (p - s * ww, p + d * ww * 0.5, p + s * ww)
        if prev:
            t0 = (i - 1) / n
            for k in (0, 1):
                B.face([prev[k], prev[k + 1], cur[k + 1], cur[k]], [B.pal(row, u, t0), B.pal(row, u + 0.03, t0), B.pal(row, u + 0.03, t), B.pal(row, u, t)], 1)
        prev = cur


def herbe(B):
    for _ in range(520):
        a, r = random.uniform(0, 6.283), random.random() ** 0.6 * 0.3
        brin(B, Vector((math.cos(a) * r, math.sin(a) * r, 0)), a + random.uniform(-1, 1), random.uniform(0.35, 0.8) * (1.15 - r), random.uniform(0.15, 0.8), 0.012,
             "grass" if random.random() > 0.15 else "sick")
    for _ in range(9):
        a, r, h = random.uniform(0, 6.283), random.uniform(0.05, 0.25), random.uniform(0.45, 0.75)
        p = Vector((math.cos(a) * r, math.sin(a) * r, 0)); top = p + Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, h))
        B.tube([p, (p + top) / 2, top], [0.006, 0.005, 0.003], sides=4, row="grass"); fleur(B, top, Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, 1)), 0.04, "petal_v")
    B.cluster(Vector((0.18, -0.2, 0)), 0.05, 4, 0.2)


def fleurs(B):
    for i in range(34):
        a, r = random.uniform(0, 6.283), random.random() ** 0.5 * 0.42; h = random.uniform(0.14, 0.38) * (1.2 - r)
        p = Vector((math.cos(a) * r, math.sin(a) * r, 0)); top = p + Vector((random.uniform(-0.05, 0.05), random.uniform(-0.05, 0.05), h))
        B.tube([p, (p + top) / 2 + Vector((0.015, 0, 0)), top], [0.007, 0.005, 0.004], sides=4, row="grass")
        fleur(B, top, Vector((random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 1)), random.uniform(0.04, 0.065), "petal_v" if i % 3 else "petal_w")
        for k in range(3): B.leaf(p + Vector((0, 0, h * 0.2 * k)), Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0.4)), Vector((0, 0, 1)), 0.11, 0.045, "leaf")
    for _ in range(160):
        a, r = random.uniform(0, 6.283), random.random() ** 0.5 * 0.45
        brin(B, Vector((math.cos(a) * r, math.sin(a) * r, 0)), a, random.uniform(0.08, 0.18), 0.6, 0.008, "grass")
    B.cluster(Vector((0.2, -0.3, 0)), 0.05, 4, 0.16)


def fougere(B):
    for f in range(18):
        a = 6.283 * f / 18 * 2.4 + random.uniform(-0.2, 0.2); h = random.uniform(0.35, 0.8); reach = random.uniform(0.65, 0.95) * (0.7 if f % 3 == 0 else 1)
        d = Vector((math.cos(a), math.sin(a), 0)); row = "leaf" if f % 6 else "sick"
        pts = [d * (0.04 + reach * t) + Vector((0, 0, h * math.sin(t * 2.3) * 0.85 + 0.02)) for t in (i / 18 for i in range(19))]
        B.tube(pts, [0.012 * (1 - i / 20) for i in range(19)], sides=4, row="leaf")
        for i in range(2, 19):
            tg = (pts[min(i + 1, 18)] - pts[i - 1]).normalized(); s = tg.cross(Vector((0, 0, 1))).normalized()
            L = 0.17 * math.sin(math.pi * (i - 1) / 19) + 0.025
            for sg in (-1, 1): B.leaf(pts[i], s * sg + tg * 0.7 - Vector((0, 0, 0.15)), Vector((0, 0, 1)), L, L * 0.3, row)
    B.cluster(Vector((0.22, -0.18, 0)), 0.05, 5, 0.18)


PLANTS = {
    "Prop_ArbreVivantA": (6.0, lambda B: arbre_vivant(B, "leaf", 0.0, False)), "Prop_ArbreVivantB": (5.0, saule),
    "Prop_ArbreMortA": (5.0, lambda B: arbre_mort(B, False)), "Prop_ArbreMortB": (3.5, souche_haute),
    "Prop_BuissonA": (1.0, lambda B: buisson(B, False)), "Prop_BuissonB": (1.0, lambda B: buisson(B, True)),
    "Prop_HerbeHaute": (0.8, herbe), "Prop_Fleurs": (0.4, fleurs), "Prop_Fougere": (0.8, fougere),
}


def mat(name, img, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    b = nt.nodes["Principled BSDF"]; nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    return m


def bbox(o):
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])


def render(objs, path):
    pts = [p for o in objs for p in bbox(o)]
    a = Vector([min(p[i] for p in pts) for i in range(3)]); b = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (a + b) / 2; size = max((b - a).x, (b - a).z * 1.57)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24
    sc.render.resolution_x = 1100; sc.render.resolution_y = 700
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.55, 0.55, 0.58, 1)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 2.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.12
    sc.collection.objects.link(cam); sc.camera = cam
    v = Vector((0.1, -1, 0.2)).normalized(); cam.location = ctr + v * size * 4
    cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = names or list(PLANTS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette(); bark("T_Veg_Bark", (120, 85, 60), True); bark("T_Veg_BarkMort", (125, 112, 108), True); bark("T_Veg_BarkPale", (215, 180, 135), True); bark("T_Veg_BarkBrun", (155, 88, 48), True)
    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        random.seed(sum(map(ord, name)))
        height, fn = PLANTS[name]; B = Build(); fn(B)
        me = bpy.data.meshes.new(f"SM_{name}_V2"); me.from_pydata(B.V, [], B.F); me.update()
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            for li, c in zip(p.loop_indices, B.U[p.index]): uv.data[li].uv = c
        bt = "T_Veg_BarkBrun" if name.endswith("MortB") else "T_Veg_BarkMort" if "Mort" in name else "T_Veg_BarkPale" if name.endswith("VivantB") else "T_Veg_Bark"
        me.materials.append(mat("M_Veg_Bark" + bt[len("T_Veg_Bark"):], bpy.data.images.load(f"{TEX}/{bt}.png")))
        me.materials.append(mat("M_Veg_Palette", bpy.data.images.load(f"{TEX}/T_Veg_Palette.png"), 0.6))
        for p in me.polygons: p.material_index = B.M[p.index]; p.use_smooth = B.M[p.index] == 0
        ob = bpy.data.objects.new(f"SM_{name}_V2", me); bpy.context.scene.collection.objects.link(ob)
        mn, mx = bbox(ob); k = height / mx.z
        me.transform(Matrix.Scale(k, 4)); me.update()
        out = f"C:/AI/Blender/{name}_V2/export"; os.makedirs(out, exist_ok=True)
        ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f"{out}/SM_{name}_V2.fbx", use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE',
                                 apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y')
        bpy.ops.wm.save_as_mainfile(filepath=f"C:/AI/Blender/{name}_V2/{name}_V2.blend")
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        objs = [ob]; fbx = f"C:/AI/Blender/{name}/export/SM_{name}.fbx"
        if os.path.exists(fbx):
            before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=fbx)
            ref = next(o for o in set(bpy.data.objects) - before if o.type == 'MESH')
            tx = f"C:/AI/Blender/{name}/export/T_{name}_BC.png"
            if os.path.exists(tx): ref.data.materials.clear(); ref.data.materials.append(mat("V1", bpy.data.images.load(tx)))
            bpy.context.view_layer.update()
            r0, r1 = bbox(ref); mn, mx = bbox(ob); g = max(mx.x - mn.x, r1.x - r0.x) * 0.06
            ref.location.x += -g - r1.x; ob.location.x += g - mn.x; objs = [ref, ob]
            bpy.context.view_layer.update()
        render(objs, os.path.join(PLANCHES, name + "_V2.png"))
        print("@@VEG@@", name, json.dumps({"tris": tris, "h": height}), flush=True)


if __name__ == "__main__": main()

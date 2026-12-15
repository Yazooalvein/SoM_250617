# T11 etape 1 -- analyse de la forme de Lapyn pour placer les os
#   Objets, ilots (tete / queue), coupe horizontale par tranches de hauteur :
#   la ou la silhouette se separe en deux amas en X = base des oreilles.
# Usage : run_in_blender.py --blend SK_Lapyn_T10_final.blend t11_01_analyse.py
import bpy, bmesh, json

res = {"objets": [(o.name, o.type, [round(d, 3) for d in o.dimensions], [round(v, 3) for v in o.location]) for o in bpy.data.objects]}
lo = bpy.data.objects["SK_Lapyn"]
bm = bmesh.new(); bm.from_mesh(lo.data); bm.verts.ensure_lookup_table()

# ilots
seen, ilots = set(), []
for v in bm.verts:
    if v.index in seen: continue
    pile, ile = [v], []
    seen.add(v.index)
    while pile:
        a = pile.pop(); ile.append(a.co.copy())
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen: seen.add(b.index); pile.append(b)
    ilots.append(ile)
res["ilots"] = [{"n": len(i), "min": [round(min(c[k] for c in i), 3) for k in range(3)],
                 "max": [round(max(c[k] for c in i), 3) for k in range(3)]} for i in ilots]

tete = max(ilots, key=len)
zmin, zmax = min(c.z for c in tete), max(c.z for c in tete)
tranches = []
N = 30
for t in range(N):
    z0 = zmin + (zmax - zmin) * t / N; z1 = zmin + (zmax - zmin) * (t + 1) / N
    xs = sorted(c.x for c in tete if z0 <= c.z < z1)
    ys = [c.y for c in tete if z0 <= c.z < z1]
    if not xs: continue
    # amas en X : coupure si trou > 4 cm
    amas, debut = [], xs[0]
    for a, b in zip(xs, xs[1:]):
        if b - a > 0.04: amas.append((round(debut, 3), round(a, 3))); debut = b
    amas.append((round(debut, 3), round(xs[-1], 3)))
    tranches.append({"z": round((z0 + z1) / 2, 3), "x_amas": amas, "y": [round(min(ys), 3), round(max(ys), 3)]})
res["tranches"] = tranches
print("@@JSON@@" + json.dumps(res))

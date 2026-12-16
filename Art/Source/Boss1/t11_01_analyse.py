# Boss1 T11 etape 1 -- analyse du mesh pour placer le squelette : tranches de hauteur (cote gauche +X)
# Usage : run_in_blender.py --blend SK_Boss1_T05_final.blend t11_01_analyse.py
import bpy, json
from mathutils import Vector
me = bpy.data.objects["SK_Boss1"].data
co = [v.co.copy() for v in me.vertices]
rows = []
z = 0.0
while z < 4.0:
    s = [c for c in co if z <= c.z < z + 0.2]
    if s:
        g = [c for c in s if c.x > 0.05]
        row = {"z": round(z, 1), "n": len(s), "x": [round(min(c.x for c in s), 2), round(max(c.x for c in s), 2)],
               "y": [round(min(c.y for c in s), 2), round(max(c.y for c in s), 2)]}
        if g:
            # amas du cote gauche par bandes de x (0.25 m) : comptes pour reperer jambes / bras / lames
            bandes = {}
            for c in g:
                k = round(int(c.x / 0.25) * 0.25, 2); bandes[k] = bandes.get(k, 0) + 1
            row["bandes_x_gauche"] = bandes
            avant = [c for c in g if c.y < 0.3]
            if avant: row["y_moyen_gauche_avant"] = round(sum(c.y for c in avant) / len(avant), 2)
        rows.append(row)
    z += 0.2
lame = [c for c in co if c.x > 1.45]
res = {"tranches": rows}
if lame:
    res["lame_gauche"] = {"n": len(lame), "z": [round(min(c.z for c in lame), 2), round(max(c.z for c in lame), 2)],
                          "y": [round(min(c.y for c in lame), 2), round(max(c.y for c in lame), 2)],
                          "centre": [round(sum(c[i] for c in lame) / len(lame), 2) for i in range(3)]}
dos = [c for c in co if c.y > 0.7]
if dos: res["dos_y_sup_0.7"] = {"n": len(dos), "z": [round(min(c.z for c in dos), 2), round(max(c.z for c in dos), 2)], "y_max": round(max(c.y for c in dos), 2)}
haut = [c for c in co if c.z > 3.0 and abs(c.x) < 0.6 and c.y < 0.2]
if haut: res["tete"] = {"n": len(haut), "centre": [round(sum(c[i] for c in haut) / len(haut), 2) for i in range(3)], "y_min": round(min(c.y for c in haut), 2)}
print("@@JSON@@" + json.dumps(res))

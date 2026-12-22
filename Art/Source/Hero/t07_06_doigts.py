"""Ajoute les os des doigts (noms Manny, sans metacarpiens) au squelette non skinne.
Usage : blender SK_Hero_T07_02_squelette.blend --python t07_06_doigts.py -- sortie.blend
Les doigts sont detectes sur le maillage : 4 bandes en Y au-dela des jointures, pouce cote avant (-Y)."""
import sys
import json
import bpy
import bmesh
import numpy as np
from mathutils import Vector

out = sys.argv[-1]
arm = bpy.data.objects["Armature"]
mesh = bpy.data.objects["SK_Hero"]
bm = bmesh.new()
bm.from_mesh(mesh.data)
bm.transform(mesh.matrix_world)
# coutures UV : souder pour que la connectivite suive la geometrie
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
bm.verts.ensure_lookup_table()


def ilots(garde):
    vus, res = set(), []
    for v in garde:
        if v in vus:
            continue
        pile, comp = [v], []
        vus.add(v)
        while pile:
            a = pile.pop()
            comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b in garde and b not in vus:
                    vus.add(b)
                    pile.append(b)
        res.append(comp)
    return res


rapport = {}
plans = {}
for cote, s in (("l", 1), ("r", -1)):
    h = arm.matrix_world @ arm.data.bones[f"hand_{cote}"].head_local
    main = {v for v in bm.verts if s * (v.co.x - h.x) > 0.0 and abs(v.co.z - h.z) < 0.12}
    # 4 doigts : bandes en Y (k-moyennes) au-dela des jointures ; l'annulaire et l'auriculaire sont soudes
    # par endroits sur ce maillage, les ilots de connectivite ne suffisent pas
    base_x = 0.095
    bouts_v = [v.co for v in main if s * (v.co.x - h.x) > 0.11]
    ys = np.array([c.y for c in bouts_v])
    centres = np.percentile(ys, [12, 37, 63, 88])
    for _ in range(30):
        lab = np.argmin(np.abs(ys[:, None] - centres[None, :]), axis=1)
        centres = np.array([ys[lab == i].mean() if (lab == i).any() else centres[i] for i in range(4)])
    doigts = {}
    for i, nom in enumerate(("index", "middle", "ring", "pinky")):   # avant (index) -> arriere
        c = [co for co, l in zip(bouts_v, lab) if l == i]
        if len(c) < 6:
            raise SystemExit(f"@@ doigt {nom} introuvable main {cote}")
        xmax = max(s * co.x for co in c)
        fin = [co for co in c if s * co.x > xmax - 0.008]
        bout = sum(fin, Vector()) / len(fin)
        bout.x = s * xmax
        racine = [co for co in c if s * (co.x - h.x) < 0.13]
        milieu = sum(racine, Vector()) / len(racine)
        direction = (bout - milieu).normalized()
        base = milieu - direction * ((s * (milieu.x - h.x) - base_x) / max(0.5, abs(direction.x)))
        doigts[nom] = (base, bout)
    y_index = float(centres[0]) - 0.01
    cut = base_x
    # pouce : sommet le plus eloigne en avant de la main
    cand = [v for v in main if v.co.y < y_index - 0.008 and s * (v.co.x - h.x) < base_x + 0.02]
    if not cand:
        raise SystemExit(f"@@ pouce introuvable main {cote}")
    bout = max(cand, key=lambda v: (v.co - h).length + (h.y - v.co.y)).co.copy()
    base = h + Vector((s * 0.025, -0.022, -0.008))
    doigts["thumb"] = (base, bout)
    plans[cote] = doigts
    rapport[cote] = {"coupe": round(cut, 3), **{n: round((b - a).length, 3) for n, (a, b) in doigts.items()}}

for o in bpy.context.view_layer.objects:
    o.select_set(False)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
inv = arm.matrix_world.inverted()
for cote, doigts in plans.items():
    for nom, (a, b) in doigts.items():
        parent = arm.data.edit_bones[f"hand_{cote}"]
        pts = [a, a.lerp(b, 0.45), a.lerp(b, 0.73), b]
        for i in range(3):
            eb = arm.data.edit_bones.new(f"{nom}_0{i + 1}_{cote}")
            eb.head, eb.tail = inv @ pts[i], inv @ pts[i + 1]
            eb.parent = parent
            eb.use_connect = i > 0
            eb.align_roll(Vector((0, -1, 0)) if nom == "thumb" else Vector((0, 0, 1)))
            parent = eb
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "doigts": rapport, "os": len(arm.data.bones)}))

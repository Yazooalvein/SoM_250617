# Chobin Hood : retire la fleche encochee (tige + pointe) du high ET du low, apres t02 (coordonnees finales : 1 m de haut, pieds a z = 0).
# La tige est un segment 3D P0 -> P1 (mesure sur les rendus face / profil) ; rayon fin le long de la tige, plus large vers la pointe (empennage / fer).
# Les trous du low sont rebouches (holes_fill), ceux du high restent ouverts (source de bake seulement).
# Usage : run_in_blender.py --blend SK_ChobinHood_T02_clean.blend t02b_retirer_fleche.py -- <blend_sortie> [x0 y0 z0 x1 y1 z1 rayon]
import bpy, bmesh, json, sys
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]
P0 = np.array([float(v) for v in a[1:4]]) if len(a) >= 7 else np.array([-0.125, -0.31, 0.495])
P1 = np.array([float(v) for v in a[4:7]]) if len(a) >= 7 else np.array([0.33, -0.265, 0.275])
R0 = float(a[7]) if len(a) >= 8 else 0.016
rapport = {}

def coords(ob):
    n = len(ob.data.vertices); co = np.empty(n * 3, dtype=np.float64); ob.data.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    mw = np.array(ob.matrix_world); return co @ mw[:3, :3].T + mw[:3, 3]

def ajuster(co, p0, p1, fenetre=0.05, iters=4000, tol=0.011):
    """RANSAC : droite 3D la mieux fournie en sommets (la tige est droite et longue) parmi les sommets proches du segment estime (en x,z) et devant le corps (y)."""
    d = p1 - p0; L = np.linalg.norm(d); u = d / L
    t = np.clip(((co - p0) @ u) / L, 0, 1); proj = p0 + np.outer(t, d)
    d2 = np.hypot(co[:, 0] - proj[:, 0], co[:, 2] - proj[:, 2])
    cand = co[(d2 < fenetre) & (co[:, 1] < -0.15)]
    rng = np.random.default_rng(1); best = (0, None, None)
    for _ in range(iters):
        i, j = rng.integers(0, len(cand), 2); a_, b_ = cand[i], cand[j]
        if np.linalg.norm(b_ - a_) < 0.25: continue
        uu = (b_ - a_) / np.linalg.norm(b_ - a_)
        dist = np.linalg.norm(np.cross(cand - a_, uu), axis=1)
        k = int((dist < tol).sum())
        if k > best[0]: best = (k, a_, uu)
    k, a_, uu = best
    dist = np.linalg.norm(np.cross(cand - a_, uu), axis=1); inl = cand[dist < tol]
    tt = (inl - a_) @ uu
    return a_ + uu * (tt.min() - 0.01), a_ + uu * (tt.max() + 0.02), k, len(cand)

P0, P1, nin, ncand = ajuster(coords(bpy.data.objects["SK_ChobinHood_high"]), P0, P1)
if P1[0] < P0[0]: P0, P1 = P1, P0                       # P1 = pointe (x le plus grand), P0 = cote poing
rapport["droite"] = {"p0": [round(float(v), 3) for v in P0], "p1": [round(float(v), 3) for v in P1], "inliers": nin, "candidats": ncand}

def retirer(ob, boucher):
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    mw = np.array(ob.matrix_world)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    d = P1 - P0; L = np.linalg.norm(d); u = d / L
    t = np.clip(((co - P0) @ u) / L, 0.0, 1.0)
    dist = np.linalg.norm(co - (P0 + np.outer(t, d)), axis=1)
    beyond = ((co - P0) @ u) / L
    rayon = R0 + 0.028 * np.clip((t - 0.78) / 0.22, 0, 1)         # plus large vers la pointe
    sel = (dist < rayon) & (beyond > -0.02) & (beyond < 1.08)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    cible = [bm.verts[i] for i in np.nonzero(sel)[0]]
    bmesh.ops.delete(bm, geom=cible, context='VERTS')
    # debris flottants (morceaux detaches par la coupe)
    bm.verts.ensure_lookup_table()
    seen, comps = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, c = [v], []; seen.add(v.index)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen: seen.add(o.index); st.append(o)
        comps.append(c)
    comps.sort(key=len, reverse=True)
    flot = [v for c in comps[1:] for v in c]
    if flot: bmesh.ops.delete(bm, geom=flot, context='VERTS')
    if boucher:
        bords = [e for e in bm.edges if e.is_boundary]
        if bords: bmesh.ops.holes_fill(bm, edges=bords, sides=24)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return {"retires": int(sel.sum()), "debris": len(flot), "reste": len(me.vertices), "pieces": len(comps)}

rapport["low"] = retirer(bpy.data.objects["SK_ChobinHood"], True)
rapport["high"] = retirer(bpy.data.objects["SK_ChobinHood_high"], False)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, **rapport}))

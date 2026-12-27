"""MAP-Mantis organique -- relief de la sortie du boyau cote C2b.

L'ancien massif en terrasses (z 22, e 0..50, n 155..185) est remplace par une butte arrondie dont le flanc nord forme
deux avancees rocheuses autour de la bouche, et qui se fond en pentes douces ailleurs. Comble aussi le vide qui
existait entre la crete et C2b. Dalles SM_Cont_5_3 et 6_3, calculees d'apres les copies d'origine
/Game/Art/Horizon/_Orig/ (copies temporaires a creer avant de relancer). Puis habillage_sortie_mante.py.
Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
"""
import math
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_s = open(PROJ + 'Outils/organique_souterrain.py', encoding='utf-8').read()
B = {'unreal': unreal, 'math': math}
exec(_s[_s.index('def bruit(x, y):'):_s.index('def dedans(')], B)
bruit, doux, seg = B['bruit'], B['doux'], B['seg']
LST, MQ, ME = unreal.GeometryScript_List, unreal.GeometryScript_MeshQueries, unreal.GeometryScript_MeshEdits
E0, E1, N0, N1 = -12, 68, 144, 201
BN, MOUCHE, AXE = 184, (27, 33), 30.0
BOYAU = [(48, 136, -22), (44, 150, -17), (28, 155, -12), (12, 150, -8), (6, 160, -4), (14, 170, 1), (27, 174, 5),
         (30, 184, 6)]
DALLES = {'SM_Cont_5_3': (E0, 0), 'SM_Cont_6_3': (0, E1)}


def liste(res, t):
    return [r for r in res if isinstance(r, t)][0]


# ---------------------------------------------------------------- lecture des originaux
src, H = {}, {}
for nom, (a0, a1) in DALLES.items():
    sm = unreal.load_asset('/Game/Art/Horizon/_Orig/' + nom)
    assert sm, nom
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    P = LST.convert_vector_list_to_array(liste(MQ.get_all_vertex_positions(dm, False),
                                               unreal.GeometryScriptVectorList))
    T = LST.convert_triangle_list_to_array(liste(MQ.get_all_triangle_indices(dm, False),
                                                 unreal.GeometryScriptTriangleList))
    coul = LST.convert_color_list_to_array(liste(
        unreal.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dm), unreal.GeometryScriptColorList))
    ids = []
    for k, t in enumerate(T):
        q = [P[i] for i in (t.x, t.y, t.z)]
        es, ns_ = [p.y / 100 for p in q], [p.x / 100 for p in q]
        if max(es) - min(es) > 0.5 and max(ns_) - min(ns_) > 0.5 and min(p.z for p in q) > 0:
            for i, p in zip((t.x, t.y, t.z), q):
                c = (int(round(p.y / 100)), int(round(p.x / 100)))
                if c not in H or p.z / 100 > H[c][0]:
                    H[c] = (p.z / 100.0, coul[i].r, coul[i].g, coul[i].b, coul[i].a)
        if all(a0 - 0.5 <= p.y / 100 <= a1 + 0.5 and N0 - 0.5 <= p.x / 100 <= N1 + 0.5 for p in q):
            ids.append(k)
    src[nom] = (dm, ids)


def proche(e, n):
    if (e, n) in H:
        return H[(e, n)]
    return H[min(H, key=lambda c: math.hypot(c[0] - e, c[1] - n))]


# ---------------------------------------------------------------- base : surface douce tendue entre les bords
Z = {}
for e in range(E0, E1 + 1):
    for n in range(N0, N1 + 1):
        bord = e in (E0, E1) or n in (N0, N1)
        t = (n - N0) / float(N1 - N0)
        Z[(e, n)] = proche(e, n)[0] if bord else proche(e, N0)[0] * (1 - t) + proche(e, N1)[0] * t
libres = [(e, n) for e in range(E0 + 1, E1) for n in range(N0 + 1, N1)]
for _ in range(900):
    for e, n in libres:
        v = (Z[(e - 1, n)] + Z[(e + 1, n)] + Z[(e, n - 1)] + Z[(e, n + 1)]) / 4.0
        Z[(e, n)] += 1.8 * (v - Z[(e, n)])


def fbm(x, y):
    return (bruit(x / 13.0, y / 13.0) - 0.5) + 0.5 * (bruit(x / 5.5 + 9, y / 5.5) - 0.5) \
        + 0.25 * (bruit(x / 2.3, y / 2.3 + 4) - 0.5)


def front(e):
    """ligne du pied de la paroi : en retrait a la bouche, les flancs avancent."""
    x = max(0.0, abs(e - AXE) - 4.0)
    return BN + min(6.0, (x / 8.0) ** 2 * 6.0) - max(0.0, x - 16) * 0.5 + (bruit(e / 4.2, 2.0) - 0.5) * 3.0 * min(1, x / 3)


def dome(e, n):
    # butte aux contours irreguliers
    ee, nn = e + (bruit(e / 9.0, n / 9.0) - 0.5) * 9, n + (bruit(e / 9.0 + 5, n / 9.0) - 0.5) * 9
    r2 = ((ee - 29) / 19.0) ** 2 + ((nn - 174) / 15.0) ** 2
    second = 3.5 * math.exp(-(((ee - 12) / 10.0) ** 2 + ((nn - 168) / 11.0) ** 2))
    return 8.0 * math.exp(-r2 ** 1.3) + second


h = {}
for e in range(E0, E1 + 1):
    for n in range(N0, N1 + 1):
        fen = min(1.0, min(e - E0, E1 - e, n - N0, N1 - n) / 8.0)
        f = front(e)
        m = min(float(n), f)
        z = Z[(e, int(round(m)))] + fen * (dome(e, m) + fbm(e, m) * 3.2)
        if n <= BN:                                            # le boyau reste sous terre
            for a, b in zip(BOYAU, BOYAU[1:]):
                d, t = seg(e, n, a, b)
                toit = a[2] + (b[2] - a[2]) * t + 8.6
                z = max(z, toit - 0.55 * max(0.0, d - 4.0))
        if n > f:
            x = max(0.0, abs(e - AXE) - 4.0)
            large = 1.6 + 1.0 * x
            t = doux((n - f) / large)
            bas = 6.0 if n < 192 else Z[(e, n)]
            z = z * (1 - t) + bas * t + (1 - t) * t * fbm(e * 2, n * 2) * 3.0
        if abs(e - AXE) <= 3.5 and n > BN:
            z = 6.0
        if n > 187:                                            # retour au sol d'origine de C2b avant la fontaine
            sol_c2b = H[(e, n)][0] if (e, n) in H and (n >= 196 or H[(e, n)][0] < 7.0) else 6.0
            k = doux((n - 187) / 5.0) * min(1.0, max(0.0, min(e - 2, 54 - e) / 6.0))
            z = z * (1 - k) + sol_c2b * k
        if e in (E0, E1) or n in (N0, N1):
            z = Z[(e, n)]
        h[(e, n)] = z
for e in range(MOUCHE[0], MOUCHE[1] + 1):                      # arche irreguliere, sous la voute du boyau
    voute = 6.0 + 7.0 * (1 - 0.4 * (2 * (e - AXE) / 7.0) ** 4)
    h[(e, BN)] = min(voute - 0.25, 9.2 + 1.5 * (1 - ((e - AXE) / 3.2) ** 2) + (bruit(e / 1.3, 8.0) - 0.5) * 1.0)
    h[(e, BN - 1)] = max(h[(e, BN - 1)], 14.0)

# ---------------------------------------------------------------- maillage
points, couleurs = {}, {}
for e in range(E0, E1 + 1):
    for n in range(N0, N1 + 1):
        _, r, g, b, a = proche(e, N1 if n > 170 else N0)
        de = dn = 0.0
        if E0 < e < E1 and N0 < n < N1:
            pente = math.hypot((h[(e + 1, n)] - h[(e - 1, n)]) / 2, (h[(e, n + 1)] - h[(e, n - 1)]) / 2)
            r = min(1.0, max(0.0, (pente - 0.75) / 0.6))
            mouche = MOUCHE[0] - 1 <= e <= MOUCHE[1] + 1 and BN - 1 <= n <= BN + 2
            if not mouche and e != 0:                          # roche bosselee la ou c'est raide
                dn = r * (bruit(e / 2.7, n / 1.9) - 0.5) * 2.2
                de = r * (bruit(e / 1.9 + 9, n / 2.3) - 0.5) * 1.4
        points[(e, n)] = (e + de, n + dn, h[(e, n)])
        couleurs[(e, n)] = unreal.LinearColor(r, g, b, a)

RESULT = {}
for nom, (a0, a1) in DALLES.items():
    dm, ids = src[nom]
    _, sel = unreal.GeometryScript_MeshSelection.convert_index_array_to_mesh_selection(
        dm, ids, unreal.GeometryScriptMeshSelectionType.TRIANGLES)
    ME.delete_selected_triangles_from_mesh(dm, sel)
    verts, cols, tris, rang = [], [], [], {}

    def sommet(p, c):
        verts.append(unreal.Vector(p[1] * 100.0, p[0] * 100.0, p[2] * 100.0))
        cols.append(c)
        return len(verts) - 1

    for e in range(a0, a1 + 1):
        for n in range(N0, N1 + 1):
            rang[(e, n)] = sommet(points[(e, n)], couleurs[(e, n)])
    for e in range(a0, a1):
        for n in range(N0, N1):
            if n == BN and MOUCHE[0] <= e < MOUCHE[1]:
                continue
            a, b, c, d = rang[(e, n)], rang[(e + 1, n)], rang[(e, n + 1)], rang[(e + 1, n + 1)]
            tris.append(unreal.IntVector(a, b, c))
            tris.append(unreal.IntVector(b, d, c))
    if nom == 'SM_Cont_6_3':
        for e in range(MOUCHE[0], MOUCHE[1]):                  # seuil sous l'arche
            q = [sommet((e_, n_, 5.95), couleurs[(e_, BN + 1)]) for e_, n_ in
                 ((e, BN - 1), (e + 1, BN - 1), (e, BN + 1), (e + 1, BN + 1))]
            tris.append(unreal.IntVector(q[0], q[1], q[2]))
            tris.append(unreal.IntVector(q[1], q[3], q[2]))
    tampon = unreal.GeometryScriptSimpleMeshBuffers()
    tampon.set_editor_property('vertices', verts)
    tampon.set_editor_property('triangles', tris)
    tampon.set_editor_property('vertex_colors', cols)
    ME.append_buffers_to_mesh(dm, tampon)
    unreal.GeometryScript_MeshRepair.weld_mesh_edges(dm, unreal.GeometryScriptWeldEdgesOptions())
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    unreal.GeometryScript_UVs.set_num_uv_sets(dm, 1)           # sans canal UV la construction plante l'editeur
    opt = unreal.GeometryScriptCopyMeshToAssetOptions()
    opt.set_editor_property('enable_recompute_normals', False)
    opt.set_editor_property('replace_materials', False)
    sm = unreal.load_asset('/Game/Art/Horizon/' + nom)
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, opt, unreal.GeometryScriptMeshWriteLOD())
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    RESULT[nom] = (len(ids), len(tris))

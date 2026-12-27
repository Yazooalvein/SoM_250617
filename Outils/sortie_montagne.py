"""MAP-VillageGnome -- referme la montagne au-dessus de l'ascenseur des cendres : seule la bouche de l'alcove reste.

L'ancien canyon (e 52..107, n 595..625) de la dalle SM_Cont_6_6 est remplace par un relief continu raccorde a ses
bords ; les anciennes parois en cubes (SL_Terrain, dossier Alcove) sont retirees. A lancer monde ouvert.
"""
import math
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LST, MQ, ME = unreal.GeometryScript_List, unreal.GeometryScript_MeshQueries, unreal.GeometryScript_MeshEdits
E0, E1, N0, N1 = 52, 107, 595, 625
BOUCHE = (605, 615)                # n de l'ouverture au pied de la pente

sm = unreal.load_asset('/Game/Art/Horizon/SM_Cont_6_6')
dm = unreal.DynamicMesh()
# SOURCE : dalle d'avant la taille (la taille ne doit s'appliquer qu'une fois)
source = unreal.load_object(None, SOURCE) if 'SOURCE' in globals() else sm
unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
    source, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())


def liste(res, t):
    return [r for r in res if isinstance(r, t)][0]


P = LST.convert_vector_list_to_array(liste(MQ.get_all_vertex_positions(dm, False), unreal.GeometryScriptVectorList))
T = LST.convert_triangle_list_to_array(liste(MQ.get_all_triangle_indices(dm, False),
                                             unreal.GeometryScriptTriangleList))
coul = LST.convert_color_list_to_array(liste(
    unreal.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dm), unreal.GeometryScriptColorList))
H, C = {}, {}
for p, c in zip(P, coul):
    if p.z > 1500:                                   # hors jupe
        k = (int(round(p.y / 100)), int(round(p.x / 100)))
        H[k], C[k] = p.z / 100.0, c


def bord(e, n):
    return H.get((e, n), 101.0)


def lerp_n(e, n):
    t = (n - N0) / float(N1 - N0)
    return bord(e, N0) * (1 - t) + bord(e, N1) * t


Z = {(e, n): lerp_n(e, n) for e in range(E0, E1 + 1) for n in range(N0, N1 + 1)}
for e in range(E0, E1 + 1):
    Z[(e, N0)], Z[(e, N1)] = bord(e, N0), bord(e, N1)
for n in range(N0, N1 + 1):
    Z[(E1, n)] = bord(E1, n)
libres = [(e, n) for e in range(57, E1) for n in range(N0 + 1, N1)]
for _ in range(1500):
    for e, n in libres:
        v = (Z[(e - 1, n)] + Z[(e + 1, n)] + Z[(e, n - 1)] + Z[(e, n + 1)]) / 4.0
        Z[(e, n)] += 1.7 * (v - Z[(e, n)])
for e, n in libres:
    if e >= 73:
        Z[(e, n)] = max(Z[(e, n)], 84.0)             # au-dessus du palier haut

def bruit(x, y):
    def h(i, j):
        return math.modf(abs(math.sin(i * 127.1 + j * 311.7)) * 43758.5453)[0]
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return ((h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v)


def tailler(e, n, z):
    """remplace la paroi verticale du pied de la montagne par une pente rocheuse ; arche au-dessus de la bouche."""
    if e <= 55:
        return z
    bouche = BOUCHE[0] <= n <= BOUCHE[1]
    poids = min(1.0, max(0.0, min(n - 585, 635 - n) / 8.0))
    if e == 56:
        return z + ((36.5 + 4.5 * (1 - ((n - 610) / 5.0) ** 2) if bouche else min(z, 40.0)) - z) * poids
    h = z + (min(z, 40.0 + (e - 56) * 2.4) - z) * poids
    # relief rocheux : bosses, ravines et ressauts
    rug = ((bruit(n / 11.0, e / 9.0) - 0.5) * 11 + (bruit(n / 4.5 + 9, e / 4.0) - 0.5) * 5
           + (bruit(n / 2.0 + 3, e / 2.0) - 0.5) * 2)
    h += rug * poids * min(1.0, (e - 56) / 4.0) * min(1.0, max(0.0, (E1 - e) / 6.0))
    if 602 <= n <= 618 and e >= 57:
        h = max(h, 42.8)                             # plafond de la salle basse
    if 602 <= n <= 618 and e >= 75:
        h = max(h, 84.0)                             # palier haut
    return h


for k in list(Z):
    Z[k] = tailler(k[0], k[1], Z[k])

# la bande de part et d'autre suit la meme taille
neufs = []
for p in P:
    e, n = p.y / 100.0, p.x / 100.0
    if p.z > 1500 and 55.5 < e < E1 and 585 < n < 635 and not (N0 + 0.5 < n < N1 - 0.5):
        p = unreal.Vector(p.x, p.y, tailler(int(round(e)), int(round(n)), p.z / 100.0) * 100.0)
    neufs.append(p)
ME.set_all_mesh_vertex_positions(dm, LST.convert_array_to_vector_list(neufs))

# retirer l'ancien relief de la zone
ids = []
for k, t in enumerate(T):
    q = [P[i] for i in (t.x, t.y, t.z)]
    if all(E0 - 0.5 <= p.y / 100 <= E1 + 0.5 and N0 - 0.5 <= p.x / 100 <= N1 + 0.5 for p in q) \
            and min(p.z for p in q) > 1500:
        ids.append(k)
_, sel = unreal.GeometryScript_MeshSelection.convert_index_array_to_mesh_selection(
    dm, ids, unreal.GeometryScriptMeshSelectionType.TRIANGLES)
ME.delete_selected_triangles_from_mesh(dm, sel)

verts, cols, tris, rang = [], [], [], {}
for e in range(E0, E1 + 1):
    for n in range(N0, N1 + 1):
        rang[(e, n)] = len(verts)
        verts.append(unreal.Vector(n * 100.0, e * 100.0, Z[(e, n)] * 100.0))
        a = C.get((e, N0), C.get((E1, n)))
        b = C.get((e, N1), a)
        t = (n - N0) / float(N1 - N0)
        roc = a.r * (1 - t) + b.r * t
        if N0 < n < N1 and E0 < e < E1:
            pente = math.hypot((Z[(e + 1, n)] - Z[(e - 1, n)]) / 2, (Z[(e, n + 1)] - Z[(e, n - 1)]) / 2)
            roc = max(roc, min(1.0, max(0.0, (pente - 0.6) / 0.5)), 1.0 if e < 75 else 0.0)
        cols.append(unreal.LinearColor(roc, a.g * (1 - t) + b.g * t, a.b * (1 - t) + b.b * t,
                                       a.a * (1 - t) + b.a * t))
for e in range(E0, E1):
    for n in range(N0, N1):
        if BOUCHE[0] <= n < BOUCHE[1] and e == 55:
            continue
        a, b, c, d = rang[(e, n)], rang[(e + 1, n)], rang[(e, n + 1)], rang[(e + 1, n + 1)]
        tris.append(unreal.IntVector(a, b, c))
        tris.append(unreal.IntVector(b, d, c))
for n in range(BOUCHE[0], BOUCHE[1]):               # seuil : sol sous l'arche
    k = len(verts)
    for e_, n_ in ((55, n), (58, n), (55, n + 1), (58, n + 1)):
        verts.append(unreal.Vector(n_ * 100.0, e_ * 100.0, 3000.0))
        cols.append(cols[rang[(55, n_)]])
    tris.append(unreal.IntVector(k, k + 1, k + 2))
    tris.append(unreal.IntVector(k + 1, k + 3, k + 2))
tampon = unreal.GeometryScriptSimpleMeshBuffers()
tampon.set_editor_property('vertices', verts)
tampon.set_editor_property('triangles', tris)
tampon.set_editor_property('vertex_colors', cols)
ME.append_buffers_to_mesh(dm, tampon)
unreal.GeometryScript_MeshRepair.weld_mesh_edges(dm, unreal.GeometryScriptWeldEdgesOptions())
unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
# jointure avec la dalle SM_Cont_6_7 (pas de 2 m) : sur le bord n = 640, les sommets impairs suivent ses aretes,
# sinon la paroi du pied de la montagne laisse voir a travers
pts_ = LST.convert_vector_list_to_array(liste(MQ.get_all_vertex_positions(dm, False), unreal.GeometryScriptVectorList))
arete = {int(round(p.y / 100)): p.z for p in pts_ if abs(p.x - 64000) < 1 and p.z > 1500}
for i, p in enumerate(pts_):
    e = int(round(p.y / 100))
    if abs(p.x - 64000) < 1 and p.z > 1500 and e % 2 and e - 1 in arete and e + 1 in arete:
        pts_[i] = unreal.Vector(p.x, p.y, (arete[e - 1] + arete[e + 1]) / 2)
ME.set_all_mesh_vertex_positions(dm, LST.convert_array_to_vector_list(pts_))
unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
unreal.GeometryScript_UVs.set_num_uv_sets(dm, 1)     # sans canal UV la construction du mesh plante l'editeur
opt = unreal.GeometryScriptCopyMeshToAssetOptions()
opt.set_editor_property('enable_recompute_normals', False)
opt.set_editor_property('replace_materials', False)
unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, opt, unreal.GeometryScriptMeshWriteLOD())
unreal.EditorAssetLibrary.save_loaded_asset(sm)

otes = []
for a in list(eas.get_all_level_actors()):
    l = a.get_actor_label()
    if 'SL_Terrain' in a.get_path_name() and (l.startswith('Alcove_') or l.startswith('Puits_')):
        otes.append(l)
        eas.destroy_actor(a)
les.save_all_dirty_levels()
RESULT = {'retires': ids.__len__(), 'ajoutes': len(tris), 'parois': otes,
          'pied': [round(Z[(e, 610)]) for e in range(52, 62)]}

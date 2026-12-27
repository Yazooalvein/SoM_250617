"""MAP-VillageGnome -- releve le terrain du monde (dalles SM_Cont_*) au-dessus des voutes des souterrains.

A lancer monde ouvert (L_Monde_Acte1), apres organique_souterrain.py CIBLE 'monde'. Ne fait que monter des sommets
(relancable sans effet cumule). Editeur : exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
"""
import math
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_src = open(PROJ + 'Outils/organique_souterrain.py', encoding='utf-8').read()
ns = {'unreal': unreal, 'CIBLE': 'monde'}
exec(_src[:_src.index('# ---------------------------------------------------------------- volumes')], ns)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
MARGE, COUVERTURE, PENTE = 9.0, 3.0, 1.2

# (e0, e1, n0, n1) de chaque volume, pour ne tester que les proches
PRIMS = []
for _, larg, haut, pts in ns['GALERIES'].values():
    for a, b in zip(pts, pts[1:]):
        PRIMS.append(('g', a, b, larg / 2.0, haut))
for z, haut, c in ns['SALLES'].values():
    PRIMS.append(('s', z, c, None, haut))
for a, b in zip(ns['GOUFFRE'], ns['GOUFFRE'][1:]):
    PRIMS.append(('g', (a[0], a[1], 58.0), (b[0], b[1], 58.0), 3.0, 17))


def requis(e, n):
    """hauteur minimale du terrain en (e, n)."""
    h = -1e9
    for t, a, b, demi, haut in PRIMS:
        if t == 'g':
            d, k = ns['seg'](e, n, a, b)
            d -= demi
            c = a[2] + (b[2] - a[2]) * k + haut
        else:
            d = 0.0 if ns['dedans'](e, n, b) else min(ns['seg'](e, n, p, q)[0] for p, q in zip(b, b[1:] + b[:1]))
            c = a + haut
        h = max(h, c + COUVERTURE - PENTE * max(0.0, d - MARGE))
    return h


def protege(e, n):
    """arene du Gardien, pied des monts et alcove de l'ascenseur : on n'y touche pas."""
    return n < 520 or (e < 91 and 596 < n < 624)


faits = {}
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    sm = a.static_mesh_component.static_mesh
    if not sm or not sm.get_name().startswith('SM_Cont_'):
        continue
    o, x = a.get_actor_bounds(False)
    if (o.y + x.y) / 100 < 60 or (o.y - x.y) / 100 > 350 or (o.x + x.x) / 100 < 500 or (o.x - x.x) / 100 > 820:
        continue
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    res = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    lst = [r for r in res if isinstance(r, unreal.GeometryScriptVectorList)][0]
    pts = unreal.GeometryScript_List.convert_vector_list_to_array(lst)
    t = a.get_actor_transform()
    assert abs(t.translation.z) < 1 and abs(t.scale3d.z - 1) < 1e-3, 'dalle deplacee'
    neufs, nb = [], 0
    for p in pts:
        w = unreal.MathLibrary.transform_location(t, p)
        e, n, z = w.y / 100.0, w.x / 100.0, w.z / 100.0
        # les sommets de jupe (bord enterre sous la dalle) restent en place
        if 55 < e < 355 and 520 <= n < 825 and not protege(e, n) and z > 15:
            h = requis(e, n)
            if h > z + 0.05:
                p = unreal.Vector(p.x, p.y, h * 100.0)
                nb += 1
        neufs.append(p)
    if not nb:
        continue
    unreal.GeometryScript_MeshEdits.set_all_mesh_vertex_positions(
        dm, unreal.GeometryScript_List.convert_array_to_vector_list(neufs))
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    opt = unreal.GeometryScriptCopyMeshToAssetOptions()
    opt.set_editor_property('enable_recompute_normals', False)
    opt.set_editor_property('replace_materials', False)
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, opt, unreal.GeometryScriptMeshWriteLOD())
    EAL.save_loaded_asset(sm)
    faits[sm.get_name()] = nb
RESULT = faits

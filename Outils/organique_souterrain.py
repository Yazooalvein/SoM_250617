"""MAP-VillageGnome -- souterrains "organiques" (plan : Docs/Architecture/Souterrains_v2_Plan.svg, valide 27/12/2026).

Volumes d'air (galeries voutees, salles a dome, puits, gouffre) unis par Geometry Script, sol replaque a sa hauteur
exacte, parois et voute bruitees. Deux cibles : la carte de test (defaut) ou le monde ('CIBLE': 'monde' -> sous-niveau SL_C2_Souterrain de
L_Monde_Acte1, deux bouts ouverts, exposition limitee aux cavernes, sortie non scellee).
Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal, 'ETAPE': 'roche'})
ETAPE 'roche' : (re)cree la carte et la grotte ; 'decor' : decor et gameplay (relancable).
Coordonnees : e vers l'est, n vers le nord, z, en metres monde (UE : X = n*100, Y = e*100).
"""
import math
import random
import unreal

ETAPE = globals().get('ETAPE', 'roche')
MONDE = globals().get('CIBLE', 'test') == 'monde'
MAP = '/Game/Maps/Monde_Acte1/SL_C2_Souterrain' if MONDE else '/Game/Maps/Test/L_Souterrains_Organique'
DIR = '/Game/Maps/Monde_Acte1/Souterrains' if MONDE else '/Game/Maps/Test/Souterrains'
# monde : bouts du tunnel (arene du Gardien) et de la sortie (ascenseur des cendres) -> (e0, e1, n0, n1, z0, z1)
OUVERTURES = [(143, 161, 500, 515.8, 63, 78), (76, 81.9, 602, 618, 67, 82)] if MONDE else []
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
V = unreal.Vector
assert not les.is_in_play_in_editor()

# ---------------------------------------------------------------- trace
# salles : nom -> (z du sol, hauteur de voute, contour (e, n))
SALLES = {
    'Village': (70, 28, [(96, 603), (101, 585), (121, 573), (146, 570), (166, 580), (188, 590), (196, 612), (190, 636),
                         (172, 644), (158, 660), (132, 656), (114, 643), (100, 634), (94, 618)]),
    'Entree': (58, 12, [(208, 652), (226, 646), (238, 658), (234, 676), (216, 680), (205, 668)]),
    'Effondree': (46, 16, [(150, 740), (168, 730), (190, 738), (204, 756), (192, 774), (170, 780), (154, 766),
                           (145, 752)]),
    'Cristaux': (34, 11, [(122, 672), (138, 664), (150, 674), (146, 690), (128, 690)]),
    'Jewel': (12, 19, [(276, 684), (296, 674), (318, 682), (328, 704), (318, 728), (296, 736), (278, 726), (270, 706)]),
}
# galeries : nom -> (zone, largeur, hauteur, points (e, n, z))
GALERIES = {
    'Tunnel': ('Tunnel', 8, 8, [(152, 515, 66), (152, 530, 67), (148, 546, 68), (136, 558, 69), (138, 576, 70)]),
    'Sortie': ('Village', 8, 8, [(100, 610, 70), (82, 610, 70)]),
    'Descente': ('Mines', 8, 8, [(186, 624, 70), (210, 620, 68), (226, 630, 63), (228, 646, 58), (224, 656, 58)]),
    'A': ('Mines', 9, 8, [(230, 674, 58), (244, 692, 58), (250, 716, 58), (240, 736, 58), (222, 744, 56),
                          (214, 764, 52), (196, 766, 46), (188, 764, 46)]),
    'A_boucle': ('Mines', 7, 7, [(230, 674, 58), (216, 694, 58), (220, 718, 58), (240, 736, 58)]),
    'B': ('Mines', 9, 8, [(152, 758, 46), (132, 746, 44), (126, 726, 40), (134, 708, 37), (150, 698, 34),
                          (170, 700, 34)]),
    'R1': ('Mines', 7, 7, [(170, 736, 46), (168, 714, 48), (176, 692, 52), (194, 676, 55), (208, 668, 58)]),
    'Vers_Cristaux': ('Mines', 7, 7, [(150, 698, 34), (140, 684, 34)]),
    'C': ('Mines', 9, 8, [(170, 700, 34), (192, 698, 34), (206, 684, 34), (220, 672, 34), (224, 666, 34)]),
    'C_Ascenseur': ('Mines', 8, 8, [(206, 684, 34), (224, 694, 34), (240, 700, 34), (258, 702, 34)]),
    'Antre': ('Jewel', 9, 9, [(258, 702, 12), (276, 704, 12)]),
}
# puits des monte-charges : (e, n, z bas, z haut)
PUITS = {'R2': (224, 666, 34, 58), 'Jewel': (258, 702, 12, 34)}
RAYON_PUITS = 2.15          # le plateau du BP ascenseur mesure 4 m (impose par son script de construction)
GOUFFRE = [(92, 628), (100, 628), (118, 622), (134, 630), (152, 622), (170, 628), (184, 620), (198, 612)]
Z_GOUFFRE = 58.0
PONTS = [(122, 624.3), (160, 625.6)]
# aucun bruit pres des portes et des ascenseurs : (e, n, z, rayon)
LISSE = [(94, 610, 70, 7), (172.6, 700, 50.6, 7), (224, 666, 34, 6), (224, 666, 58, 6), (258, 702, 34, 6),
         (258, 702, 12, 6)]


def bruit(x, y):
    def r(ix, iy):
        n = (ix * 374761393 + iy * 668265263) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return (n & 0xffff) / 65535.0
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return ((r(ix, iy) * (1 - fx) + r(ix + 1, iy) * fx) * (1 - fy)
            + (r(ix, iy + 1) * (1 - fx) + r(ix + 1, iy + 1) * fx) * fy)


def doux(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy), t


def dedans(e, n, c):
    ok = False
    for a, b in zip(c, c[1:] + c[:1]):
        if (a[1] > n) != (b[1] > n) and e < a[0] + (n - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            ok = not ok
    return ok


def sols(e, n, marge=1.2):
    """(hauteur, ecart a l'axe) de tous les sols couvrant (e, n)."""
    r = []
    for _, larg, _, pts in GALERIES.values():
        for a, b in zip(pts, pts[1:]):
            d, t = seg(e, n, a, b)
            if d < larg / 2.0 + marge:
                r.append((a[2] + (b[2] - a[2]) * t, d))
    for z, _, c in SALLES.values():
        bord = min(seg(e, n, a, b)[0] for a, b in zip(c, c[1:] + c[:1]))
        if dedans(e, n, c):
            r.append((float(z), 0.0))
        elif bord < marge:
            r.append((float(z), bord))
    d = min(seg(e, n, a, b)[0] for a, b in zip(GOUFFRE, GOUFFRE[1:]))
    if d < 3.0 + marge:
        r.append((Z_GOUFFRE, d))
    return r


def part_roche(e, n):
    """0 = sol, 1 = paroi : fondu sur 2 m le long des parois (evite les dents au pied des murs)."""
    retrait = 0.0
    for _, larg, _, pts in GALERIES.values():
        retrait = max(retrait, larg / 2.0 - min(seg(e, n, a, b)[0] for a, b in zip(pts, pts[1:])))
    for _, _, c in SALLES.values():
        if dedans(e, n, c):
            retrait = max(retrait, min(seg(e, n, a, b)[0] for a, b in zip(c, c[1:] + c[:1])))
    return 1.0 - doux((retrait - 0.3) / 2.0)


def sol_sous(e, n, z):
    """sol sous le point : parmi les sols du niveau le plus haut, celui dont l'axe est le plus proche."""
    dessous = [s for s in sols(e, n) if s[0] <= z + 1.3]
    if not dessous:
        return z - 9.0
    haut = max(s[0] for s in dessous)
    return min((s for s in dessous if s[0] > haut - 2.5), key=lambda s: (round(s[1], 1), -s[0]))[0]


# ---------------------------------------------------------------- volumes d'air
P = unreal.GeometryScript_Primitives
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits
LST = unreal.GeometryScript_List


def positions(mesh):
    res = MQ.get_all_vertex_positions(mesh, False)
    liste = [r for r in res if isinstance(r, unreal.GeometryScriptVectorList)][0] if isinstance(res, tuple) else res
    return LST.convert_vector_list_to_array(liste)


def volume(total, sx, sy, sz, forme):
    """boite [-0.5, 0.5]^2 x [0, 1] subdivisee, deformee par forme(u, v, w) -> (e, n, z)."""
    m = unreal.DynamicMesh()
    P.append_box(m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 100.0, 100.0, 100.0, sx, sy, sz)
    pts = []
    for p in positions(m):
        e, n, z = forme(p.x / 100.0, p.y / 100.0, p.z / 100.0)
        pts.append(V(n * 100.0, e * 100.0, z * 100.0))
    ME.set_all_mesh_vertex_positions(m, LST.convert_array_to_vector_list(pts))
    # X = nord, Y = est : miroir, donc faces a retourner pour que l'union voie un interieur
    unreal.GeometryScript_Normals.flip_normals(m)
    ME.append_mesh(total, m, unreal.Transform())


def galerie(total, a, b, larg, haut, rallonge=2.0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    pente = (b[2] - a[2]) / ln

    def forme(u, v, w):
        s = -rallonge + (u + 0.5) * (ln + 2 * rallonge)
        lat = v * larg
        z = a[2] + pente * max(0.0, min(ln, s)) + w * haut * (1 - 0.4 * (2 * v) ** 4)
        return a[0] + ux * s - uy * lat, a[1] + uy * s + ux * lat, z
    # memes sommets sur les bords du palier : subdivision dans la longueur pour suivre la pente
    volume(total, 6, 5, 3, forme)


def rayon(centre, c, ang):
    dx, dy, meilleur = math.cos(ang), math.sin(ang), 0.0
    for a, b in zip(c, c[1:] + c[:1]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = dx * ey - dy * ex
        if abs(den) < 1e-9:
            continue
        t = ((a[0] - centre[0]) * ey - (a[1] - centre[1]) * ex) / den
        s = ((a[0] - centre[0]) * dy - (a[1] - centre[1]) * dx) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6:
            meilleur = max(meilleur, t)
    return meilleur


def centre(c):
    return sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)


def salle(total, z, haut, c):
    o = centre(c)

    def forme(u, v, w):
        r = 2 * max(abs(u), abs(v))
        ang = math.atan2(v, u)
        d = rayon(o, c, ang) * r
        return o[0] + math.cos(ang) * d, o[1] + math.sin(ang) * d, z + w * haut * (1 - 0.45 * r ** 3)
    volume(total, 23, 23, 4, forme)


def puits(total, e, n, z0, z1):
    def forme(u, v, w):
        r = 2 * max(abs(u), abs(v))
        ang = math.atan2(v, u)
        return (e + math.cos(ang) * r * RAYON_PUITS, n + math.sin(ang) * r * RAYON_PUITS,
                z0 - 0.6 + w * (z1 + 8.0 - z0 + 0.6))
    volume(total, 7, 7, 8, forme)


# ---------------------------------------------------------------- roche
def materiau_roche(nom, sol, roche, teinte):
    p = DIR + '/' + nom
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
    mi = AT.create_asset(nom, DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, unreal.load_asset('/Game/Art/Ground/M_Terrain_A1'))
    for k, t in (('TexSol', sol), ('TexRoche', roche)):
        tex = unreal.load_asset('/Game/Art/Ground/T_Ground_' + t)
        assert tex, t
        MEL.set_material_instance_texture_parameter_value(mi, k, tex)
    MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*teinte))
    EAL.save_loaded_asset(mi)
    return mi


def roche():
    air = unreal.DynamicMesh()
    for _, larg, haut, pts in GALERIES.values():
        for a, b in zip(pts, pts[1:]):
            galerie(air, a, b, larg, haut)
    for z, haut, c in SALLES.values():
        salle(air, z, haut, c)
    for p in PUITS.values():
        puits(air, *p)
    for a, b in zip(GOUFFRE, GOUFFRE[1:]):
        galerie(air, (a[0], a[1], Z_GOUFFRE), (b[0], b[1], Z_GOUFFRE), 6, 17, rallonge=1.0)

    opt = unreal.GeometryScriptSolidifyOptions()
    grille = opt.get_editor_property('grid_parameters')
    grille.set_editor_property('size_method', unreal.GeometryScriptGridSizingMethod.GRID_CELL_SIZE)
    grille.set_editor_property('grid_cell_size', 75.0)
    opt.set_editor_property('grid_parameters', grille)
    opt.set_editor_property('surface_search_steps', 5)
    unreal.GeometryScript_MeshVoxelProcessing.apply_mesh_solidify(air, opt)
    unreal.GeometryScript_Normals.flip_normals(air)
    assert air.get_triangle_count() > 1000, 'union vide : %d' % air.get_triangle_count()

    pts, couleurs = [], []
    for p in positions(air):
        n, e, z = p.x / 100.0, p.y / 100.0, p.z / 100.0
        sol = sol_sous(e, n, z)
        h = z - sol
        dans_puits = any(math.hypot(e - q[0], n - q[1]) < RAYON_PUITS + 0.8 for q in PUITS.values())
        if h < 0.7 and not (dans_puits and h > 0.3):
            pts.append(V(p.x, p.y, sol * 100.0))
            r = part_roche(e, n)
            couleurs.append(unreal.LinearColor(r, r, r, 1))
            continue
        k = doux((h - 0.7) / 1.8)
        for le, ln_, lz, r in LISSE:
            if abs(z - lz - 4) < 7:
                k *= doux((math.hypot(e - le, n - ln_) - r * 0.6) / (r * 0.6))
        if dans_puits:
            k = 0.0

        def b(ech, dec):
            return (bruit((e + z * 0.71) / ech + dec, (n - z * 0.53) / ech + dec * 1.7) - 0.5) * 2
        de = k * (1.5 * b(6.0, 3.1) + 0.5 * b(2.2, 11.0))
        dn = k * (1.5 * b(6.0, 17.3) + 0.5 * b(2.2, 29.0))
        dz = k * (1.6 * b(7.0, 41.0) + 0.5 * b(2.4, 53.0))
        pts.append(V((n + dn) * 100.0, (e + de) * 100.0, max(z + dz, sol + min(h, 0.7)) * 100.0))
        couleurs.append(unreal.LinearColor(1, 1, 1, 1))
    ME.set_all_mesh_vertex_positions(air, LST.convert_array_to_vector_list(pts))
    unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(air, LST.convert_array_to_color_list(couleurs))
    unreal.GeometryScript_Normals.recompute_normals(air, unreal.GeometryScriptCalculateNormalsOptions())

    if EAL.does_asset_exist(MAP):
        assert les.load_level(MAP), MAP
        for a in list(eas.get_all_level_actors()):
            eas.destroy_actor(a)
    else:
        assert les.new_level(MAP), MAP
    if EAL.does_directory_exist(DIR):
        for p in EAL.list_assets(DIR):
            EAL.delete_asset(p)
    else:
        EAL.make_directory(DIR)
    mats = {'Village': materiau_roche('MI_Cave_Village', 'Cendre', 'RocheOcre', (0.75, 0.62, 0.55, 1)),
            'Mines': materiau_roche('MI_Cave_Mines', 'Cendre', 'Basalte', (0.85, 0.78, 0.72, 1)),
            'Jewel': materiau_roche('MI_Cave_Jewel', 'Basalte', 'Basalte', (0.72, 0.6, 0.9, 1))}

    # decoupe en dalles de 48 m (par etage) : meilleur eclairage et affichage
    res = MQ.get_all_triangle_indices(air, False)
    tri_liste = [r for r in res if isinstance(r, unreal.GeometryScriptTriangleList)][0]
    tris = LST.convert_triangle_list_to_array(tri_liste)
    dalles = {}
    for i, t in enumerate(tris):
        cx = (pts[t.x].x + pts[t.y].x + pts[t.z].x) / 3
        cy = (pts[t.x].y + pts[t.y].y + pts[t.z].y) / 3
        cz = (pts[t.x].z + pts[t.y].z + pts[t.z].z) / 3
        e_, n_, z_ = cy / 100.0, cx / 100.0, cz / 100.0
        if any(o[0] <= e_ <= o[1] and o[2] <= n_ <= o[3] and o[4] <= z_ <= o[5] for o in OUVERTURES):
            continue
        dalles.setdefault((int(cx // 4800), int(cy // 4800), int(cz // 2400)), []).append(i)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property('enable_nanite', False)
    opts.set_editor_property('enable_collision', True)
    opts.set_editor_property('collision_mode', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    opts.set_editor_property('enable_recompute_normals', False)
    for k, (cle, ids) in enumerate(sorted(dalles.items())):
        _, sel = unreal.GeometryScript_MeshSelection.convert_index_array_to_mesh_selection(
            air, ids, unreal.GeometryScriptMeshSelectionType.TRIANGLES)
        morceau = unreal.DynamicMesh()
        unreal.GeometryScript_MeshDecomposition.copy_mesh_selection_to_mesh(air, morceau, sel)
        chemin = '%s/SM_Cave_%02d' % (DIR, k)
        unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(morceau, chemin, opts)
        sm = unreal.load_asset(chemin)
        a = eas.spawn_actor_from_object(sm, V(0, 0, 0))
        cx, cy, cz = (cle[0] + 0.5) * 48, (cle[1] + 0.5) * 48, (cle[2] + 0.5) * 24
        # matiere d'apres le contenu reel de la dalle (le sol du village est a 70 m, sous le milieu de sa tranche)
        zm = sum(pts[tris[i].x].z for i in ids) / len(ids) / 100.0
        nm = sum(pts[tris[i].x].x for i in ids) / len(ids) / 100.0
        zone = 'Jewel' if cz < 30 and cy > 250 else ('Village' if zm > 65 and nm < 665 else 'Mines')
        a.static_mesh_component.set_material(0, mats[zone])
        a.set_actor_label('Grotte_%02d' % k)
        a.set_folder_path(zone + '/Roche')
        EAL.save_loaded_asset(sm)
    les.save_current_level()
    return {'sommets': len(pts), 'triangles': len(tris), 'dalles': len(dalles)}


if ETAPE == 'roche':
    RESULT = roche()
else:
    exec(open(PROJ + 'Outils/organique_souterrain_decor.py', encoding='utf-8').read())

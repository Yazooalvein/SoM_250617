"""MAP-Acte1 -- C2b "organique" sur une COPIE de L_C2_Region : /Game/Maps/Test/L_C2b_Organique.

Meme principe que organique_c2a.py (terrain calcule a partir du sol actuel, gameplay conserve), limite a la
montagne (y de 182 a 525 m). Parois selon l'etape ; fond lointain repris de l'ancienne montagne. Tunnel, village
et Mines ne sont pas touches. Voir Docs/Architecture/C2b_Redesign.md.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
La copie ne doit pas avoir ete transformee. x vers l'est (UE Y), y vers le nord (UE X), en metres.
"""
import heapq
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HAB = open(PROJ + 'Outils/habillage_acte1.py', encoding='utf-8').read()
exec(HAB[:HAB.index('# ---------------------------------------------------------------- cartes')])
C2A = open(PROJ + 'Outils/organique_c2a.py', encoding='utf-8').read()
SRC, MAP = '/Game/Maps/L_C2_Region', '/Game/Maps/Test/L_C2b_Organique_v2'

X0, X1, Y0, Y1 = -20, 262, 182, 525
NX, NY = X1 - X0 + 1, Y1 - Y0 + 1
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))

if not EAL.does_asset_exist(MAP):
    assert EAL.duplicate_asset(SRC, MAP)
    assert EAL.save_asset(MAP, False)
assert les.load_level(MAP)
acteurs_ = list(eas.get_all_level_actors())


def dossier(a):
    return str(a.get_folder_path())


assert any(dossier(a) == 'Greybox/Corniches' for a in acteurs_), 'copie deja transformee'
PAR_NOM = {a.get_actor_label(): a for a in acteurs_}
# emprise des pieces du greybox (fonctions de organique_c2a)
exec(C2A[C2A.index('def pieces(a):'):C2A.index('# ---------------------------------------------------------------- sol et murs actuels')])

# ---------------------------------------------------------------- sol et murs actuels
SOL, ETAPE = {}, {}
for a in acteurs_:
    d = dossier(a)
    if d.startswith('Greybox/') and d[8:] not in ('Murs', 'Barrieres', 'Fond'):
        for i, j, z in cellules(a, 0.3):
            if z > SOL.get((i, j), -1e9):
                SOL[(i, j)], ETAPE[(i, j)] = z, d[8:]
MURS = set()
for a in acteurs_:
    if dossier(a) in ('Greybox/Murs', 'Greybox/Barrieres'):
        o_, e_ = a.get_actor_bounds(False)
        bas, haut = (o_.z - e_.z) / 100, (o_.z + e_.z) / 100
        for i, j, _ in cellules(a, 0.3):
            if (i, j) in SOL and bas < SOL[(i, j)] + 1.2 < haut:
                MURS.add((i, j))
for c in MURS:
    SOL.pop(c, None)

# ---------------------------------------------------------------- pont, monte-charge, nacelle, chute
pont = PAR_NOM['R1_PontLevis']
pm = pont.get_editor_property('DoorMesh')
p_, f_ = pont.get_actor_location(), pont.get_actor_forward_vector()
long_pont = pm.get_editor_property('relative_scale3d').x * 100 - 40
PONT_H = (p_.y / 100, p_.x / 100, p_.z / 100)
PONT_B = ((p_.y - f_.y * long_pont) / 100, (p_.x - f_.x * long_pont) / 100, p_.z / 100)       # pont a plat
demi_pont = pm.get_editor_property('relative_scale3d').y * 50 / 100


def bouts(a):
    """(haut, bas) d'un ascenseur, en (x, y, z)."""
    l, f, off = a.get_actor_location(), a.get_actor_forward_vector(), a.get_editor_property('TravelOffset')
    return ((l.y / 100, l.x / 100, l.z / 100),
            ((l.y + f.y * off.x) / 100, (l.x + f.x * off.x) / 100, (l.z + off.z) / 100))


MONTE = bouts(PAR_NOM['R2_MonteCharge'])
NACELLE = bouts(PAR_NOM['R3_Nacelle'])


def seg2(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy)))
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy), t


niche = [c for c in SOL if ETAPE[c] == 'Niche_Chute']
corn = [c for c in SOL if ETAPE[c] == 'Corniches']
CHUTE = [(X0 + c[0], Y0 + c[1], SOL[c]) for c in niche
         if any(abs(c[0] - k[0]) <= 4 and abs(c[1] - k[1]) <= 4 and SOL[k] > SOL[c] + 2 for k in corn)]


def pres_chute(x, y, r):
    return next((z for a, b, z in CHUTE if math.hypot(x - a, y - b) < r), None)


def pres_raccourci(x, y, r):
    return (seg2(x, y, PONT_B, PONT_H)[0] < demi_pont + r
            or any(math.hypot(x - q[0], y - q[1]) < 2.0 + r for q in MONTE + NACELLE))


# interieurs (tunnel, village, Mines) : intervalle de hauteur occupe par colonne ; sols pour ne pas les barrer
INT, SOL_INT = {}, set()
for a in acteurs_:
    d = dossier(a)
    if not (d.split('/')[0] in ('Village', 'Mines', 'Tunnel') and isinstance(a, unreal.StaticMeshActor)):
        continue
    o_, e_ = a.get_actor_bounds(False)
    bas, haut = (o_.z - e_.z) / 100, (o_.z + e_.z) / 100
    plat = e_.z < 120 and ('Parois' not in d) and ('Plafonds' not in d) and ('Decor' not in d)
    for j in range(max(0, int((o_.x - e_.x) / 100 - Y0) - 2), min(NY, int((o_.x + e_.x) / 100 - Y0) + 3)):
        for i in range(max(0, int((o_.y - e_.y) / 100 - X0) - 2), min(NX, int((o_.y + e_.y) / 100 - X0) + 3)):
            v = INT.get((i, j))
            INT[(i, j)] = (bas, haut) if v is None else (min(v[0], bas), max(v[1], haut))
            if plat:
                SOL_INT.add((i, j))


def cellule(a):
    l = a.get_actor_location()
    return int(round(l.y / 100 - X0)), int(round(l.x / 100 - Y0))


depart = cellule(PAR_NOM['F1_C2b'])
if depart not in SOL:
    depart = min(SOL, key=lambda c: math.hypot(c[0] - depart[0], c[1] - depart[1]))
SPAWNS = [a for a in acteurs_ if a.get_class().get_name() == 'BP_EnemySpawnPoint_C' and Y0 < cellule(a)[1] + Y0 < Y1]
PORTES = set()
exec(C2A[C2A.index('def parcours(zones):'):C2A.index('# ---------------------------------------------------------------- elargissement')])

# ---------------------------------------------------------------- elargissement, selon l'etape
foyers = [(X0 + i, Y0 + j) for i, j in map(cellule, SPAWNS)]
# etape : (largeur de base, part irreguliere, bonus pres des ennemis)
LARG = {'Prairie': (2, 8, 8), 'Pres': (2, 7, 7), 'Gorge': (0.5, 2, 8), 'Gorge_Niche': (1, 2, 0),
        'Ravin_Fond': (3, 6, 6), 'Ravin_Descente': (1, 3, 4), 'Rive_Haute': (3, 7, 7), 'Carriere': (3, 8, 7),
        'Corniches': (0.5, 1.5, 7), 'Alpha': (2, 4, 3), 'Echelle': (0, 0, 0), 'Balcon': (0, 0, 0),
        'Niche_Chute': (0, 0, 0), 'Niche_Retour': (0.5, 1, 0), 'Grotte_Boss': (0, 1, 0), 'Prairie_Niche': (1, 3, 0)}


def largeur(c, src):
    x, y = X0 + c[0], Y0 + c[1]
    if pres_raccourci(x, y, 6) or pres_chute(x, y, 8) is not None or c in SOL_INT:
        return 0.0
    base, var, bonus = LARG.get(ETAPE[src], (1, 3, 3))
    w = base + var * bruit(x / 11.0, y / 11.0) ** 1.5
    if bonus:
        w += bonus * doux((16 - min(math.hypot(x - a, y - b) for a, b in foyers)) / 9.0)
    return w


Z = dict(SOL)
info = {c: G[c] for c in SOL}
tas = [(0.0, c, c) for c in SOL]
heapq.heapify(tas)
while tas:
    d, c, src = heapq.heappop(tas)
    for dx, dy in N4:
        n = (c[0] + dx, c[1] + dy)
        if n in Z or not (0 <= n[0] < NX and 0 <= n[1] < NY):
            continue
        nd = math.hypot(n[0] - src[0], n[1] - src[1])
        if nd > largeur(n, src):
            continue
        z, g = SOL[src], G[src]
        conflit = False
        for ex in range(-3, 4):
            for ey in range(-3, 4):
                v = (n[0] + ex, n[1] + ey)
                if v in Z and (abs(info[v] - g) > 40 or abs(Z[v] - z) > 2.0):
                    conflit = True
                    break
            if conflit:
                break
        if conflit:
            continue
        Z[n], info[n] = z, g
        heapq.heappush(tas, (nd, n, src))
z_niche = max(SOL[c] for c in niche)
BORD, NICHE = (35.0, 411.4), (30.8, 423.5)                  # bord de la corniche -> centre de la niche
SAUT = 0
for j in range(NY):
    for i in range(NX):
        k, t = seg2(X0 + i, Y0 + j, BORD, NICHE)
        if k < 2.5 and (i, j) not in Z:
            Z[(i, j)], info[(i, j)] = z_niche, 1e7
            SAUT += 1
for _ in range(4):
    nz = {}
    for c in Z:
        if c in SOL or info[c] == 1e7:
            continue
        v = [Z[(c[0] + a, c[1] + b)] for a, b in N8 if (c[0] + a, c[1] + b) in Z]
        nz[c] = sum(v + [Z[c]]) / (len(v) + 1)
    Z.update(nz)

DIST, ZV, ORI = {c: 0.0 for c in Z}, dict(Z), {c: c for c in Z}
tas = [(0.0, c, c) for c in Z]
heapq.heapify(tas)
while tas:
    d, c, src = heapq.heappop(tas)
    for dx, dy in N4:
        n = (c[0] + dx, c[1] + dy)
        if not (0 <= n[0] < NX and 0 <= n[1] < NY):
            continue
        nd = math.hypot(n[0] - src[0], n[1] - src[1])
        if nd < DIST.get(n, 1e18):
            DIST[n], ZV[n], ORI[n] = nd, Z[src], src
            heapq.heappush(tas, (nd, n, src))


def etape_de(c):
    s = ORI[c]
    for dx in range(0, 13):
        for a, b in ((dx, 0), (-dx, 0), (0, dx), (0, -dx)):
            if (s[0] + a, s[1] + b) in ETAPE:
                return ETAPE[(s[0] + a, s[1] + b)]
    return 'Prairie'


# ---------------------------------------------------------------- fond lointain : ancienne montagne et plaine
PAS = 7.0
FOND = {}
for nom in ('Montagne_Gnome', 'Terrain_Plaine'):
    a = PAR_NOM[nom]
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        a.static_mesh_component.static_mesh, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(),
        unreal.GeometryScriptMeshReadLOD())
    t_ = a.get_actor_transform()
    for k in range(unreal.GeometryScript_MeshQueries.get_num_vertex_i_ds(dm)):
        res = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, k)
        p = res[0] if isinstance(res, tuple) else res
        q = unreal.MathLibrary.transform_location(t_, p)
        cle = (int(math.floor(q.y / 100 / PAS)), int(math.floor(q.x / 100 / PAS)))
        FOND[cle] = max(FOND.get(cle, -1e9), q.z / 100)
I0, I1, J0, J1 = [f(k[n] for k in FOND) for n in (0, 1) for f in (min, max)]
for _ in range(30):
    ajout = {}
    for i in range(I0, I1 + 1):
        for j in range(J0, J1 + 1):
            if (i, j) not in FOND:
                v = [FOND[(i + a, j + b)] for a, b in N4 if (i + a, j + b) in FOND]
                if v:
                    ajout[(i, j)] = sum(v) / len(v)
    if not ajout:
        break
    FOND.update(ajout)


def M(x, y):
    u, v = x / PAS - 0.5, y / PAS - 0.5
    i, j = int(math.floor(u)), int(math.floor(v))
    fu, fv = u - i, v - j
    q = [FOND.get((min(max(i + a, I0), I1), min(max(j + b, J0), J1)), 0.0) for a, b in ((0, 0), (1, 0), (0, 1), (1, 1))]
    return (q[0] * (1 - fu) + q[1] * fu) * (1 - fv) + (q[2] * (1 - fu) + q[3] * fu) * fv


def hauteur(i, j):
    c = (i, j)
    x, y = X0 + i, Y0 + j
    if c in Z:
        h = Z[c] + (0.0 if c in SOL else (bruit(x / 9.0, y / 9.0) - 0.5) * 0.3)
    else:
        d, z, m = DIST[c], ZV[c], M(x, y)
        et = etape_de(c)
        n = bruit(x / 27.0, y / 27.0)
        cote_montagne = m > z + 1.5
        if et.startswith('Gorge'):
            h = z + (9.0 + 7.0 * n) * doux(d / 4.0)
        elif et in ('Rive_Haute', 'Carriere', 'Alpha'):
            if cote_montagne:
                t = (4.0 + 9.0 * n) * doux(d / 9.0) / 3.0
                h = z + 3.0 * (math.floor(t) + doux((t - math.floor(t) - 0.6) / 0.4))      # gradins
            else:
                h = z - 7.0 * doux((d - 1) / 4.0)
        elif et in ('Corniches', 'Echelle', 'Balcon', 'Niche_Chute', 'Niche_Retour'):
            h = z + (8.0 + 7.0 * n) * doux(d / 4.0) if cote_montagne else z - 11.0 * doux((d - 0.5) / 4.0)
        elif et.startswith('Ravin'):
            h = z + (6.0 + 5.0 * n) * doux(d / 5.0)
        else:
            h = z + (2.0 + 4.0 * n) * doux(d / 5.0)
        h += (bruit(x / 6.0, y / 6.0) - 0.5) * 2.5 * doux((d - 1.5) / 5.0)
        h += (m + (bruit(x / 30.0, y / 30.0) - 0.5) * 5.0 - h) * doux((d - 7) / 22.0)
        # ravin sous le pont, puits du monte-charge, couloir du cable, saut vers la niche
        k, t = seg2(x, y, PONT_B, PONT_H)
        if k < demi_pont + 1.5 and (t <= 0.1 or t >= 0.9):
            h = min(h, PONT_H[2])                                   # rien ne depasse aux deux bouts du pont
        elif k < demi_pont + 7 and 0.1 < t < 0.9:
            h = min(h, PONT_H[2] - 12.0 + 16.0 * doux((k - demi_pont - 2) / 5.0))
        if math.hypot(x - MONTE[0][0], y - MONTE[0][1]) < 3.0:
            h = min(h, MONTE[1][2] - 0.5)
        k, t = seg2(x, y, NACELLE[1], NACELLE[0])
        if k < 5.0 and 0.01 < t < 0.99:
            h = min(h, NACELLE[1][2] + (NACELLE[0][2] - NACELLE[1][2]) * t - 4.0)
        zc = pres_chute(x, y, 4.0)
        if zc is not None:
            h = min(h, zc - 0.2)
    k, t = seg2(x, y, BORD, NICHE)
    if k < 2.5 and 0.2 < t < 0.8 and c not in SOL:
        h = z_niche                                                 # marche franche : saut a sens unique
    return h


# ---------------------------------------------------------------- retrait du greybox et de l'ancien decor
for a in acteurs_:
    d = dossier(a)
    if d.startswith('Greybox') or d in ('Decor/Falaises', 'Decor/Paliers', 'Decor/Prairie'):
        eas.destroy_actor(a)
    elif d == 'Decor/Plaine' and a.get_actor_label() not in ('Terrain_Plaine', 'Chemin_F1_F2'):
        if a.get_actor_label() == 'Montagne_Gnome' or a.get_actor_location().x > Y0 * 100:
            eas.destroy_actor(a)

# l'ancienne plaine ne garde que la partie sud (C2a)
pl = PAR_NOM['Terrain_Plaine']
dm = unreal.DynamicMesh()
unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
    pl.static_mesh_component.static_mesh, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(),
    unreal.GeometryScriptMeshReadLOD())
for k in range(unreal.GeometryScript_MeshQueries.get_num_vertex_i_ds(dm)):
    res = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, k)
    p = res[0] if isinstance(res, tuple) else res
    if p.x > (Y0 - 8) * 100:
        unreal.GeometryScript_MeshEdits.set_vertex_position(dm, k, V(p.x, p.y, p.z - 3000), True)
chemin_pl = '/Game/Art/Horizon/SM_Plaine_C2bOrg'
if not EAL.does_asset_exist(chemin_pl):
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dm, chemin_pl, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    s2 = unreal.load_asset(chemin_pl)
    s2.set_material(0, pl.static_mesh_component.get_material(0))
    EAL.save_loaded_asset(s2)
pl.static_mesh_component.set_static_mesh(unreal.load_asset(chemin_pl))

# ---------------------------------------------------------------- terrain (1 m pres du jeu, 12 m au loin)
sol_mat = terrain_mi('Terrain_C2b_Org', 'Herbe', 'Pierre', (0.55, 0.55, 0.48))
MEL.set_material_instance_scalar_parameter_value(sol_mat, 'TileSol', 700.0)
EAL.save_loaded_asset(sol_mat)
roche_mat = terrain_mi('Terrain_C2b_Roc', 'Pierre', 'Pierre', (0.8, 0.75, 0.7))
XS = [X0 - 12.0 * k for k in range(24, 0, -1)] + [float(X0 + i) for i in range(NX)] + [X1 + 12.0 * k for k in range(1, 21)]
YS = [float(Y0 + j) for j in range(NY)] + [Y1 + 12.0 * k for k in range(1, 34)]
nx, ny = len(XS), len(YS)


def h_monde(x, y):
    i, j = x - X0, y - Y0
    if 0 <= i < NX and 0 <= j < NY:
        return hauteur(int(round(i)), int(round(j)))
    loin = max(X0 - x, x - X1, y - Y1, 0.0)
    bi, bj = min(max(int(round(i)), 0), NX - 1), min(max(int(round(j)), 0), NY - 1)
    k = doux(loin / 25.0)
    return hauteur(bi, bj) * (1 - k) + M(x, y) * k


H = [[h_monde(x, y) for x in XS] for y in YS]


def dans_interieur(i, j):
    x, y = XS[i] - X0, YS[j] - Y0
    v = INT.get((int(round(x)), int(round(y))))
    return v is not None and v[0] - 0.6 <= H[j][i] <= v[1] + 0.6


verts, cols, TRIS = [], [], ([], [])
for j in range(ny):
    for i in range(nx):
        verts.append(V(YS[j] * 100, XS[i] * 100, H[j][i] * 100))
        i0, i1, j0, j1 = max(0, i - 1), min(nx - 1, i + 1), max(0, j - 1), min(ny - 1, j + 1)
        pente = math.hypot((H[j][i1] - H[j][i0]) / (XS[i1] - XS[i0]), (H[j1][i] - H[j0][i]) / (YS[j1] - YS[j0]))
        cols.append(unreal.LinearColor(doux((pente - 0.6) / 0.5), 0, 0, 1))
NB_SAUTES = 0
for j in range(ny - 1):
    for i in range(nx - 1):
        if any(dans_interieur(i + a, j + b) for a, b in ((0, 0), (1, 0), (0, 1), (1, 1))):
            NB_SAUTES += 1
            continue
        a = j * nx + i
        b, c, d = a + 1, a + nx, a + nx + 1
        # roche nue en altitude, herbe en bas
        liste = TRIS[1 if H[j][i] > 34 + 8 * bruit(XS[i] / 20.0, YS[j] / 20.0) else 0]
        liste.append(unreal.IntVector(a, b, c))
        liste.append(unreal.IntVector(b, d, c))
for nom, tris, mat in (('SM_C2b_Organique_Bas', TRIS[0], sol_mat), ('SM_C2b_Organique_Haut', TRIS[1], roche_mat)):
    used = sorted({k for t in tris for k in (t.x, t.y, t.z)})
    ren = {k: n for n, k in enumerate(used)}
    sm = fabrique(nom, [verts[k] for k in used], [unreal.IntVector(ren[t.x], ren[t.y], ren[t.z]) for t in tris],
                  [cols[k] for k in used], mat)
    sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                                                             unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    EAL.save_loaded_asset(sm)
    t = poser(sm, 0, 0, 0, dossier='Terrain')
    t.static_mesh_component.set_collision_profile_name('BlockAll')
    t.static_mesh_component.set_editor_property('can_ever_affect_navigation', True)


# ---------------------------------------------------------------- barrieres invisibles
def champ_bar(i, j):
    v = sum((i + a, j + b) in Z for a, b in N8) + 2 * ((i, j) in Z)
    return 0.45 - v / 10.0


NB_BAR = 0
for j in range(NY - 1):
    for i in range(NX - 1):
        coins = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        vals = [champ_bar(*c) for c in coins]
        pts = []
        for k in range(4):
            (ai, aj), ad, (bi, bj), bd = coins[k], vals[k], coins[(k + 1) % 4], vals[(k + 1) % 4]
            if (ad < 0) != (bd < 0):
                t_ = ad / (ad - bd)
                pts.append((X0 + ai + (bi - ai) * t_, Y0 + aj + (bj - aj) * t_))
        for p, q in zip(pts[::2], pts[1::2]):
            ln = math.hypot(q[0] - p[0], q[1] - p[1])
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            cm = (int(round(mx - X0)), int(round(my - Y0)))
            if ln < 0.1 or pres_raccourci(mx, my, 0.8) or pres_chute(mx, my, 3.5) is not None or cm in SOL_INT:
                continue
            z = ZV.get(cm, 0.0)
            yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))
            a = poser(CUBE, my * 100, mx * 100, (z + 3.5) * 100, (ln + 0.25, 0.3, 9.0), yaw, None, 'Barrieres')
            c = a.static_mesh_component
            c.set_collision_profile_name('BlockAll')
            c.set_editor_property('can_ever_affect_navigation', True)
            c.set_visibility(False)
            c.set_editor_property('cast_shadow', False)
            NB_BAR += 1

# ---------------------------------------------------------------- decor
gardes = [cellule(a) for a in eas.get_all_level_actors() if 'Gameplay' in dossier(a) or dossier(a) == 'Decor/V2']


def semis(noms, n, dmin, dmax, h0, h1, veg, graine, zmax=1e9):
    random.seed(graine)
    poses = essais = 0
    while poses < n and essais < n * 80:
        essais += 1
        i, j = random.randrange(NX), random.randrange(NY)
        x, y = X0 + i, Y0 + j
        if not dmin <= DIST.get((i, j), 1e9) <= dmax or (i, j) in INT or pres_raccourci(x, y, 4):
            continue
        if ZV[(i, j)] > zmax or any(math.hypot(i - a, j - b) < 4 for a, b in gardes):
            continue
        haut = random.uniform(h0, h1)
        r = max(1, int(haut * (0.15 if veg else 0.6)))
        bas = min(hauteur(min(max(i + a * r, 0), NX - 1), min(max(j + b * r, 0), NY - 1))
                  for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        prop(random.choice(noms), y * 100, x * 100, (bas - 0.15) * 100, haut * 100, veg=veg)
        poses += 1


semis(['RocheMoyenne', 'AmasPierres'], 420, 1, 5, 0.7, 2.2, False, 1)
semis(['RocheGrosse'], 170, 3, 16, 2.5, 6, False, 2)
semis(['BuissonA', 'BuissonB', 'Fougere'], 260, 1, 9, 0.6, 1.6, True, 3, 34)
semis(['ArbreVivantA', 'ArbreVivantB'], 220, 3, 30, 5, 9, True, 4, 24)
semis(['ArbreMortA', 'ArbreMortB'], 60, 2, 20, 3, 6, True, 7)
semis(['HerbeHaute'], 260, 0, 2, 0.4, 0.8, True, 5, 34)
les.save_current_level()

# ---------------------------------------------------------------- verification
G1 = parcours(Z)
ALERTES, ACTEURS = [], []
for a in SPAWNS:
    c = cellule(a)
    d0, d1 = G0.get(c), G1.get(c)
    if (d0 is not None and d1 is None) or (d0 and d1 and d1 < 0.6 * d0 - 10) or (d0 is None and d1 is not None):
        ALERTES.append((a.get_actor_label(), d0 and int(d0), d1 and int(d1)))
world = ues.get_editor_world()
for a in eas.get_all_level_actors():
    l = a.get_actor_location()
    if 'Gameplay' in dossier(a) and Y0 < l.x / 100 < Y1 and 'Shortcut' not in a.get_class().get_name():
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world, V(l.x, l.y, l.z + 150), V(l.x, l.y, l.z - 700), 'Pawn', False, [a], unreal.DrawDebugTrace.NONE, True)
        ecart = None if hit is None else int(l.z - hit.to_tuple()[4].z)
        if ecart is None or ecart < -30 or ecart > 200:
            ACTEURS.append((a.get_actor_label(), ecart))
CABLE = []
for k in range(3, 98, 2):
    x, y, z = [NACELLE[1][n] + (NACELLE[0][n] - NACELLE[1][n]) * k / 100 for n in range(3)]
    i, j = int(round(x - X0)), int(round(y - Y0))
    if 0 <= i < NX and 0 <= j < NY and hauteur(i, j) > z - 1.0:
        CABLE.append((int(x), int(y), round(hauteur(i, j) - z, 1)))

S = 'C:/Users/nmarc/AppData/Local/Temp/claude/s/573518678698/scratchpad'
rt = unreal.RenderingLibrary.create_render_target2d(world, 900, 700, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, V(2000, 12000, 26000), rot(-38, 0))
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 70)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, 'C2b_haut.png')
cap.set_actor_location_and_rotation(V(24500, 7500, 2600), rot(8, 8), False, False)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, 'C2b_sol.png')
eas.destroy_actor(cap)
def sol_a(x, y, z):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(y * 100, x * 100, z * 100 + 250), V(y * 100, x * 100, z * 100 - 900), 'Pawn', False,
        [pont, PAR_NOM['R2_MonteCharge']], unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else round(hit.to_tuple()[4].z / 100, 1)


ux_, uy_ = (PONT_H[0] - PONT_B[0]), (PONT_H[1] - PONT_B[1])
n_ = math.hypot(ux_, uy_)
ux_, uy_ = ux_ / n_, uy_ / n_
BOUTS = {'pont_bas': [sol_a(PONT_B[0] - ux_ * d, PONT_B[1] - uy_ * d, PONT_B[2]) for d in (0.5, 1.5, 3)],
         'pont_haut': [sol_a(PONT_H[0] + ux_ * d, PONT_H[1] + uy_ * d, PONT_H[2]) for d in (0.5, 1.5, 3)],
         'pont_vide': sol_a((PONT_B[0] + PONT_H[0]) / 2, (PONT_B[1] + PONT_H[1]) / 2, PONT_B[2]),
         'monte': [[sol_a(q[0] + dx, q[1], q[2]) for dx in (-3, 3)] for q in MONTE]}
RESULT = {'bouts': BOUTS, 'sol': len(SOL), 'jouable': len(Z), 'barrieres': NB_BAR, 'quads_interieurs': NB_SAUTES,
          'alertes_parcours': ALERTES, 'acteurs_mal_poses': ACTEURS, 'cable': CABLE[:6], 'chute': len(CHUTE), 'saut': (SAUT, z_niche, round(Z.get((int(35 - X0), int(411 - Y0)), -1), 1)),
          'pont': (PONT_B, PONT_H), 'monte': MONTE, 'nacelle': NACELLE,
          'spawns_atteints': (sum(cellule(a) in G0 for a in SPAWNS), sum(cellule(a) in G1 for a in SPAWNS), len(SPAWNS))}

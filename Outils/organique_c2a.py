"""MAP-Acte1 -- C2a "organique" sur une COPIE : /Game/Maps/Test/L_C2a_Organique_v3.

Le terrain est calcule a partir du greybox actuel : memes hauteurs sous les pieds, zones elargies, sans jamais
relier deux parties aujourd'hui separees (les raccourcis gardent leur utilite). Tous les acteurs de gameplay et
l'arene souterraine de la Mante sont conserves tels quels. La carte source ne change pas.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
La copie ne doit pas deja exister (la supprimer dans un editeur fraichement ouvert avant de relancer).
x vers l'est (UE Y), y vers le nord (UE X), en metres.
"""
import heapq
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HAB = open(PROJ + 'Outils/habillage_acte1.py', encoding='utf-8').read()
exec(HAB[:HAB.index('# ---------------------------------------------------------------- cartes')])
SRC, MAP = '/Game/Maps/L_C2a_VillageExit', '/Game/Maps/Test/L_C2a_Organique_v3'

X0, X1, Y0, Y1 = -40, 170, -125, 140
NX, NY = X1 - X0 + 1, Y1 - Y0 + 1
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))

if not EAL.does_asset_exist(MAP):
    assert EAL.duplicate_asset(SRC, MAP)
    assert EAL.save_asset(MAP, False)                  # une copie non enregistree ne peut pas etre ouverte
assert les.load_level(MAP)
acteurs_ = list(eas.get_all_level_actors())
assert any(str(a.get_folder_path()) == 'Greybox/Sols' for a in acteurs_), 'copie deja transformee : la supprimer'


def dossier(a):
    return str(a.get_folder_path())


def pieces(a):
    """(centre du dessus, avant, droite, haut, demi-longueurs x y z, cylindre ?) en metres UE."""
    sm = a.static_mesh_component.static_mesh.get_name()
    s, o = a.get_actor_scale3d(), a.get_actor_location()
    f, r, u = a.get_actor_forward_vector(), a.get_actor_right_vector(), a.get_actor_up_vector()
    hz = s.z * 0.5
    top = (o.x / 100 + u.x * hz, o.y / 100 + u.y * hz, o.z / 100 + u.z * hz)
    return top, (f.x, f.y, f.z), (r.x, r.y, r.z), (u.x, u.y, u.z), (s.x * 0.5, s.y * 0.5, hz), sm == 'Cylinder'


def cellules(a, marge):
    """cellules (i, j) sous l'emprise de la piece, avec la hauteur de son dessus."""
    top, f, r, u, (ax, ay, az), cyl = pieces(a)
    o, e = a.get_actor_bounds(False)
    for j in range(max(0, int((o.x - e.x) / 100 - Y0) - 1), min(NY, int((o.x + e.x) / 100 - Y0) + 2)):
        for i in range(max(0, int((o.y - e.y) / 100 - X0) - 1), min(NX, int((o.y + e.y) / 100 - X0) + 2)):
            dx, dy = (Y0 + j) - top[0], (X0 + i) - top[1]
            z = top[2] - (u[0] * dx + u[1] * dy) / max(u[2], 0.2)
            dz = z - top[2]
            a_, b_ = dx * f[0] + dy * f[1] + dz * f[2], dx * r[0] + dy * r[1] + dz * r[2]
            if (math.hypot(a_, b_) <= ax + marge) if cyl else (abs(a_) <= ax + marge and abs(b_) <= ay + marge):
                yield i, j, z


# ---------------------------------------------------------------- sol et murs actuels
SOL = {}
for a in acteurs_:
    if dossier(a) in ('Greybox/Sols', 'Greybox/Salles', 'Greybox/Rampes'):
        for i, j, z in cellules(a, 0.3):
            if z > SOL.get((i, j), -1e9):
                SOL[(i, j)] = z
effondrement = [a for a in acteurs_ if a.get_actor_label() == 'F2_Effondrement'][0]
o, e = effondrement.get_actor_bounds(False)
TROU = ((o.y - e.y) / 100, (o.y + e.y) / 100, (o.x - e.x) / 100, (o.x + e.x) / 100)


def dans_trou(x, y, m=0.0):
    return TROU[0] - m < x < TROU[1] + m and TROU[2] - m < y < TROU[3] + m


MURS = set()
for a in acteurs_:
    if dossier(a) in ('Greybox/Murs', 'Greybox/BarrieresInvisibles', 'Greybox/BarrieresPlaine'):
        o_, e_ = a.get_actor_bounds(False)
        bas, haut = (o_.z - e_.z) / 100, (o_.z + e_.z) / 100
        for i, j, _ in cellules(a, 0.3):
            if (i, j) in SOL and bas < SOL[(i, j)] + 1.2 < haut and not dans_trou(X0 + i, Y0 + j, 1.0):
                MURS.add((i, j))
for c in MURS:
    del SOL[c]

portes = [a for a in acteurs_ if dossier(a) == 'Gameplay' and 'Shortcut' in a.get_class().get_name()]
PORTES, CENTRES = set(), []
for a in portes:
    o_, e_ = a.get_actor_bounds(False)
    CENTRES.append((o_.y / 100, o_.x / 100))
    for j in range(int((o_.x - e_.x) / 100 - Y0), int((o_.x + e_.x) / 100 - Y0) + 2):
        for i in range(int((o_.y - e_.y) / 100 - X0), int((o_.y + e_.y) / 100 - X0) + 2):
            PORTES.add((i, j))


def cellule(a):
    l = a.get_actor_location()
    return int(round(l.y / 100 - X0)), int(round(l.x / 100 - Y0))


depart = cellule([a for a in acteurs_ if a.get_class().get_name() == 'PlayerStart'][0])
SPAWNS = [a for a in acteurs_ if a.get_class().get_name() in ('BP_EnemySpawnPoint_C', 'BP_Enemy_GrandLapyn_C')]


def parcours(zones):
    """distance depuis le depart (portes fermees) sur les cellules praticables ; denivele > 1,5 m infranchissable."""
    g = {depart: 0.0}
    tas = [(0.0, depart)]
    while tas:
        d, c = heapq.heappop(tas)
        if d > g[c]:
            continue
        for dx, dy in N8:
            n = (c[0] + dx, c[1] + dy)
            if n not in zones or n in PORTES or abs(zones[n] - zones[c]) > 1.5:
                continue
            nd = d + math.hypot(dx, dy)
            if nd < g.get(n, 1e18):
                g[n] = nd
                heapq.heappush(tas, (nd, n))
    return g


G0 = parcours(SOL)
# parties non atteintes portes fermees : un numero de composante tres eloigne
G = dict(G0)
numero = 1
for c in SOL:
    if c in G:
        continue
    pile = [c]
    G[c] = 1e5 * numero
    while pile:
        p = pile.pop()
        for dx, dy in N8:
            n = (p[0] + dx, p[1] + dy)
            if n in SOL and n not in G and abs(SOL[n] - SOL[p]) <= 1.5:
                G[n] = 1e5 * numero
                pile.append(n)
    numero += 1

# ---------------------------------------------------------------- elargissement
foyers = [(X0 + i, Y0 + j) for i, j in map(cellule, SPAWNS)]


def largeur(c):
    x, y = X0 + c[0], Y0 + c[1]
    if any(math.hypot(x - a, y - b) < 9 for a, b in CENTRES) or dans_trou(x, y, 6):
        return 0.0
    w = 1.0 + 9.0 * bruit(x / 11.0, y / 11.0) ** 1.5
    if foyers:
        w += 7.0 * doux((16 - min(math.hypot(x - a, y - b) for a, b in foyers)) / 9.0)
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
        if nd > largeur(n):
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
# lisser les hauteurs de la partie ajoutee
for _ in range(4):
    nz = {}
    for c in Z:
        if c in SOL:
            continue
        v = [Z[(c[0] + a, c[1] + b)] for a, b in N8 if (c[0] + a, c[1] + b) in Z]
        nz[c] = sum(v + [Z[c]]) / (len(v) + 1)
    Z.update(nz)

# hors zone jouable : distance au bord et hauteur du sol voisin
DIST, ZV = {c: 0.0 for c in Z}, dict(Z)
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
            DIST[n], ZV[n] = nd, Z[src]
            heapq.heappush(tas, (nd, n, src))


def hauteur(i, j):
    c = (i, j)
    x, y = X0 + i, Y0 + j
    if c in Z:
        return Z[c] + (0.0 if c in SOL else (bruit(x / 9.0, y / 9.0) - 0.5) * 0.3)
    d, z = DIST[c], ZV[c]
    paroi = 2.0 + 5.0 * bruit(x / 27.0, y / 27.0)
    h = z + paroi * doux(d / 5.0) + (bruit(x / 6.0, y / 6.0) - 0.5) * 2.0 * doux((d - 2) / 6.0)
    fond = z + (2.0 - z) * doux((d - 6) / 20.0)               # le lointain ne garde pas les marches du sol voisin
    pays = fond + 3.0 + (bruit(x / 45.0, y / 45.0) - 0.4) * 14.0
    return h + (pays - h) * doux((d - 9) / 25.0)


# ---------------------------------------------------------------- retrait du greybox et de l'ancien decor
for a in acteurs_:
    d = dossier(a)
    if d.startswith('Greybox') or d == 'Decor/Bordure' or a.get_class().get_name() in ('PCGVolume', 'PCGWorldActor'):
        eas.destroy_actor(a)
    elif d == 'Decor/Plaine':
        m = a.static_mesh_component.static_mesh
        if not (m and m.get_name() == 'SM_Montagne_Gnome'):
            eas.destroy_actor(a)

# ---------------------------------------------------------------- terrain (1 m pres du jeu, 14 m au loin)
sol_mat = terrain_mi('Terrain_C2a_Org', 'Herbe', 'Pierre', (0.45, 0.5, 0.42))
MEL.set_material_instance_scalar_parameter_value(sol_mat, 'TileSol', 700.0)
EAL.save_loaded_asset(sol_mat)
XS = [X0 - 14.0 * k for k in range(10, 0, -1)] + [float(X0 + i) for i in range(NX)] + [X1 + 14.0 * k for k in range(1, 11)]
YS = [Y0 - 14.0 * k for k in range(8, 0, -1)] + [float(Y0 + j) for j in range(NY)] + [Y1 + 14.0 * k for k in range(1, 9)]
nx, ny = len(XS), len(YS)


def h_monde(x, y):
    i, j = min(max(int(round(x - X0)), 0), NX - 1), min(max(int(round(y - Y0)), 0), NY - 1)
    h = hauteur(i, j)
    loin = max(X0 - x, x - X1, Y0 - y, y - Y1, 0.0)
    return h + (bruit(x / 60.0, y / 60.0) - 0.45) * 30.0 * doux(loin / 40.0)


H = [[h_monde(x, y) for x in XS] for y in YS]
verts, tris, cols = [], [], []
for j in range(ny):
    for i in range(nx):
        verts.append(V(YS[j] * 100, XS[i] * 100, H[j][i] * 100))
        i0, i1, j0, j1 = max(0, i - 1), min(nx - 1, i + 1), max(0, j - 1), min(ny - 1, j + 1)
        pente = math.hypot((H[j][i1] - H[j][i0]) / (XS[i1] - XS[i0]), (H[j1][i] - H[j0][i]) / (YS[j1] - YS[j0]))
        cols.append(unreal.LinearColor(doux((pente - 0.6) / 0.5), 0, 0, 1))
for j in range(ny - 1):
    for i in range(nx - 1):
        a = j * nx + i
        b, c, d = a + 1, a + nx, a + nx + 1
        tris.append(unreal.IntVector(a, b, c))
        tris.append(unreal.IntVector(b, d, c))
sm = fabrique('SM_C2a_Organique', verts, tris, cols, sol_mat)
sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                                                         unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
EAL.save_loaded_asset(sm)
t = poser(sm, 0, 0, 0, dossier='Terrain')
t.static_mesh_component.set_collision_profile_name('BlockAll')
t.static_mesh_component.set_editor_property('can_ever_affect_navigation', True)

# ---------------------------------------------------------------- barrieres invisibles sur le nouveau contour


def champ_bar(i, j):
    """< 0 dans la zone jouable (moyenne 3x3 pour un contour adouci)."""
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
            if ln < 0.1 or dans_trou(mx, my, 1.0):
                continue
            z = ZV.get((int(round(mx - X0)), int(round(my - Y0))), 0.0)
            yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))
            a = poser(CUBE, my * 100, mx * 100, (z + 3.5) * 100, (ln + 0.25, 0.3, 9.0), yaw, None, 'Barrieres')
            c = a.static_mesh_component
            c.set_collision_profile_name('BlockAll')
            c.set_editor_property('can_ever_affect_navigation', True)
            c.set_visibility(False)
            c.set_editor_property('cast_shadow', False)
            NB_BAR += 1

# ---------------------------------------------------------------- decor
gardes = [cellule(a) for a in eas.get_all_level_actors() if dossier(a) == 'Gameplay' or a.get_class().get_name() == 'PlayerStart']


def semis(noms, n, dmin, dmax, h0, h1, veg, graine):
    random.seed(graine)
    poses = essais = 0
    while poses < n and essais < n * 80:
        essais += 1
        i, j = random.randrange(NX), random.randrange(NY)
        if not dmin <= DIST.get((i, j), 1e9) <= dmax or dans_trou(X0 + i, Y0 + j, 3):
            continue
        if any(math.hypot(i - a, j - b) < 4 for a, b in gardes):
            continue
        haut = random.uniform(h0, h1)
        r = max(1, int(haut * (0.15 if veg else 0.6)))
        bas = min(hauteur(min(max(i + a * r, 0), NX - 1), min(max(j + b * r, 0), NY - 1))
                  for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        prop(random.choice(noms), (Y0 + j) * 100, (X0 + i) * 100, (bas - 0.15) * 100, haut * 100, veg=veg)
        poses += 1


semis(['RocheMousse', 'RocheMoyenne'], 260, 1.5, 5, 0.8, 2.6, False, 1)
semis(['RocheGrosse'], 70, 4, 14, 2.5, 5.5, False, 2)
semis(['BuissonA', 'BuissonB', 'Fougere'], 420, 1, 9, 0.7, 1.8, True, 3)
semis(['ArbreVivantA', 'ArbreVivantB'], 260, 3, 30, 5, 10, True, 4)
semis(['HerbeHaute'], 450, 0, 3, 0.4, 0.8, True, 5)
semis(['Fleurs'], 160, 0, 0, 0.25, 0.45, True, 6)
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
    if dossier(a).startswith('Gameplay'):
        l = a.get_actor_location()
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world, V(l.x, l.y, l.z + 150), V(l.x, l.y, l.z - 600), 'Pawn', False, [a], unreal.DrawDebugTrace.NONE, True)
        ecart = None if hit is None else int(l.z - hit.to_tuple()[4].z)
        if ecart is None or ecart < -30 or ecart > 450:
            ACTEURS.append((a.get_actor_label(), ecart))

S = 'C:/Users/nmarc/AppData/Local/Temp/claude/s/573518678698/scratchpad'
rt = unreal.RenderingLibrary.create_render_target2d(world, 900, 700, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, V(-22000, 6000, 17000), rot(-48, 0))
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 70)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, 'C2a_haut.png')
cap.set_actor_location_and_rotation(V(-7000, 1600, hauteur(16 - X0, -70 - Y0) * 100 + 450), rot(-6, 75), False, False)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, 'C2a_sol.png')
eas.destroy_actor(cap)
teinte_lue = MEL.get_material_instance_vector_parameter_value(sol_mat, 'Tint')
PLATE = {'acces': G1.get(cellule(effondrement)), 'hauteurs': sorted({round(Z.get((i + a, j + b), -99), 1)
         for i, j in [cellule(effondrement)] for a in range(-5, 6) for b in range(-5, 6)})}
RESULT = {'plateforme': PLATE, 'teinte': (round(teinte_lue.r, 2), round(teinte_lue.g, 2)), 'sol': len(SOL), 'jouable': len(Z), 'barrieres': NB_BAR, 'alertes_parcours': ALERTES,
          'acteurs_mal_poses': ACTEURS, 'spawns_atteints': (sum(cellule(a) in G0 for a in SPAWNS),
                                                            sum(cellule(a) in G1 for a in SPAWNS), len(SPAWNS))}

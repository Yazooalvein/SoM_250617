"""MAP-Acte1 -- greybox simple des cartes apres le Jewel (Docs/Architecture/Acte1_Sortie_Plan.md).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal, 'CARTES': ['C3']})
(Re)cree /Game/Maps/Test/L_<carte>_Greybox de zero, puis la verifie (sol, obstacles, pentes).
Coordonnees = plan : x vers l'est, y vers le nord, z = hauteur, en metres (UE : X = nord, Y = est).
Ennemis : doublures existantes, poses au niveau 1 (le niveau vise est ecrit sur le repere).
"""
import math
import random
import unreal

CARTES = globals().get('CARTES', ['C3', 'C4a', 'C4b', 'C5'])
OUTILS = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Outils/'
C2B = open(OUTILS + 'greybox_c2b.py', encoding='utf-8').read()
VIL = open(OUTILS + 'greybox_village.py', encoding='utf-8').read()
BARRE = '# ---------------------------------------------------------------- '


def bloc(src, debut, fin):
    i = src.index(debut) if debut else 0
    return src[i:src.index(fin, i)]


exec(bloc(C2B, None, BARRE + 'trace des chemins'))
exec(bloc(C2B, BARRE + 'outils de geometrie', BARRE + 'raccourcis (definis'))
exec(bloc(C2B, 'def bp(', 'def ramp('))
assert not les.is_in_play_in_editor()
SPHERE = unreal.load_asset('/Engine/BasicShapes/Sphere')
CONE = unreal.load_asset('/Engine/BasicShapes/Cone')

# ---------------------------------------------------------------- materiaux de greybox
GB = '/Game/Maps/Test/GB_Materials'
MEL = unreal.MaterialEditingLibrary
OUTIL_AT = unreal.AssetToolsHelpers.get_asset_tools()


def maitre():
    m = unreal.load_asset(GB + '/M_GB') if EAL.does_asset_exist(GB + '/M_GB') else None
    if m:
        return m
    m = OUTIL_AT.create_asset('M_GB', GB, unreal.Material, unreal.MaterialFactoryNew())
    col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    col.set_editor_property('parameter_name', 'Couleur')
    MEL.connect_material_property(col, '', unreal.MaterialProperty.MP_BASE_COLOR)
    emi = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 250)
    emi.set_editor_property('parameter_name', 'Emissif')
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
    MEL.connect_material_expressions(col, '', mul, 'A')
    MEL.connect_material_expressions(emi, '', mul, 'B')
    MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    rg = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 100)
    rg.set_editor_property('r', 0.95)
    MEL.connect_material_property(rg, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def couleur(nom, r, g, b, emissif=0.0):
    p = GB + '/MI_GB_' + nom
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
    mi = OUTIL_AT.create_asset('MI_GB_' + nom, GB, unreal.MaterialInstanceConstant,
                               unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, maitre())
    MEL.set_material_instance_vector_parameter_value(mi, 'Couleur', unreal.LinearColor(r, g, b, 1))
    MEL.set_material_instance_scalar_parameter_value(mi, 'Emissif', emissif)
    EAL.save_loaded_asset(mi)
    return mi


CENDRE = couleur('Cendre', 0.09, 0.08, 0.075)
BASALTE = couleur('Basalte', 0.03, 0.025, 0.025)
LAVE = couleur('Lave', 1.0, 0.18, 0.01, 3.0)
MER = couleur('Mer', 0.01, 0.09, 0.16)
SABLE = couleur('Sable', 0.55, 0.38, 0.16)
OCRE = couleur('Ocre', 0.36, 0.16, 0.05)
ADOBE = couleur('Adobe', 0.42, 0.22, 0.1)
BOIS = couleur('Bois', 0.12, 0.06, 0.02)
IMPERIAL = couleur('Imperial', 0.08, 0.07, 0.12)
ZONE_MOB = couleur('ZoneMob', 0.5, 0.01, 0.01, 0.15)
CHEMIN = couleur('Chemin', 0.2, 0.12, 0.05)
MANA_T = couleur('ManaTronc', 0.07, 0.05, 0.04)
MANA_F = couleur('ManaFeuilles', 0.05, 0.11, 0.07)


# ---------------------------------------------------------------- outils
def L(x, y, z=0.0):
    return (y * 100.0, x * 100.0, z * 100.0)


PATHS, HOLES, SPAWNS = [], [], []
C = {}          # carte courante : sx, sy (echelle du plan), sol, mur, base


def P2(x, y, z=0.0):
    return L(x * C['sx'], y * C['sy'], z)


def chemin(nom, largeur, pts, mur=None):
    """pts : (x, y, z) ou (x, y, z, rayon de salle en m)."""
    PATHS.append({'name': nom, 'width': largeur * 100.0, 'mur': mur,
                  'nodes': [(P2(*p[:3]), p[3] * 100.0 if len(p) > 3 else largeur * 50.0) for p in pts]})


def mur(a, b, haut, barriere=True):
    """paroi visible de la base jusqu'a haut (m) au-dessus du sol, barriere invisible jusqu'a 8 m."""
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    if h < 20:
        return
    n = max(1, int(math.ceil(h / 250.0)))
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    pitch = math.degrees(math.atan2(b[2] - a[2], h))
    ln = math.sqrt(h * h + (b[2] - a[2]) ** 2) / n + 20
    for i in range(n):
        t = (i + 0.5) / n
        p = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
        if blocked(p):
            continue
        bas, top = C['base'], p[2] + haut * 100.0
        mesh('Murs', CUBE, (p[0], p[1], (bas + top) / 2), (ln / 100, 0.6, (top - bas) / 100), rot(0, yaw), C['mur'])
        if barriere and haut < 8:
            mesh('Barrieres', CUBE, (p[0], p[1], (top + p[2] + 800) / 2), (ln / 100, 0.2, (p[2] + 800 - top) / 100),
                 rot(0, yaw), hidden=True)


def anneau(n, r):
    k = max(12, int(2 * math.pi * r / 220))
    pts = [(n[0] + (r + 30) * math.cos(2 * math.pi * i / k), n[1] + (r + 30) * math.sin(2 * math.pi * i / k), n[2])
           for i in range(k + 1)]
    return zip(pts, pts[1:])


def batir():
    """sol + parois des chemins en couloir (mur != None) ; sinon simple trace au sol (terrain ouvert)."""
    for pa in PATHS:
        w, m = pa['width'], C['sol']
        if pa['mur'] is None:
            for (a, _), (b, _r) in zip(pa['nodes'], pa['nodes'][1:]):
                d = math.hypot(b[0] - a[0], b[1] - a[1])
                mesh('Traces', CUBE, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - 3), (d / 100, 1.5, 0.1),
                     rot(0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), CHEMIN, collide=False)
            continue
        for n, r in pa['nodes']:
            mesh('Sols/' + pa['name'], CYL, (n[0], n[1], n[2] - 50), (r / 50, r / 50, 1.0), material=m)
        for (a, b, ux, uy), seg in zip(trimmed(pa), zip(pa['nodes'], pa['nodes'][1:])):
            h = math.hypot(b[0] - a[0], b[1] - a[1])
            pitch = math.atan2(b[2] - a[2], h)
            C.setdefault('pentes', {})[pa['name']] = max(C.get('pentes', {}).get(pa['name'], 0),
                                                        round(abs(math.degrees(pitch)), 1))
            ln = math.hypot(h, b[2] - a[2]) + 40
            yaw = math.degrees(math.atan2(uy, ux))
            c = ((a[0] + b[0]) / 2 + ux * math.sin(pitch) * 50, (a[1] + b[1]) / 2 + uy * math.sin(pitch) * 50,
                 (a[2] + b[2]) / 2 - math.cos(pitch) * 50 - 1)
            mesh('Sols/' + pa['name'], CUBE, c, (ln / 100, w / 100, 1.0), rot(math.degrees(pitch), yaw), m)
            for (n, r), e in zip(seg, (a, b)):
                d = math.hypot(e[0] - n[0], e[1] - n[1])
                if d > 5:
                    mesh('Sols/' + pa['name'], CUBE, ((n[0] + e[0]) / 2, (n[1] + e[1]) / 2, n[2] - 51.5),
                         ((d + 30) / 100, w / 100, 1.0), rot(0, yaw), m)
            for side in (-1, 1):
                off = side * (w / 2.0 + 30)
                mur((a[0] - uy * off, a[1] + ux * off, a[2]), (b[0] - uy * off, b[1] + ux * off, b[2]), pa['mur'])
        for n, r in pa['nodes']:
            for a, b in anneau(n, r):
                mur(a, b, pa['mur'])


def bloc_m(dossier, x, y, z, lx, ly, h, m, yaw=0.0, collide=True):
    """boite posee a la hauteur z : lx (est-ouest), ly (nord-sud), h, en metres."""
    p = P2(x, y, z)
    return mesh(dossier, CUBE, (p[0], p[1], p[2] + h * 50), (ly, lx, h), rot(0, yaw), m, collide=collide)


def plan_m(dossier, x0, y0, x1, y1, z, m, collide=True):
    """dalle de 1 m dont le dessus est a z (coordonnees plan)."""
    a, b = P2(x0, y0, z), P2(x1, y1, z)
    return mesh(dossier, CUBE, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] - 50),
                (abs(b[0] - a[0]) / 100, abs(b[1] - a[1]) / 100, 1.0), material=m, collide=collide)


def cloture(pts, haut, m, barriere=True):
    """paroi le long d'un trace (coordonnees plan), ouverte la ou un chemin passe."""
    garde = C['mur']
    C['mur'] = m
    for a, b in zip(pts, pts[1:]):
        mur(P2(*a), P2(*b), haut, barriere)
    C['mur'] = garde


def repere(titre, x, y, z, taille=200.0, haut=5.0):
    p = P2(x, y, z + haut)
    text(titre, p, taille)


def mobs(x, y, z, liste, niveau, note=''):
    """liste de doublures, disposees en cercle de 5 m ; disque rouge = zone de combat."""
    p = P2(x, y, z)
    mesh('ZonesMob', CYL, (p[0], p[1], p[2] - 2), (16, 16, 0.08), material=ZONE_MOB, collide=False)
    for i, nom in enumerate(liste):
        a = 2 * math.pi * i / len(liste) + 0.6
        sp = bp('/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint',
                (p[0] + 500 * math.cos(a), p[1] + 500 * math.sin(a), p[2] + 120),
                'Spawn_%s_%02d' % (nom, len(SPAWNS)), 'Gameplay/Mobs', rot(0, 180))
        sp.set_editor_property('EnemyClass',
                               EAL.load_blueprint_class('/Game/Characters/Enemies/Blueprints/BP_Enemy_' + nom))
        sp.set_editor_property('EnemyLevel', 1)
        SPAWNS.append(sp)
    text('Niv %d %s' % (niveau, note), (p[0], p[1], p[2] + 300), 130)


def fontaine(carte, x, y, z, dx=5.0, dy=0.0):
    p = P2(x, y, z)
    fo = bp('/Game/Systems/Save/BP_Fountain_Actor', (p[0] + dy * 100, p[1] + dx * 100, p[2]), 'F_' + carte,
            'Gameplay')
    for c in fo.get_components_by_class(unreal.ActorComponent):
        if 'FountainComponent' in c.get_class().get_name():
            c.set_editor_property('FountainID', 'Fountain_%s_Greybox' % carte)


def porte(nom, a, b, t, largeur, ouvre_vers_b=True):
    """porte a barre sur le segment plan a -> b (fraction t) ; s'ouvre depuis le cote b (ou a)."""
    pa, pb = P2(*a), P2(*b)
    p = tuple(pa[k] + (pb[k] - pa[k]) * t for k in range(3))
    s = 1 if ouvre_vers_b else -1
    yaw = math.degrees(math.atan2(s * (pb[1] - pa[1]), s * (pb[0] - pa[0])))
    shortcut(nom, 'Shortcut_%s' % nom, (p[0], p[1], p[2] - 40), yaw, (40, largeur * 100 + 60, 450), (0, 0, 225),
             0.0, 480, (0, 0, 0), 0.0, 'Ouvrir', keep=False)
    text(nom, (p[0], p[1], p[2] + 600), 120)


def arbre_mana(x, y):
    """silhouette lointaine et abimee : tronc, branches nues, restes de feuillage (hauteur ~600 m)."""
    p = L(x, y, 0)

    def piece(m, dx, dy, z, sx, sy, sz, pitch=0.0, roll_yaw=0.0, mat_=MANA_T):
        a = mesh('Horizon', m, (p[0] + dy * 100, p[1] + dx * 100, z * 100), (sx, sy, sz), rot(pitch, roll_yaw),
                 mat_, collide=False)
        a.static_mesh_component.set_editor_property('cast_shadow', False)

    piece(CYL, 0, 0, 190, 90, 90, 380)
    for dx, z, ang in ((-90, 400, 40), (95, 430, -38), (-45, 500, 20), (30, 520, -12)):
        piece(CYL, dx, 0, z, 30, 30, 230, ang, 90)
    for dx, z, s in ((-180, 500, 150), (175, 520, 120), (-70, 600, 130), (60, 610, 90)):
        piece(SPHERE, dx, 0, z, s * 1.4, s, s * 0.6, mat_=MANA_F)


def ciel(brume, teinte, soleil=(-42, 35)):
    sun = spawn(unreal.DirectionalLight, (0, 0, 9000), rot(*soleil))
    sun.light_component.set_editor_property('intensity', 3.0)
    sun.set_folder_path('Ciel')
    sl = spawn(unreal.SkyLight, (0, 0, 9000))
    sl.light_component.set_editor_property('real_time_capture', True)
    sl.set_folder_path('Ciel')
    spawn(unreal.SkyAtmosphere, (0, 0, 0)).set_folder_path('Ciel')
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, 0))
    c = fog.component
    c.set_editor_property('fog_density', brume)
    c.set_editor_property('fog_height_falloff', 0.02)
    c.set_editor_property('fog_max_opacity', 0.92)
    c.set_editor_property('start_distance', 3000.0)
    c.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(*teinte))
    fog.set_folder_path('Ciel')


def depart(x, y, z, vers):
    a, b = P2(x, y, z), P2(*vers)
    ps = spawn(unreal.PlayerStart, (a[0], a[1], a[2] + 120),
               rot(0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
    ps.set_folder_path('Gameplay')


def bords(x1, y1):
    """barriere invisible autour d'une carte ouverte."""
    pts = [(0, 0, 0), (x1, 0, 0), (x1, y1, 0), (0, y1, 0), (0, 0, 0)]
    for a, b in zip(pts, pts[1:]):
        pa, pb = P2(*a), P2(*b)
        d = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        mesh('Barrieres', CUBE, ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, 600), (d / 100, 0.5, 14),
             rot(0, math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))), hidden=True)


# ---------------------------------------------------------------- cartes
def c3():
    C.update(sx=1.0, sy=1.0, sol=CENDRE, mur=BASALTE, base=-200.0, taille=(600, 550))
    n1, n2, n3 = (430, 45, 30, 12), (350, 115, 20, 14), (260, 190, 12, 16)
    n4, n5, j, n8 = (110, 280, 0, 14), (240, 395, 14, 16), (360, 430, 20, 8), (300, 510, 30, 12)
    chemin('Principal', 7, [n1, n2, n3, (170, 215, 8), n4, (130, 370, 4), n5, j, n8, (290, 545, 30, 8)], 2.5)
    chemin('Grotte', 5, [n2, (450, 190, 20, 10)], 4)
    chemin('Porte_Volcan', 8, [j, (465, 410, 24, 14)], 5)
    chemin('R1_Pont', 4, [n3, (255, 300, 14), n5], 1.2)
    chemin('R2', 4, [n5, (255, 465, 23), n8], 1.5)
    batir()
    plan_m('Fond', 90, -20, 620, 570, -2, BASALTE)
    plan_m('Mer', -700, -200, 90, 900, -1.5, MER, False)
    plan_m('Lave', 180, 286, 560, 312, 4, LAVE, False)
    porte('C3_R1_PontBasalte', (260, 190, 12), (255, 300, 14), 0.35, 4)
    porte('C3_R2', (255, 465, 23), (300, 510, 30), 0.6, 4)
    bloc_m('PorteVolcan', 478, 410, 24, 3, 16, 14, IMPERIAL)
    repere('Porte du domaine du volcan (fermee)', 468, 410, 24, haut=8)
    a = mesh('Horizon', CONE, L(1100, 750, 150), (900, 900, 450), material=BASALTE, collide=False)
    mesh('Horizon', SPHERE, L(1100, 750, 372), (70, 70, 40), material=LAVE, collide=False)
    for x, y, z, t in ((430, 45, 30, '1 Balcon'), (350, 115, 20, '2 Pente de cendre (F)'), (260, 190, 12, '3 Foret brulee'),
                       (110, 280, 0, '4 Littoral'), (240, 395, 14, '5 Refuge'), (450, 190, 20, '6 Grotte'),
                       (300, 510, 30, '8 Corniche')):
        repere(t, x, y, z)
    fontaine('C3', 350, 115, 20, dx=8)
    mobs(300, 152, 16, ['Blob', 'Blob'], 14, '(chauves-souris)')
    mobs(260, 190, 12, ['Loup', 'Loup', 'Taupe'], 15, '(lezard de braise)')
    mobs(110, 280, 0, ['Blob', 'Blob', 'Loup'], 15, '(blob de lave)')
    mobs(360, 430, 20, ['Loup', 'Loup'], 16, '(lezard)')
    mobs(450, 190, 20, ['Taupe', 'Taupe'], 16, '(facultatif)')
    mobs(300, 510, 30, ['Loup', 'Blob', 'Blob'], 17)
    for i in range(28):          # troncs brules
        x, y = 260 + random.uniform(-14, 14), 190 + random.uniform(-14, 14)
        q = P2(x, y, 12)
        if all(seg_dist(q, a[0], b[0])[0] > 600 for pa in PATHS for a, b in zip(pa['nodes'], pa['nodes'][1:])):
            bloc_m('Decor', x, y, 12, 0.5, 0.5, random.uniform(3, 7), BOIS, random.uniform(0, 90))
    depart(432, 38, 30, (350, 115, 20))
    ciel(0.035, (0.35, 0.2, 0.12, 1))


def c4a():
    C.update(sx=1.0, sy=1.0, sol=OCRE, mur=ADOBE, base=-200.0, taille=(500, 450))
    n2, n3, n5, n7 = (260, 120, 12, 14), (375, 240, 34, 14), (265, 325, 24, 18), (240, 405, 40, 14)
    chemin('Entree', 6, [(350, 25, 34, 8), (320, 65, 28), n2], 10)
    chemin('Voie_Haute', 6, [n2, (330, 150, 20), n3, (335, 300, 30), n5], 3)
    chemin('Voie_Basse', 5, [n2, (175, 165, 5), (150, 240, 0, 14), (185, 300, 10), n5], 14)
    chemin('Sortie', 6, [n5, n7, (230, 446, 40, 8)], 5)
    chemin('Scorpion', 5, [n3, (420, 325, 38, 16)], 6)
    chemin('R1', 4, [n2, (262, 215, 16), n5], 5)
    batir()
    plan_m('Fond', -20, -20, 520, 470, -2, OCRE)
    porte('C4a_R1', (260, 120, 12), (262, 215, 16), 0.25, 4)
    for x, y, z, t in ((320, 65, 28, '1 Descente'), (260, 120, 12, '2 Abri (F)'), (375, 240, 34, '3 Voie haute'),
                       (150, 240, 0, '4 Voie basse'), (265, 325, 24, '5 Oasis seche'), (420, 325, 38, '6 Nid'),
                       (240, 405, 40, '7 Belvedere : Arbre Mana')):
        repere(t, x, y, z)
    for dx in (-1, 1):           # arches naturelles sur la voie haute
        bloc_m('Arches', 362 + dx * 6, 215, 27, 2, 2, 9, ADOBE)
    bloc_m('Arches', 362, 215, 36, 16, 3, 2.5, ADOBE)
    fontaine('C4a', 260, 120, 12, dx=7)
    mobs(330, 150, 20, ['Loup', 'Loup'], 17, '(loups maigres)')
    mobs(375, 240, 34, ['Loup', 'Loup', 'Loup'], 18, '(loups maigres)')
    mobs(150, 240, 0, ['Taupe', 'Taupe', 'Sporgnon'], 18, '(scorpions)')
    mobs(265, 325, 24, ['Loup', 'Taupe'], 18)
    mobs(420, 325, 38, ['Sporgnon', 'Sporgnon'], 19, '(scorpion geant)')
    arbre_mana(120, 2100)
    depart(347, 29, 34, (320, 65, 28))
    ciel(0.025, (0.45, 0.3, 0.16, 1))


def c4b():
    C.update(sx=550 / 700.0, sy=400 / 450.0, sol=SABLE, mur=IMPERIAL, base=-100.0, taille=(550, 400))
    chemin('Principal', 8, [(610, 25, 0), (540, 100, 0), (440, 145, 0), (350, 225, 0), (262, 295, 0), (195, 340, 0),
                            (90, 402, 0), (60, 420, 0)])
    chemin('Puits', 8, [(440, 145, 0), (300, 120, 0), (240, 190, 0), (350, 225, 0)])
    chemin('Ruines', 8, [(350, 225, 0), (470, 310, 0), (580, 300, 0)])
    chemin('R1', 6, [(350, 225, 0), (300, 325, 0), (225, 342, 0)])
    batir()
    plan_m('Fond', 40, -10, 710, 460, 0, SABLE)
    plan_m('Mer', -700, -200, 40, 700, -0.6, MER, False)
    cloture([(40, 0, 0), (40, 450, 0)], 1.0, SABLE)
    bords(700, 450)
    # dunes (cones franchissables) : masquent les vues entre les reperes
    for x, y, lx, ly, h in ((260, 70, 110, 45, 7), (480, 60, 70, 50, 6), (560, 190, 130, 60, 9), (660, 110, 80, 70, 7),
                            (150, 160, 90, 70, 8), (450, 380, 140, 60, 9), (620, 400, 110, 80, 8), (330, 410, 100, 45, 6),
                            (130, 270, 60, 50, 5), (390, 120, 40, 25, 3)):
        p = P2(x, y, 0)
        mesh('Dunes', CONE, (p[0], p[1], h * 50), (ly, lx, h), material=SABLE)
    cloture([(150, 265, 0), (285, 265, 0), (285, 385, 0), (150, 385, 0), (150, 265, 0)], 4.5, IMPERIAL)
    for x, y in ((150, 265), (285, 265), (285, 385), (150, 385)):
        bloc_m('Tours', x, y, 0, 6, 6, 11, IMPERIAL)
    bloc_m('PortePrincipale', 240, 263, 0, 12, 2, 7, BOIS)
    porte('C4b_R1', (300, 325, 0), (225, 342, 0), 0.2, 8)
    for x, y in ((540, 115), (445, 165), (325, 240), (250, 320)):      # mats de repere
        bloc_m('Mats', x + 8, y, 0, 0.6, 0.6, 18, BOIS)
    for x, y, yaw in ((452, 150, 20), (432, 133, -35), (448, 130, 70)):
        bloc_m('Caravane', x, y, 0, 5, 2.5, 2.2, BOIS, yaw)
    for x, y, h in ((565, 320, 9), (600, 310, 5), (575, 285, 3), (605, 285, 12)):
        bloc_m('Ruines', x, y, 0, 6, 3, h, ADOBE)
    for x, y, t in ((540, 100, '1 Dunes'), (440, 145, '2 Caravane (F)'), (350, 225, '3 Oasis'), (240, 190, '4 Puits'),
                    (580, 300, '5 Ruines'), (262, 295, '6 Breche'), (195, 345, '7 Capitaine'), (90, 402, '8 Cote')):
        repere(t, x, y, 0, haut=8)
    fontaine('C4b', 440, 145, 0, dx=8, dy=5)
    mobs(490, 122, 0, ['Knight', 'Knight'], 20, '(soldats)')
    mobs(350, 225, 0, ['Loup', 'Loup'], 20)
    mobs(240, 190, 0, ['Sporgnon', 'Taupe', 'Taupe'], 21, '(scorpions)')
    mobs(580, 300, 0, ['Taupe', 'Taupe', 'Sporgnon'], 21, '(facultatif)')
    mobs(262, 295, 0, ['Knight', 'Knight', 'Knight'], 22, '(soldats)')
    mobs(195, 345, 0, ['Knight'], 23, '(BOSS capitaine)')
    mobs(90, 402, 0, ['Loup', 'Loup'], 23)
    arbre_mana(150, 2000)
    bloc_m('Horizon', 2000, 600, 0, 260, 120, 180, IMPERIAL, collide=False)    # capitale au loin, a l'est
    depart(608, 28, 0, (540, 100, 0))
    ciel(0.006, (0.6, 0.45, 0.25, 1))


def c5():
    C.update(sx=1.0, sy=1.0, sol=SABLE, mur=ADOBE, base=-200.0, taille=(500, 350))
    chemin('Principal', 8, [(470, 55, 0), (400, 100, 0), (398, 150, 0), (380, 150, 0), (280, 175, 0), (180, 170, 0), (105, 165, 0),
                            (55, 165, 0)])
    chemin('Marchand', 6, [(280, 175, 0), (250, 105, 0)])
    chemin('Repos', 6, [(280, 175, 0), (300, 255, 0)])
    chemin('Entrepot', 6, [(400, 100, 0), (430, 220, 0), (330, 320, 0)])
    batir()
    plan_m('Fond', 100, -10, 510, 360, 0, SABLE)
    plan_m('Mer', -800, -300, 100, 800, -1.5, MER, False)
    plan_m('Quai', 50, 160, 101, 170, 0, BOIS)
    plan_m('Quai', 58, 130, 101, 137, 0, BOIS)
    bords(500, 350)
    cloture([(100, 0, 0), (100, 160, 0)], 1.0, BOIS)
    cloture([(100, 170, 0), (100, 350, 0)], 1.0, BOIS)
    cloture([(100, 160, 0), (50, 160, 0), (50, 170, 0), (100, 170, 0)], 1.0, BOIS)
    bloc_m('Bateau', 58, 180, -1.5, 26, 8, 4, BOIS)
    bloc_m('Bateau', 58, 180, 2.5, 0.8, 0.8, 16, BOIS)
    cloture([(380, 70, 0), (380, 300, 0)], 4.0, ADOBE)          # enceinte cote desert, percee par les chemins
    for y in (142, 158):
        bloc_m('PorteVillage', 380, y, 0, 5, 5, 9, IMPERIAL)
    random.seed(5)
    nb = 0
    while nb < 38:
        x, y = random.uniform(130, 365), random.uniform(75, 295)
        p = P2(x, y, 0)
        libre = all(seg_dist(p, a[0], b[0])[0] > 1100 for pa in PATHS for a, b in zip(pa['nodes'], pa['nodes'][1:]))
        if libre and min(math.hypot(x - a, y - b) for a, b in ((280, 175), (250, 105), (300, 255))) > 22:
            bloc_m('Maisons', x, y, 0, random.uniform(6, 10), random.uniform(5, 9), random.uniform(3.5, 6), ADOBE,
                   random.uniform(-15, 15))
            nb += 1
    bloc_m('Entrepot', 330, 340, 0, 24, 10, 8, IMPERIAL)
    for x, y in ((244, 96), (258, 96)):
        bloc_m('Etals', x, y, 0, 4, 2, 1.2, BOIS)
    bloc_m('Repos', 300, 268, 0, 14, 10, 7, ADOBE)
    for x, y, t in ((450, 68, '1 Arrivee'), (380, 150, '2 Porte (Empire)'), (280, 175, '3 Place (F)'),
                    (250, 105, '4 Marchand'), (300, 255, '5 Repos'), (330, 320, '6 Entrepot'), (75, 165, '7 Quai')):
        repere(t, x, y, 0, haut=7)
    fontaine('C5', 280, 175, 0, dx=-12, dy=9)
    mobs(380, 150, 0, ['Knight', 'Knight'], 24, '(soldats)')
    mobs(330, 315, 0, ['Knight', 'Knight', 'Knight'], 25, '(facultatif)')
    arbre_mana(100, 1900)
    depart(468, 57, 0, (400, 100, 0))
    ciel(0.006, (0.7, 0.35, 0.2, 1), soleil=(-12, 100))


RESULT = {}
for nom in CARTES:
    carte = '/Game/Maps/Test/L_%s_Greybox' % nom
    if not les.new_level(carte):
        les.load_level(carte)
        for a in list(eas.get_all_level_actors()):
            if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
                eas.destroy_actor(a)
    world = ues.get_editor_world()
    world.get_world_settings().set_editor_property('default_game_mode',
                                                   EAL.load_blueprint_class('/Game/Core/BP_SoM_GameMode'))
    PATHS.clear()
    HOLES.clear()
    SPAWNS.clear()
    COUNT.clear()
    C.clear()
    random.seed(1)
    {'C3': c3, 'C4a': c4a, 'C4b': c4b, 'C5': c5}[nom]()
    w, h = C['taille']
    nav = spawn(unreal.NavMeshBoundsVolume, L(w / 2.0, h / 2.0, 20))
    nav.set_actor_scale3d(V((h + 20) / 2.0, (w + 20) / 2.0, 30))
    nav.set_folder_path('Nav')
    les.save_current_level()
    TROUS, BLOQUE = [], []
    exec(bloc(VIL, 'for pa in PATHS:\n    for (a, ra), (b, rb) in zip(pa', 'RESULT = {'))
    RESULT[nom] = {'acteurs': sum(COUNT.values()), 'spawns': len(SPAWNS), 'trous': len(TROUS), 'trous_ex': TROUS[:6],
                   'bloque': BLOQUE, 'pentes_max': C.get('pentes')}
RESULT

"""MAP-Acte1 -- un seul terrain continu pour tout l'acte 1 (Docs/Architecture/Acte1_Monde_v2.svg).

Sol jouable : recalcule avec les memes fonctions que chaque carte organique (identique sous les pieds).
Autour : un continent (cote, biomes fondus, Monts de Gnome et volcan soudes, tunnel et Mines enterres).
/Game/Maps/L_Monde_Acte1 + /Game/Maps/Monde_Acte1/SL_* ; les cartes sources ne changent pas.
Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
RELANCE : supprimer L_Monde_Acte1 et Monde_Acte1/ du disque, dans un editeur qui ne les a pas charges.
Reperes : e = est, n = nord, z, en metres (UE : X = n*100, Y = e*100).
"""
import heapq
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())


def source(nom):
    return open(PROJ + 'Outils/' + nom, encoding='utf-8').read()


def extrait(s, debut, fin):
    i = s.index(debut)
    return s[i:s.index(fin, i)]


HAB, C2A, C2B, C3S, C4S, ANC = [source(f) for f in ('habillage_acte1.py', 'organique_c2a.py', 'organique_c2b.py',
                                                    'organique_c3.py', 'organique_c4.py', 'assemblage_acte1.py')]
exec(HAB[:HAB.index('# ---------------------------------------------------------------- cartes')])
SAVE = unreal.EditorLoadingAndSavingUtils
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')
CIEL = (unreal.DirectionalLight, unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog,
        unreal.VolumetricCloud, unreal.PostProcessVolume, unreal.PlayerStart)
DIR, MONDE = '/Game/Maps/Monde_Acte1', '/Game/Maps/L_Monde_Acte1'
T = '/Game/Maps/Test/'
SUD = '/Game/Maps/L_C2_Region'
assert not les.is_in_play_in_editor()
assert not EAL.does_asset_exist(MONDE), "supprimer l'ancien monde avant de relancer"
if not EAL.does_directory_exist(DIR):
    EAL.make_directory(DIR)

OFF = {'C2a': (0, 0, 0), 'C2b': (0, 0, 0), 'C3': (-336, 560, 0), 'C4a': (-262, 1028, -10),
       'C4b': (-300, 1548, 0), 'C5': (-475, 1840, 0)}
SOURCES = {'C2a': T + 'L_C2a_Organique_v3', 'C2b': T + 'L_C2b_Organique_v2', 'C2_Souterrain': SUD,
           'C3': T + 'L_C3_Organique', 'C4a': T + 'L_C4a_Organique', 'C4b': T + 'L_C4bR_Organique',
           'C5': T + 'L_C5_Organique'}
# passages entre regions : nom, largeur, points (e, n, z)
PASSES = [('L2_Passe', 16, [(-74, 1001, 30), (-74, 1040, 30)]),
          ('L3_Vallee', 18, [(-74, 1509, 28), (-104, 1534, 19), (-140, 1559, 10)]),
          ('L4_Port', 14, [(-278, 1823, 2), (-292, 1840, 1.5), (-307, 1853, 1)])]
ALCOVE = (58.0, 90.0, 602.0, 618.0)          # pied de l'ascenseur du village : e0, e1, n0, n1
COTE = [(40, -190), (-70, -150), (-120, -60), (-220, 60), (-215, 190), (-290, 330), (-305, 500), (-345, 610),
        (-345, 760), (-380, 880), (-360, 1010), (-420, 1140), (-440, 1290), (-480, 1400), (-470, 1520), (-425, 1620),
        (-420, 1750), (-478, 1845), (-478, 1925), (-510, 2010), (-440, 2090), (-180, 2130), (60, 2180), (250, 2140), (420, 2060), (480, 1910), (610, 1780), (660, 1570), (590, 1390),
        (690, 1170), (640, 990), (700, 770), (560, 650),
        (520, 300), (380, 60), (230, -90), (130, -120)]
VOLCAN = (430.0, 930.0, 430.0, 300.0)        # e, n, rayon, hauteur


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy), t


def cote(e, n):
    """distance au rivage, positive a terre."""
    e += (bruit(e / 37.0, n / 37.0) - 0.5) * 30 + (bruit(e / 11.0, n / 11.0) - 0.5) * 8
    n += (bruit(e / 41.0 + 9, n / 41.0) - 0.5) * 30
    d, dedans = 1e9, False
    for a, b in zip(COTE, COTE[1:] + COTE[:1]):
        d = min(d, seg(e, n, a, b)[0])
        if (a[1] > n) != (b[1] > n) and e < a[0] + (n - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            dedans = not dedans
    return d if dedans else -d


def U(e, n, z=0.0):
    return (n * 100.0, e * 100.0, z * 100.0)


# ---------------------------------------------------------------- les regions : d (<= 0 jouable) et h
def calcul_greybox(carte, script, constantes, extra):
    """rejoue la partie calcul de organique_c2a / c2b sur la carte source, sans rien modifier."""
    les.load_level(carte)
    ns = dict(math=math, heapq=heapq, random=random, unreal=unreal, bruit=bruit, doux=doux, EAL=EAL, V=V,
              C2A=C2A, N4=((1, 0), (-1, 0), (0, 1), (0, -1)), eas=eas, **extra)
    ns['N8'] = ns['N4'] + ((1, 1), (1, -1), (-1, 1), (-1, -1))
    exec(constantes, ns)
    ns['NX'], ns['NY'] = ns['X1'] - ns['X0'] + 1, ns['Y1'] - ns['Y0'] + 1
    ns['acteurs_'] = list(eas.get_all_level_actors())
    exec(extrait(script, 'def dossier(a):', '# ---------------------------------------------------------------- retrait'), ns)
    return ns


class Grille:
    def __init__(self, ns):
        self.ns, self.cache = ns, {}
        self.bords = (ns['X0'], ns['X1'], ns['Y0'], ns['Y1'])

    def _h(self, i, j):
        if (i, j) not in self.cache:
            self.cache[(i, j)] = self.ns['hauteur'](i, j)
        return self.cache[(i, j)]

    def d(self, e, n):
        c = (int(round(e - self.ns['X0'])), int(round(n - self.ns['Y0'])))
        return 0.0 if c in self.ns['Z'] else self.ns['DIST'].get(c, 1e9)

    def h(self, e, n):
        x0, x1, y0, y1 = self.bords
        u, v = min(max(e - x0, 0.0), x1 - x0 - 0.001), min(max(n - y0, 0.0), y1 - y0 - 0.001)
        i, j = int(u), int(v)
        fu, fv = u - i, v - j
        if fu < 1e-6 and fv < 1e-6:
            return self._h(i, j)
        return ((self._h(i, j) * (1 - fu) + self._h(i + 1, j) * fu) * (1 - fv)
                + (self._h(i, j + 1) * (1 - fu) + self._h(i + 1, j + 1) * fu) * fv)

    origine = h


class Organique:
    """C3, C4a, C4b, C5 : fonctions des scripts organiques (coordonnees locales)."""

    def __init__(self, nom):
        ns = dict(math=math, random=random, unreal=unreal, bruit=bruit, doux=doux, C3=C3S)
        if nom == 'C3':
            exec(extrait(C3S, '# ---------------------------------------------------------------- trace', 'def axe('), ns)
        else:
            ns['CARTE'] = {'C4b': 'C4bR'}.get(nom, nom)
            ns['extrait'] = lambda a, b: extrait(C3S, a, b)
            exec(extrait(C4S, '# ---------------------------------------------------------------- traces',
                         '# ---------------------------------------------------------------- carte'), ns)
        self.nom, self.ns, self.off = nom, ns, OFF[nom]
        xs = [p[0] for _, pts in ns['ZONES'].values() for p in pts]
        ys = [p[1] for _, pts in ns['ZONES'].values() for p in pts]
        ox, oy, _ = self.off
        self.bords = (min(xs) + ox - 20, max(xs) + ox + 20, min(ys) + oy - 20, max(ys) + oy + 40)

    def d(self, e, n):
        x, y = e - self.off[0], n - self.off[1]
        d = self.ns['jouable'](x, y)[0]
        if self.nom == 'C3':
            dl = self.ns['lave'](x, y)[0]
            if dl < 0 and not self.ns['pont'](x, y):
                d = max(d, -dl)
        return d

    def h(self, e, n):
        """sol et parois proches ; le paysage lointain est celui du continent."""
        x, y = e - self.off[0], n - self.off[1]
        if self.nom != 'C3':
            h, d = self.ns['champ'](x, y)
            if d > 12:
                h = self.ns['jouable'](x, y)[1] + 8.0
            return h + self.off[2]
        d, z = self.ns['jouable'](x, y)
        dl, zl = self.ns['lave'](x, y)
        pont = self.ns['pont'](x, y)
        if dl < 0 and not pont:
            d = max(d, -dl)
        h = z + (bruit(x / 9.0, y / 9.0) - 0.5) * 0.7
        if d > 0:
            h += (5.0 + 9.0 * bruit(x / 37.0, y / 37.0)) * doux((d - 0.5) / 8.0)
            h += (bruit(x / 6.0, y / 6.0) - 0.5) * 4.0 * doux((d - 2) / 8.0)
        if dl < 2 and not pont:
            h += (min(h, zl - 1.8) - h) * doux((2 - dl) / 4.0)
        return h + self.off[2]

    def origine(self, e, n):
        return self.ns['champ'](e - self.off[0], n - self.off[1])[0] + self.off[2]


class Passe:
    def __init__(self, larg, pts):
        self.larg, self.pts = larg, pts
        self.bords = (min(p[0] for p in pts) - 30, max(p[0] for p in pts) + 30,
                      min(p[1] for p in pts) - 30, max(p[1] for p in pts) + 30)

    def _pres(self, e, n):
        return min((seg(e, n, a, b) + (a, b) for a, b in zip(self.pts, self.pts[1:])), key=lambda r: r[0])

    def d(self, e, n):
        return self._pres(e, n)[0] - self.larg / 2.0

    def h(self, e, n):
        q, t, a, b = self._pres(e, n)
        d = q - self.larg / 2.0
        z = a[2] + (b[2] - a[2]) * t
        if d > 0:
            z += (6.0 + 6.0 * bruit(e / 17.0, n / 17.0)) * doux((d - 0.5) / 7.0)
        return z


les.load_level(SUD)
INT = {}
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).split('/')[0] in ('Village', 'Mines', 'Tunnel') and isinstance(a, unreal.StaticMeshActor):
        o, e_ = a.get_actor_bounds(False)
        for i in range(int((o.y - e_.y) / 400) - 1, int((o.y + e_.y) / 400) + 2):
            for j in range(int((o.x - e_.x) / 400) - 1, int((o.x + e_.x) / 400) + 2):
                v = INT.get((i, j), (1e9, -1e9))
                INT[(i, j)] = (min(v[0], (o.z - e_.z) / 100), max(v[1], (o.z + e_.z) / 100))


def interieur(e, n):
    return INT.get((int(math.floor(e / 4.0)), int(math.floor(n / 4.0))))


ns2a = calcul_greybox(T.replace('Test/', '') + 'L_C2a_VillageExit', C2A,
                      extrait(C2A, 'X0, X1, Y0, Y1 =', 'N4 = '), {})
ns2b = calcul_greybox(SUD, C2B, extrait(C2B, 'X0, X1, Y0, Y1 =', 'N4 = '), {})
REG = {'C2a': Grille(ns2a), 'C2b': Grille(ns2b)}
for nom in ('C3', 'C4a', 'C4b', 'C5'):
    REG[nom] = Organique(nom)
for nom, larg, pts in PASSES:
    REG[nom] = Passe(larg, pts)
M_BRUT = ns2b['M']
M_CACHE = {}


def M(e, n):
    def noeud(i, j):
        if (i, j) not in M_CACHE:
            M_CACHE[(i, j)] = sum(M_BRUT(i * 12.0 + a * 12.0, j * 12.0 + b * 12.0)
                                  for a in range(-2, 3) for b in range(-2, 3)) / 25.0
        return M_CACHE[(i, j)]
    u, v = e / 12.0, n / 12.0
    i, j = int(math.floor(u)), int(math.floor(v))
    fu, fv = u - i, v - j
    return ((noeud(i, j) * (1 - fu) + noeud(i + 1, j) * fu) * (1 - fv)
            + (noeud(i, j + 1) * (1 - fu) + noeud(i + 1, j + 1) * fu) * fv)


ns2b['M'] = M                                  # le meme fond lisse autour de C2b


# ---------------------------------------------------------------- le continent
def fenetre(v, a, b, f):
    return smooth((v - a) / f + 0.5) * smooth((b - v) / f + 0.5)


def biomes(e, n):
    """poids (cendre, ocre, sable) ; le reste est herbe."""
    nn = n + (bruit(e / 55.0, n / 55.0) - 0.5) * 70 + (bruit(e / 17.0, n / 17.0) - 0.5) * 24
    cendre = fenetre(nn, 540, 1040, 110)
    ocre = fenetre(nn, 1040, 1530, 100)
    sable = smooth((nn - 1530) / 100.0 + 0.5)
    # cendres a l'ouest des Monts et sur le volcan ; les Monts gardent leur herbe et leur roche
    cendre *= 1 - smooth((e - 110) / 120.0) * (1 - smooth((n - 700) / 150.0))
    rv = math.hypot(e - VOLCAN[0], n - VOLCAN[1])
    return max(cendre, smooth((330 - rv) / 110.0)), ocre, sable


def lointain(e, n):
    """(hauteur, volcan) hors de portee des zones jouables."""
    wc, wo, ws = biomes(e, n)
    h = 6 + (bruit(e / 60.0, n / 60.0) - 0.4) * 12
    h += (20 + (bruit(e / 45.0, n / 45.0) - 0.5) * 20 - h) * wc
    h += (38 + (bruit(e / 70.0, n / 70.0) - 0.5) * 18 - h) * wo
    h += (9 + abs(bruit(e / 34.0, n / 19.0) - 0.5) * 13 - h) * ws
    wm = fenetre(n, 190, 960, 200)
    wm *= 1 - smooth((n - 480) / 90.0) * (1 - smooth((e + 40) / 170.0))     # le flanc ouest laisse voir la mer
    if wm > 0:
        h += max(0.0, M(e, n) - h) * wm
    r = math.hypot(e - VOLCAN[0], n - VOLCAN[1]) + (bruit(e / 50.0, n / 50.0) - 0.5) * 50
    v = VOLCAN[3] * max(0.0, 1 - r / VOLCAN[2]) ** 1.5
    if r < 34:
        v -= 24 * smooth((34 - r) / 18.0)       # cratere
    v += (bruit(e / 19.0, n / 19.0) - 0.5) * 7 * smooth(v / 40.0)
    h = max(h, v)
    # piton central du canyon
    k = max(0.0, 1.0 - math.hypot(e + 87, n - 1250) / 78.0)
    if k:
        h = max(h, 85 * k ** 0.8 * (0.8 + 0.4 * bruit(e / 11.0, n / 11.0)) + 10 * (1 - k))
    return h


def monde(e, n):
    """(hauteur, distance au jouable)."""
    dmin, sw, sh = 1e9, 0.0, 0.0
    for r in REG.values():
        x0, x1, y0, y1 = r.bords
        if not (x0 - 40 <= e <= x1 + 40 and y0 - 40 <= n <= y1 + 40):
            continue
        d = r.d(e, n)
        if d > 42:
            continue
        dmin = min(dmin, d)
        k = 1.0 / (max(d, 0.0) + 0.05) ** 4
        sw += k
        sh += k * r.h(e, n)
    dalc = max(ALCOVE[0] - e, e - ALCOVE[1], ALCOVE[2] - n, n - ALCOVE[3])
    if dalc <= 0:
        return 30.0, 0.0
    if not sw or dmin > 0:
        f = lointain(e, n)
        h = f if not sw else sh / sw + (f - sh / sw) * smooth((dmin - 8) / 32.0)
        c = cote(e, n)
        if c < 45:
            h += (-8.0 - h) * (1 - smooth(c / 45.0)) * smooth((dmin - 3) / 10.0)
        v = interieur(e, n)
        if v and h < v[1] + 1.0 and dmin > 0.5:
            h = v[1] + 1.0                       # village, Mines et tunnel restent sous la roche
        return h, dmin
    return sh / sw, dmin


# ---------------------------------------------------------------- materiau : herbe, cendre, ocre, sable + roche
def materiau():
    p = GR + '/M_Continent'
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
    m = AT.create_asset('M_Continent', GR, unreal.Material, unreal.MaterialFactoryNew())

    def n_(cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def lien(a, b, entree, sortie=''):
        MEL.connect_material_expressions(a, sortie, b, entree)

    wp = n_(unreal.MaterialExpressionWorldPosition, -1400, 0)

    def masque(r, g, b):
        e = n_(unreal.MaterialExpressionComponentMask, -1200, 0, r=r, g=g, b=b, a=False)
        lien(wp, e, '')
        return e

    xy, x, y, z = masque(True, True, False), masque(True, False, False), masque(False, True, False), masque(False, False, True)

    def paire(a, b):
        e = n_(unreal.MaterialExpressionAppendVector, -1000, 0)
        lien(a, e, 'A')
        lien(b, e, 'B')
        return e

    px, py = paire(x, z), paire(y, z)

    def tex(nom, uv, taille, teinte=None):
        d = n_(unreal.MaterialExpressionDivide, -800, 0, const_b=taille)
        lien(uv, d, 'A')
        s = n_(unreal.MaterialExpressionTextureSample, -600, 0, texture=texture(nom))
        lien(d, s, 'UVs')
        if not teinte:
            return s, 'RGB'
        c = n_(unreal.MaterialExpressionConstant3Vector, -500, 0, constant=unreal.LinearColor(*teinte, 1))
        mu = n_(unreal.MaterialExpressionMultiply, -400, 0)
        lien(s, mu, 'A', 'RGB')
        lien(c, mu, 'B')
        return mu, ''

    def melange(a, b, alpha, sortie_alpha=''):
        e = n_(unreal.MaterialExpressionLinearInterpolate, -200, 0)
        lien(a[0], e, 'A', a[1])
        lien(b[0], e, 'B', b[1])
        lien(alpha, e, 'Alpha', sortie_alpha)
        return e, ''

    vc = n_(unreal.MaterialExpressionVertexColor, -600, 600)
    sol = melange(tex('Herbe', xy, 800.0, (0.5, 0.55, 0.42)), tex('Cendre', xy, 900.0), vc, 'G')
    sol = melange(sol, tex('TerreOcre', xy, 900.0, (0.75, 0.8, 0.85)), vc, 'B')
    sol = melange(sol, tex('Sable', xy, 700.0), vc, 'A')
    vn = n_(unreal.MaterialExpressionVertexNormalWS, -900, 800)
    nx_, ny_ = [n_(unreal.MaterialExpressionComponentMask, -750, 800, r=r, g=g, b=False, a=False)
                for r, g in ((True, False), (False, True))]
    lien(vn, nx_, '')
    lien(vn, ny_, '')
    ax, ay = n_(unreal.MaterialExpressionAbs, -600, 800), n_(unreal.MaterialExpressionAbs, -600, 900)
    lien(nx_, ax, '')
    lien(ny_, ay, '')
    diff = n_(unreal.MaterialExpressionSubtract, -450, 800)
    lien(ax, diff, 'A')
    lien(ay, diff, 'B')
    fort = n_(unreal.MaterialExpressionMultiply, -350, 800, const_b=4.0)
    lien(diff, fort, 'A')
    add = n_(unreal.MaterialExpressionAdd, -250, 800, const_b=0.5)
    lien(fort, add, 'A')
    poids = n_(unreal.MaterialExpressionSaturate, -150, 800)
    lien(add, poids, '')

    def face(nom, teinte):
        return melange(tex(nom, px, 800.0, teinte), tex(nom, py, 800.0, teinte), poids)

    roche = melange(face('Pierre', (0.75, 0.72, 0.68)), face('Basalte', None), vc, 'G')
    ocre = face('RocheOcre', (0.8, 0.8, 0.85))
    roche = melange(roche, ocre, vc, 'B')
    roche = melange(roche, face('Adobe', None), vc, 'A')
    final = melange(sol, roche, vc, 'R')
    MEL.connect_material_property(final[0], final[1], unreal.MaterialProperty.MP_BASE_COLOR)
    r = n_(unreal.MaterialExpressionConstant, 0, 300, r=0.95)
    MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property('two_sided', True)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


# ---------------------------------------------------------------- tuiles
TS = 128


def pas_tuile(i, j):
    x0, y0 = i * TS, j * TS
    for nom, marge in (('C2a', 0), ('C2b', 0)):
        a, b, c, d = REG[nom].bords
        if x0 < b - marge and x0 + TS > a + marge and y0 < d - marge and y0 + TS > c + marge:
            return 1
    for r in REG.values():
        a, b, c, d = r.bords
        if x0 < b + 20 and x0 + TS > a - 20 and y0 < d + 20 and y0 + TS > c - 20:
            return 2
    return 8


I0, I1, J0, J1 = -6, 5, -2, 18
PAS = {}
for i in range(I0, I1):
    for j in range(J0, J1):
        if max(cote(i * TS + a, j * TS + b) for a in (0, 32, 64, 96, 128) for b in (0, 32, 64, 96, 128)) > -30:
            PAS[(i, j)] = pas_tuile(i, j)
CH = {}


def H(e, n):
    cle = (e, n)
    if cle not in CH:
        CH[cle] = monde(e, n)
    return CH[cle]


mat = materiau()
TUILES, NB_SOMMETS = [], 0
for (i, j), s in sorted(PAS.items()):
    n = TS // s
    x0, y0 = i * TS, j * TS
    grille = [[H(float(x0 + a * s), float(y0 + b * s)) for a in range(n + 1)] for b in range(n + 1)]
    z = [[g[0] for g in ligne] for ligne in grille]
    # bords communs avec une tuile plus grossiere : memes segments qu'elle
    for (di, dj, bord) in ((-1, 0, 'o'), (1, 0, 'e'), (0, -1, 's'), (0, 1, 'n')):
        sv = PAS.get((i + di, j + dj), s)
        if sv <= s:
            continue
        for k in range(n + 1):
            r = (k * s) % sv
            if not r:
                continue
            a, b = (0 if bord == 'o' else n, k) if bord in 'oe' else (k, 0 if bord == 's' else n)
            ex, ny_ = float(x0 + a * s), float(y0 + b * s)
            p0 = (ex, ny_ - r) if bord in 'oe' else (ex - r, ny_)
            p1 = (ex, ny_ - r + sv) if bord in 'oe' else (ex - r + sv, ny_)
            z[b][a] = H(*p0)[0] + (H(*p1)[0] - H(*p0)[0]) * r / sv
    verts, cols = [], []
    for b in range(n + 1):
        for a in range(n + 1):
            e, no, h = float(x0 + a * s), float(y0 + b * s), z[b][a]
            verts.append(V(no * 100, e * 100, h * 100))
            a0, a1, b0, b1 = max(0, a - 1), min(n, a + 1), max(0, b - 1), min(n, b + 1)
            pente = math.hypot((z[b][a1] - z[b][a0]) / ((a1 - a0) * s), (z[b1][a] - z[b0][a]) / ((b1 - b0) * s))
            wc, wo, ws = biomes(e, no)
            roc = doux((pente - 0.6) / 0.5)
            if grille[b][a][1] > 6:
                roc = max(roc, smooth((h - 36 - 16 * bruit(e / 23.0, no / 23.0)) / 14.0) * (1 - ws) * (1 - wc * 0.5))
            cols.append(unreal.LinearColor(roc, wc, wo, ws))
    tris = []
    for b in range(n):
        for a in range(n):
            coins = [(a, b), (a + 1, b), (a, b + 1), (a + 1, b + 1)]
            e, no = x0 + (a + 0.5) * s, y0 + (b + 0.5) * s
            hs = [z[q][p] for p, q in coins]
            if ALCOVE[0] - 1 < e < 106 and ALCOVE[2] - 1 < no < ALCOVE[3] + 1 and max(hs) > 33:
                continue                         # bouche de l'ascenseur : fermee par des parois rocheuses
            v = interieur(e, no)
            if v and any(grille[q][p][1] <= 0.5 and v[0] - 0.6 <= z[q][p] <= v[1] + 0.6 for p, q in coins):
                continue
            k = b * (n + 1) + a
            tris.append(unreal.IntVector(k, k + 1, k + n + 1))
            tris.append(unreal.IntVector(k + 1, k + n + 2, k + n + 1))
    if not tris:
        continue
    used = sorted({k for t in tris for k in (t.x, t.y, t.z)})
    ren = {k: m_ for m_, k in enumerate(used)}
    sm = fabrique('SM_Cont_%d_%d' % (i - I0, j - J0), [verts[k] for k in used],
                  [unreal.IntVector(ren[t.x], ren[t.y], ren[t.z]) for t in tris], [cols[k] for k in used], mat)
    if s < 8:
        sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                                                                 unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        EAL.save_loaded_asset(sm)
    TUILES.append((sm.get_path_name(), s))
    NB_SOMMETS += len(used)

# ---------------------------------------------------------------- sous-niveaux
SEGS = [(U(*a), U(*b), larg * 50.0) for _, larg, pts in PASSES for a, b in zip(pts, pts[1:])]
exec(extrait(ANC, 'def liaison_en(', 'def smooth('))
exec(extrait(ANC, 'def boite(', 'def ouvrir():'))
exec(extrait(ANC, 'def ouvrir():', 'def decale('))
RESULT = {'tuiles': len(TUILES), 'sommets': NB_SOMMETS, 'murs_ouverts': {}, 'props': {}}


def dossier(a):
    return str(a.get_folder_path())


def nettoyer(nom):
    ox, oy, oz = OFF.get(nom, (0, 0, 0))
    bouges = otes = 0
    for a in list(eas.get_all_level_actors()):
        d, cls = dossier(a), a.get_class().get_name()
        racine = d.split('/')[0]
        if cls in ('WorldSettings', 'Brush'):
            continue
        sm = a.static_mesh_component.static_mesh if isinstance(a, unreal.StaticMeshActor) else None
        if isinstance(a, CIEL) or cls == 'RecastNavMesh' or racine in ('Mer', 'Horizon'):
            eas.destroy_actor(a)
            continue
        terrain = d in ('Terrain', 'Habillage/Terrain') and sm != CUBE
        l = a.get_actor_location()
        e, n = l.y / 100 + ox, l.x / 100 + oy
        if nom == 'C2_Souterrain':
            if racine not in ('Village', 'Mines', 'Tunnel'):
                eas.destroy_actor(a)
            elif a.get_actor_label() == 'Sortie_Ouest_Porte':      # le Jewel n'a pas encore de BP
                a.set_editor_property('RequiredBossID', 'None')
            continue
        if terrain or d == 'Decor/Plaine' or (sm and sm.get_name() == 'SM_C3_Lave'):
            eas.destroy_actor(a)
            continue
        if nom == 'C2b' and (racine in ('Village', 'Mines', 'Tunnel', 'Arene_Mantis', 'Navigation') or n < 182):
            eas.destroy_actor(a)
            continue
        if nom == 'C3' and d == 'Decor' and (sm and sm.get_name() == 'Sphere' or
                                             (384 < l.y / 100 < 436 and 34 < l.x / 100 < 66)):
            eas.destroy_actor(a)                                   # ancien cratere et ancienne cage d'ascenseur
            continue
        if d not in ('Habillage/Props', 'Decor', 'Decor/V2', 'Decor/Prairie', 'Decor/Couvert'):
            continue
        dalc = max(ALCOVE[0] - 4 - e, e - ALCOVE[1] - 4, ALCOVE[2] - 4 - n, n - ALCOVE[3] - 4)
        if dalc < 0 or any(REG[p[0]].d(e, n) < 1 for p in PASSES):
            eas.destroy_actor(a)
            otes += 1
            continue
        if REG[nom].d(e, n) > 1.0:
            dz = monde(e, n)[0] - REG[nom].origine(e, n)
            if abs(dz) > 0.4:
                a.add_actor_world_offset(V(0, 0, dz * 100), False, False)
                bouges += 1
    RESULT['props'][nom] = (bouges, otes)


def sous_niveau(nom, src):
    dst = '%s/SL_%s' % (DIR, nom)
    les.load_level(src)
    assert SAVE.save_map(ues.get_editor_world(), dst), dst
    les.load_level(dst)
    nettoyer(nom)
    off = OFF.get(nom, (0, 0, 0))
    if off != (0, 0, 0):
        d = V(*U(*off))
        for a in eas.get_all_level_actors():
            if a.get_class().get_name() not in ('WorldSettings', 'Brush') and not a.get_attach_parent_actor():
                a.add_actor_world_offset(d, False, False)
    RESULT['murs_ouverts'][nom] = ouvrir()
    les.save_current_level()


for nom, src in SOURCES.items():
    sous_niveau(nom, src)

# ---------------------------------------------------------------- sous-niveau : terrain, passages, ascenseur
dst = DIR + '/SL_Terrain'
assert les.new_level(dst)
for chemin, s in TUILES:
    a = poser(unreal.load_asset(chemin), 0, 0, 0, dossier='Terrain')
    c = a.static_mesh_component
    if s < 8:
        c.set_collision_profile_name('BlockAll')
        c.set_editor_property('can_ever_affect_navigation', True)
for nom, larg, pts in PASSES:
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        a, b = U(*p), U(*q)
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
        yaw = math.degrees(math.atan2(uy, ux))
        debut, fin = (500 if k == 0 else 0), h - (500 if k == len(pts) - 2 else 0)
        nb = max(1, int(math.ceil((fin - debut) / 300.0)))
        for i in range(nb):
            t = (debut + (fin - debut) * (i + 0.5) / nb) / h
            c_ = [a[m_] + (b[m_] - a[m_]) * t for m_ in range(3)]
            for side in (-1, 1):
                off = side * (larg * 50 + 40)
                boite((c_[0] - uy * off, c_[1] + ux * off, c_[2] + 350), ((fin - debut) / nb + 40, 30, 1000), yaw,
                      cache=True, label='%s_Barriere' % nom)
        nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume,
                                         V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 200), rot(0, yaw))
        nav.set_actor_scale3d(V((h + 400) / 200.0, (larg * 100 + 400) / 200.0, abs(b[2] - a[2]) / 200.0 + 4))
ROC = terrain_mi('Peau_Continent_Roc', 'Basalte', 'Basalte', (0.9, 0.86, 0.82))


def paroi(e0, e1, n0, n1, z0, z1, label):
    boite(U((e0 + e1) / 2, (n0 + n1) / 2, (z0 + z1) / 2), ((n1 - n0) * 100, (e1 - e0) * 100, (z1 - z0) * 100),
          mat=ROC, dossier='Alcove', label=label)


e0, e1, n0, n1 = ALCOVE
paroi(84, 104, n0 - 6, n0 + 1, 28, 69, 'Alcove_Flanc_Sud')
paroi(84, 104, n1 - 1, n1 + 6, 28, 69, 'Alcove_Flanc_Nord')
paroi(62, 84, n0 - 6, n0 + 1, 28, 74, 'Puits_Sud')
paroi(62, 84, n1 - 1, n1 + 6, 28, 74, 'Puits_Nord')
paroi(84, 92, n0 + 1, n1 - 1, 28, 68.9, 'Alcove_Fond')
paroi(62, 76.5, n0 + 1, n1 - 1, 37, 46, 'Alcove_Voute')
random.seed(5)
for i in range(46):
    e, n = random.uniform(56, 100), random.choice((random.uniform(n0 - 9, n0 - 3), random.uniform(n1 + 3, n1 + 9)))
    prop(random.choice(['RocheGrosse', 'RocheMoyenne']), n * 100, e * 100, monde(e, n)[0] * 100 - 120,
         random.uniform(500, 1100))
for n in (n0 + 2.5, n1 - 2.5):
    prop('TorchePied', n * 100, 66 * 100, 3000, 240)
li = eas.spawn_actor_from_class(unreal.PointLight, V(*U(74, (n0 + n1) / 2, 35)), rot())
li.point_light_component.set_editor_property('intensity', 40000.0)
li.point_light_component.set_editor_property('attenuation_radius', 2000.0)
li.point_light_component.set_light_color(unreal.LinearColor(1.0, 0.6, 0.3))
asc = eas.spawn_actor_from_class(EAL.load_blueprint_class('/Game/Systems/World/BP_Shortcut_Lift'),
                                 V(*U(80, 610, 70)), rot())
asc.set_actor_label('L1_Ascenseur_Cendres')
asc.set_folder_path('Alcove')
for k, v in (('TravelOffset', V(0, 0, -4000)), ('TravelSpeed', 500.0), ('ShortcutID', 'Shortcut_Acte1_Ascenseur_C3'),
             ('ActionText', unreal.Text('Actionner')),
             ('LockedMessage', unreal.Text("L'ascenseur se commande d'en haut."))):
    asc.set_editor_property(k, v)
# coulee : du cratere a la mer (le troncon de C3 reprend ses propres hauteurs)
coulee = [(VOLCAN[0], VOLCAN[1], None), (352, 905, None), (290, 862, None)]
coulee += [(p[0] + OFF['C3'][0], p[1] + OFF['C3'][1], p[2] - 0.6) for p in REG['C3'].ns['LAVE']]
coulee += [(-290, 812, -0.5), (-370, 818, -2.2)]
verts, tris = [], []
for a, b in zip(coulee, coulee[1:]):
    lg = math.hypot(b[0] - a[0], b[1] - a[1])
    nb = max(2, int(lg / 3))
    ux, uy = (b[0] - a[0]) / lg, (b[1] - a[1]) / lg
    for i in range(nb + 1):
        t = i / nb
        e, n = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        larg = 6.0 + 7.0 * bruit(e / 23.0, n / 23.0)
        dep = len(verts)
        for s_ in (-1, 1):
            pe, pn = e - uy * s_ * larg, n + ux * s_ * larg
            z = (monde(pe, pn)[0] + 0.7) if a[2] is None or b[2] is None else a[2] + (b[2] - a[2]) * t
            verts.append(V(pn * 100, pe * 100, z * 100))
        if i:
            p, q = dep - 2, dep
            for tri in ((p, q, p + 1), (p + 1, q, q + 1)):
                tris += [unreal.IntVector(*tri), unreal.IntVector(tri[0], tri[2], tri[1])]
LAVE = unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Lave')
poser(fabrique('SM_Coulee_Acte1', verts, tris, [unreal.LinearColor(1, 1, 1, 1)] * len(verts), LAVE), 0, 0, 0,
      dossier='Volcan', ombre=False)
poser(unreal.load_asset('/Engine/BasicShapes/Sphere'), VOLCAN[1] * 100, VOLCAN[0] * 100,
      (monde(VOLCAN[0], VOLCAN[1])[0] + 2) * 100, (48, 48, 14), 0, LAVE, 'Volcan', ombre=False)
les.save_current_level()

# ---------------------------------------------------------------- monde
les.load_level(SUD)
assert SAVE.save_map(ues.get_editor_world(), MONDE)
les.load_level(MONDE)
for a in list(eas.get_all_level_actors()):
    if not isinstance(a, CIEL) and a.get_class().get_name() not in ('WorldSettings', 'Brush'):
        eas.destroy_actor(a)
mer = unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Mer')
# mer : bandes a l'ouest et au sud du rivage, sous lesquelles la terre plonge (jamais sous le tunnel ni les Mines)
for n0_ in range(-640, 2440, 80):
    bords_ = [e for e in range(-640, 701, 8) if cote(e, n0_ + 40) > 0]
    ouest = (min(bords_) + 24) if bords_ else 1400
    boite(U((-3000 + ouest) / 2, n0_ + 40, -2.0), (8100, (ouest + 3000) * 100, 100), mat=mer, dossier='Mer',
          collide=False, label='Mer_%d' % n0_)
    terre = [e for e in range(-640, 901, 8) if cote(e, n0_ + 40) > 0]
    est = (max(terre) - 24) if terre else 1400
    boite(U((est + 3000) / 2, n0_ + 40, -2.0), (8100, (3000 - est) * 100, 100), mat=mer, dossier='Mer',
          collide=False, label='Mer_Est_%d' % n0_)


def decor(mesh, e, n, z, s, mat_, label, pitch=0.0, yaw=0.0):
    a = poser(unreal.load_asset('/Engine/BasicShapes/' + mesh), n * 100, e * 100, z * 100, s, yaw,
              unreal.load_asset(mat_), 'Horizon', pitch, False)
    a.set_actor_label(label)


TRONC = '/Game/Maps/Test/GB_Materials/MI_GB_ManaTronc'
decor('Cylinder', -74, 3700, 190, (90, 90, 380), TRONC, 'Arbre_Mana')
for i, (dx, z, ang) in enumerate(((-90, 400, 40), (95, 430, -38), (-45, 500, 20), (30, 520, -12))):
    decor('Cylinder', -74 + dx, 3700, z, (30, 30, 230), TRONC, 'Arbre_Branche_%d' % i, ang, 90)
for i, (dx, z, s) in enumerate(((-180, 500, 150), (175, 520, 120), (-70, 600, 130), (60, 610, 90))):
    decor('Sphere', -74 + dx, 3700, z, (s * 1.4, s, s * 0.6), '/Game/Maps/Test/GB_Materials/MI_GB_ManaFeuilles',
          'Arbre_Feuillage_%d' % i)
for nom in list(SOURCES) + ['Terrain']:
    st = unreal.EditorLevelUtils.add_level_to_world(ues.get_editor_world(), '%s/SL_%s' % (DIR, nom),
                                                    unreal.LevelStreamingAlwaysLoaded)
    assert st, nom
les.set_current_level_by_name('L_Monde_Acte1')
PROPS = [a for a in eas.get_all_level_actors()
         if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh
         and a.static_mesh_component.static_mesh.get_name().startswith('SM_Prop_')
         and 'Torche' not in a.static_mesh_component.static_mesh.get_name()]
descendus = 0
for a in PROPS:
    o, ext = a.get_actor_bounds(False)
    sols = []
    for dx, dy in ((0, 0), (0.4, 0), (-0.4, 0), (0, 0.4), (0, -0.4)):
        x, y = o.x + dx * ext.x, o.y + dy * ext.y
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            ues.get_editor_world(), V(x, y, o.z), V(x, y, o.z - ext.z - 6000), 'BlockAll', False, PROPS,
            unreal.DrawDebugTrace.NONE, True)
        if hit is not None:
            sols.append(hit.to_tuple()[4].z)
    if sols and (o.z - ext.z) - min(sols) > 40:
        a.add_actor_world_offset(V(0, 0, min(sols) - (o.z - ext.z) - 20), False, False)
        descendus += 1
RESULT['props_descendus'] = descendus
otes = 0
for a in list(PROPS):
    nom_ = a.static_mesh_component.static_mesh.get_name()
    if 'Roche' not in nom_ and 'Pierres' not in nom_:
        continue
    if a.get_outer().get_outer().get_name() == 'SL_Terrain':
        a.static_mesh_component.set_material(0, ROC)               # rochers de l'alcove
        continue
    o, ext = a.get_actor_bounds(False)
    if min(r.d(o.y / 100, o.x / 100) for r in REG.values()) < 8:
        continue
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        ues.get_editor_world(), V(o.x, o.y, o.z + ext.z + 300), V(o.x, o.y, o.z - ext.z - 6000), 'BlockAll', False,
        PROPS, unreal.DrawDebugTrace.NONE, True)
    if hit is not None and hit.to_tuple()[7].z < 0.7:
        eas.destroy_actor(a)
        PROPS.remove(a)
        otes += 1
RESULT['rochers_retires'] = otes
unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), 'RebuildNavigation')
les.save_all_dirty_levels()

# ---------------------------------------------------------------- verification
world = ues.get_editor_world()


def sol(e, n, z, ignorer=()):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(*U(e, n, z + 2.5)), V(*U(e, n, z - 6)), 'Pawn', False, list(ignorer), unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else hit.to_tuple()[4].z / 100


PB = []
for nom, larg, pts in PASSES:
    a, b = pts[0], pts[-1]
    u0 = [(pts[1][k] - a[k]) for k in (0, 1)]
    u1 = [(b[k] - pts[-2][k]) for k in (0, 1)]
    l0, l1 = math.hypot(*u0), math.hypot(*u1)
    ligne = ([(a[0] - u0[0] / l0 * 6, a[1] - u0[1] / l0 * 6, a[2])] + pts
             + [(b[0] + u1[0] / l1 * 6, b[1] + u1[1] / l1 * 6, b[2])])
    for p, q in zip(ligne, ligne[1:]):
        nb = int(math.hypot(q[0] - p[0], q[1] - p[1])) + 1
        prec = None
        for i in range(nb + 1):
            c = [p[k] + (q[k] - p[k]) * i / nb for k in range(3)]
            f = sol(*c)
            if f is None or abs(f - c[2]) > 2.0:
                PB.append((nom, 'sol', int(c[0]), int(c[1]), None if f is None else round(f, 1)))
                prec = None
                continue
            if prec:
                h_ = unreal.SystemLibrary.capsule_trace_single_by_profile(
                    world, V(*U(prec[0], prec[1], prec[2] + 1.6)), V(*U(c[0], c[1], f + 1.6)), 35, 90, 'Pawn', False,
                    [], unreal.DrawDebugTrace.NONE, True)
                if h_ is not None and h_.to_tuple()[0]:
                    who = h_.to_tuple()[9]
                    PB.append((nom, 'bloque', int(c[0]), int(c[1]), who.get_actor_label() if who else '?'))
                    break
            prec = (c[0], c[1], f)
PERDUS, NB = [], 0
for a in eas.get_all_level_actors():
    cls = a.get_class().get_name()
    if cls in ('BP_EnemySpawnPoint_C', 'BP_Fountain_Actor_C'):
        NB += 1
        l = a.get_actor_location()
        f = sol(l.y / 100, l.x / 100, l.z / 100, [a])
        if f is None or l.z / 100 - f > 4.5 or l.z / 100 - f < -0.5:
            PERDUS.append((a.get_actor_label(), int(l.y / 100), int(l.x / 100), round(l.z / 100, 1),
                           None if f is None else round(f, 1)))
SC = 'C:/Users/nmarc/AppData/Local/Temp/claude/s/573518678698/scratchpad'
rt = unreal.RenderingLibrary.create_render_target2d(world, 900, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, V(*U(0, -700, 1900)), rot(-50, 0))
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 65)
f_ = unreal.EngineShowFlagsSetting()
f_.set_editor_property('show_flag_name', 'Fog')
f_.set_editor_property('enabled', False)
c.set_editor_property('show_flag_settings', [f_])
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, SC, 'cont_haut.png')
c.set_editor_property('show_flag_settings', [])
cap.set_actor_location_and_rotation(V(*U(0, 645, 34)), rot(12, 82), False, False)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, SC, 'cont_sol.png')
eas.destroy_actor(cap)
RESULT.update({'problemes': PB[:25], 'nb_problemes': len(PB), 'acteurs': NB, 'mal_poses': PERDUS[:12],
               'nb_mal_poses': len(PERDUS)})

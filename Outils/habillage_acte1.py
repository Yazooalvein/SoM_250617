"""MAP-Acte1 -- habillage des cartes C3 a C5 (textures, relief, props) sur des COPIES des greybox.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal, 'CARTES': ['C3']})
L_<carte>_Greybox -> /Game/Maps/Test/L_<carte>_Habille (repartie du greybox a chaque fois).
La collision reste celle du greybox (murs caches, sols reteintes) : terrain et props ajoutes sont sans collision.
"""
import math
import random
import unreal

CARTES = globals().get('CARTES', ['C3', 'C4a', 'C4b', 'C5'])
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
V = unreal.Vector
GR = '/Game/Art/Ground'
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')
assert not les.is_in_play_in_editor()


def rot(pitch=0.0, yaw=0.0):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


# ---------------------------------------------------------------- donnees des greybox (sans rien poser)
def donnees(carte):
    src = open(PROJ + 'Outils/greybox_acte1.py', encoding='utf-8').read()
    ns = {'unreal': unreal, 'CARTES': []}
    exec(src[:src.index('RESULT = {}')], ns)
    for nom in ('mesh', 'bp', 'text', 'spawn', 'porte', 'shortcut', 'mobs', 'fontaine', 'arbre_mana', 'ciel', 'depart',
                'bords', 'cloture', 'batir', 'repere'):
        ns[nom] = lambda *a, **k: None
    random.seed(1)
    ns[{'C3': 'c3', 'C4a': 'c4a', 'C4b': 'c4b', 'C5': 'c5'}[carte]]()
    return ns['PATHS'], ns['C']


# ---------------------------------------------------------------- textures et materiaux
def texture(nom):
    p = '%s/T_Ground_%s' % (GR, nom)
    if not EAL.does_asset_exist(p):
        t = unreal.AssetImportTask()
        for k, v in (('filename', PROJ + 'Art/Pipeline/auto/night/ground/%s_c0.png' % nom), ('destination_path', GR),
                     ('destination_name', 'T_Ground_' + nom), ('automated', True), ('save', True)):
            t.set_editor_property(k, v)
        AT.import_asset_tasks([t])
    a = unreal.load_asset(p)
    assert a, 'texture absente : ' + nom
    return a


def maitre_terrain():
    p = GR + '/M_Terrain_A1'
    if EAL.does_asset_exist(p):
        m = unreal.load_asset(p)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset('M_Terrain_A1', GR, unreal.Material, unreal.MaterialFactoryNew())

    def n(cls, x, y, **props):
        e = MEL.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def lien(a, b, entree, sortie=''):
        MEL.connect_material_expressions(a, sortie, b, entree)

    wp = n(unreal.MaterialExpressionWorldPosition, -1200, 0)
    xy = n(unreal.MaterialExpressionComponentMask, -1000, -100, r=True, g=True, b=False, a=False)
    x = n(unreal.MaterialExpressionComponentMask, -1000, 100, r=True, g=False, b=False, a=False)
    y = n(unreal.MaterialExpressionComponentMask, -1000, 200, r=False, g=True, b=False, a=False)
    z = n(unreal.MaterialExpressionComponentMask, -1000, 300, r=False, g=False, b=True, a=False)
    for e in (xy, x, y, z):
        lien(wp, e, '')
    px = n(unreal.MaterialExpressionAppendVector, -800, 200)
    lien(x, px, 'A')
    lien(z, px, 'B')
    py = n(unreal.MaterialExpressionAppendVector, -800, 320)
    lien(y, py, 'A')
    lien(z, py, 'B')

    def uv(nom, src, taille, yy):
        t = n(unreal.MaterialExpressionScalarParameter, -700, yy + 80, parameter_name=nom, default_value=taille)
        d = n(unreal.MaterialExpressionDivide, -500, yy)
        lien(src, d, 'A')
        lien(t, d, 'B')
        return d

    def echantillon(nom, u, yy):
        e = n(unreal.MaterialExpressionTextureSampleParameter2D, -300, yy, parameter_name=nom, texture=texture('Pierre'))
        lien(u, e, 'UVs')
        return e

    sol = echantillon('TexSol', uv('TileSol', xy, 400.0, -200), -200)
    faceX = echantillon('TexRoche', uv('TileRoche', px, 700.0, 150), 150)
    faceY = echantillon('TexRoche', uv('TileRoche', py, 700.0, 400), 400)
    vn = n(unreal.MaterialExpressionVertexNormalWS, -600, 600)
    nx = n(unreal.MaterialExpressionComponentMask, -450, 560, r=True, g=False, b=False, a=False)
    ny = n(unreal.MaterialExpressionComponentMask, -450, 660, r=False, g=True, b=False, a=False)
    lien(vn, nx, '')
    lien(vn, ny, '')
    ax, ay = n(unreal.MaterialExpressionAbs, -300, 560), n(unreal.MaterialExpressionAbs, -300, 660)
    lien(nx, ax, '')
    lien(ny, ay, '')
    diff = n(unreal.MaterialExpressionSubtract, -150, 600)
    lien(ax, diff, 'A')
    lien(ay, diff, 'B')
    fort = n(unreal.MaterialExpressionMultiply, -50, 600, const_b=4.0)
    lien(diff, fort, 'A')
    centre = n(unreal.MaterialExpressionAdd, 50, 600, const_b=0.5)
    lien(fort, centre, 'A')
    poids = n(unreal.MaterialExpressionSaturate, 150, 600)
    lien(centre, poids, '')
    roche = n(unreal.MaterialExpressionLinearInterpolate, -50, 250)
    lien(faceX, roche, 'A', 'RGB')     # face tournee vers Y : projection (x, z)
    lien(faceY, roche, 'B', 'RGB')     # face tournee vers X : projection (y, z)
    lien(poids, roche, 'Alpha')
    vc = n(unreal.MaterialExpressionVertexColor, -300, 500)
    mix = n(unreal.MaterialExpressionLinearInterpolate, 0, 100)
    lien(sol, mix, 'A', 'RGB')
    lien(roche, mix, 'B')
    lien(vc, mix, 'Alpha', 'R')
    teinte = n(unreal.MaterialExpressionVectorParameter, 0, 350, parameter_name='Tint',
               default_value=unreal.LinearColor(1, 1, 1, 1))
    mul = n(unreal.MaterialExpressionMultiply, 200, 100)
    lien(mix, mul, 'A')
    lien(teinte, mul, 'B')
    MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_BASE_COLOR)
    r = n(unreal.MaterialExpressionConstant, 200, 300, r=0.95)
    MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('used_with_nanite', True)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def instance(nom, parent, textures, scalaires=None, teinte=(1, 1, 1)):
    p = '%s/MI_%s' % (GR, nom)
    mi = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(
        'MI_' + nom, GR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, parent)
    for k, v in textures.items():
        MEL.set_material_instance_texture_parameter_value(mi, k, texture(v))
    for k, v in (scalaires or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*teinte, 1))
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def sol_mi(nom, tex, teinte=(1, 1, 1), taille=400.0):
    return instance(nom, unreal.load_asset(GR + '/M_Ground_Tile'), {'Color': tex}, {'TileSize': taille}, teinte)


def terrain_mi(nom, sol, roche, teinte=(1, 1, 1)):
    return instance(nom, maitre_terrain(), {'TexSol': sol, 'TexRoche': roche}, None, teinte)


# ---------------------------------------------------------------- geometrie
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


class Couloirs:
    """distance d'un point aux chemins (bord), hauteur du sol et hauteur de paroi associees."""

    def __init__(self, paths, parois, ignore=None):
        self.seg = []
        self.ignore = ignore
        for pa in paths:
            w = parois.get(pa['name'], parois.get('*', 300.0))
            hw = pa['width'] / 2.0
            for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
                h = max(1.0, math.hypot(b[0] - a[0], b[1] - a[1]))
                ta, tb = min(ra, h * 0.4) / h, min(rb, h * 0.4) / h
                self.seg.append((a, b, ta, tb, hw, w, pa['name']))
            for n, r in pa['nodes']:
                self.seg.append((n, n, 0.0, 0.0, r, w, pa['name']))

    def en(self, x, y):
        """(distance au bord : <= 0 dedans, z du sol le plus bas si dedans, z et paroi ponderes)."""
        dmin, zin, sw, sz, sp = 1e9, None, 0.0, 0.0, 0.0
        for a, b, ta, tb, hw, w, nom in self.seg:
            if self.ignore and self.ignore(nom, x, y):
                continue
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / l2))
            d = math.hypot(x - a[0] - t * dx, y - a[1] - t * dy) - hw
            u = max(0.0, min(1.0, (t - ta) / max(1e-6, 1.0 - ta - tb)))
            z = a[2] + (b[2] - a[2]) * u
            if d < dmin:
                dmin = d
            if d <= 160.0:
                zin = z if zin is None else min(zin, z)
            k = 1.0 / (max(d, 0.0) + 150.0) ** 4
            sw, sz, sp = sw + k, sz + z * k, sp + w * k
        return dmin, zin, sz / sw, sp / sw


def fabrique(nom, verts, tris, cols, mat):
    path = '/Game/Art/Horizon/' + nom
    dm = unreal.DynamicMesh()
    buf = unreal.GeometryScriptSimpleMeshBuffers()
    buf.set_editor_property('vertices', verts)
    buf.set_editor_property('triangles', tris)
    buf.set_editor_property('uv0', [unreal.Vector2D(p.x / 400.0, p.y / 400.0) for p in verts])   # UV obligatoires
    buf.set_editor_property('vertex_colors', cols)
    unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, buf)
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    if EAL.does_asset_exist(path):
        sm = unreal.load_asset(path)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
            dm, sm, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
    else:
        unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
            dm, path, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
        sm = unreal.load_asset(path)
    sm.set_material(0, mat)
    EAL.save_asset(path, only_if_is_dirty=False)
    return sm


NB = [0]


def poser(m, x, y, z, echelle=(1, 1, 1), yaw=0.0, mat=None, dossier='Habillage', pitch=0.0, ombre=True):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x, y, z), rot(pitch, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(m)
    a.set_actor_scale3d(V(*echelle))
    if mat:
        c.set_material(0, mat)
    c.set_collision_profile_name('NoCollision')
    c.set_editor_property('can_ever_affect_navigation', False)
    c.set_editor_property('cast_shadow', ombre)
    NB[0] += 1
    a.set_actor_label('Hab_%04d' % NB[0])
    a.set_folder_path(dossier)
    a.set_editor_property('tags', ['Habillage'])
    return a


def terrain(nom, x0, y0, x1, y1, pas, hauteur, mat, roche=None):
    """grille (cm, X = nord, Y = est). roche(x, y, pente) -> 0 (sol) .. 1 (paroi)."""
    nx, ny = int((x1 - x0) / pas), int((y1 - y0) / pas)
    H = [[hauteur(x0 + i * pas, y0 + j * pas) for i in range(nx + 1)] for j in range(ny + 1)]
    verts, tris, cols = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * pas, y0 + j * pas
            verts.append(V(x, y, H[j][i]))
            gx = (H[j][min(nx, i + 1)] - H[j][max(0, i - 1)]) / (2 * pas)
            gy = (H[min(ny, j + 1)][i] - H[max(0, j - 1)][i]) / (2 * pas)
            r = doux((math.hypot(gx, gy) - 0.45) / 0.5)
            cols.append(unreal.LinearColor(r, 0, 0, 1))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            b, c, d = a + 1, a + nx + 1, a + nx + 2
            tris.append(unreal.IntVector(a, c, b))
            tris.append(unreal.IntVector(b, c, d))
    poser(fabrique(nom, verts, tris, cols, mat), 0, 0, 0, dossier='Habillage/Terrain')

    def h_en(x, y):
        i = max(0, min(nx, int(round((x - x0) / pas))))
        j = max(0, min(ny, int(round((y - y0) / pas))))
        return H[j][i]
    return h_en


PEAU = {}


def prop(nom, x, y, z, h, yaw=None, pitch=0.0, veg=False):
    m = unreal.load_asset('/Game/Art/_V2/%s/SM_Prop_%s_V2' % ('Vegetation' if veg else 'Props', nom))
    bb = m.get_bounding_box()
    k = h / (bb.max.z - bb.min.z)
    a = poser(m, x, y, z - bb.min.z * k - 10, (k, k, k), random.uniform(0, 360) if yaw is None else yaw,
              dossier='Habillage/Props', pitch=pitch)
    for prefixe, mat in PEAU.items():
        if nom.startswith(prefixe):
            for i in range(a.static_mesh_component.get_num_materials()):
                a.static_mesh_component.set_material(i, mat)
    return a


def peaux(roche, bois):
    PEAU.clear()
    PEAU.update({'Roche': roche, 'Amas': roche, 'Menhir': roche, 'Arbre': bois, 'Souche': bois})


def semer(noms, n, x0, y0, x1, y1, couloirs, h_en, dmin, dmax, h0, h1, veg=False, graine=1, sol_min=None):
    """n props hors des chemins, entre dmin et dmax (cm) de leur bord, poses sur le terrain."""
    random.seed(graine)
    poses = essais = 0
    while poses < n and essais < n * 80:
        essais += 1
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        d = couloirs.en(x, y)[0]
        if not dmin <= d <= dmax:
            continue
        z = h_en(x, y)
        if sol_min is not None and z < sol_min:
            continue
        prop(random.choice(noms), x, y, z, random.uniform(h0, h1), veg=veg)
        poses += 1


PALMIER = []


def palmier(x, y, z, h):
    """tronc courbe + 7 palmes (maillages crees une fois)."""
    base = '/Game/Art/Horizon/SM_Palmier_'
    if not PALMIER:
        PALMIER.append(1)
        def lisse(nom, verts, tris, mat):
            return fabrique(nom, verts, tris, [unreal.LinearColor(1, 1, 1, 1)] * len(verts), mat)
        verts, tris, k, n = [], [], 8, 10
        for i in range(n + 1):
            t = i / n
            r = 42.0 * (1 - 0.45 * t) * (1.0 if i % 2 else 1.18)
            for j in range(k):
                a = 2 * math.pi * j / k
                verts.append(V(120.0 * t * t + r * math.cos(a), r * math.sin(a), 600.0 * t))
        for i in range(n):
            for j in range(k):
                a, b = i * k + j, i * k + (j + 1) % k
                tris += [unreal.IntVector(a, a + k, b), unreal.IntVector(b, a + k, b + k)]
        lisse('SM_Palmier_Tronc', verts, tris, unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Bois'))
        verts, tris, seg = [], [], 8
        for f in range(11):
            a = 2 * math.pi * f / 11
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            dep = len(verts)
            for i in range(seg + 1):
                t = i / seg
                r, hz = 360.0 * t, 600.0 + (170.0 if f % 2 else 90.0) * math.sin(math.pi * t * 0.8) - 120.0 * t * t
                lg = 95.0 * math.sin(math.pi * (0.08 + 0.92 * t)) + 4
                for s in (-1, 0, 1):
                    verts.append(V(120.0 + u[0] * r + v[0] * lg * s, u[1] * r + v[1] * lg * s, hz - 25.0 * abs(s)))
            for i in range(seg):
                for s in (0, 1):
                    p, q = dep + i * 3 + s, dep + (i + 1) * 3 + s
                    for tri in ((p, q, p + 1), (p + 1, q, q + 1)):
                        tris += [unreal.IntVector(*tri), unreal.IntVector(tri[0], tri[2], tri[1])]
        vert = '/Game/Maps/Test/GB_Materials/MI_GB_ManaFeuilles'
        lisse('SM_Palmier_Palmes', verts, tris, unreal.load_asset(vert))
    yaw, k = random.uniform(0, 360), h / 700.0
    for nom in ('Tronc', 'Palmes'):
        poser(unreal.load_asset(base + nom), x, y, z - 10, (k, k, k), yaw, dossier='Habillage/Props')


def acteurs(*prefixes):
    for a in list(eas.get_all_level_actors()):
        f = str(a.get_folder_path())
        if any(f == p or f.startswith(p + '/') for p in prefixes):
            yield a


def teindre(mat, *prefixes):
    for a in acteurs(*prefixes):
        if isinstance(a, unreal.StaticMeshActor):
            a.static_mesh_component.set_material(0, mat)


def cacher(*prefixes):
    """invisible, collision gardee."""
    for a in acteurs(*prefixes):
        if isinstance(a, unreal.StaticMeshActor):
            a.static_mesh_component.set_visibility(False)
            a.static_mesh_component.set_editor_property('cast_shadow', False)


def boites(dossier):
    """(x, y, z bas, lx, ly, h, yaw) des blocs d'un dossier du greybox."""
    for a in acteurs(dossier):
        p, s = a.get_actor_location(), a.get_actor_scale3d()
        yield p.x, p.y, p.z - s.z * 50, s.x * 100, s.y * 100, s.z * 100, a.get_actor_rotation().yaw


def M(x, y):
    """plan (m) -> UE (cm)."""
    return y * 100.0, x * 100.0


# ---------------------------------------------------------------- cartes
def c3(paths, C):
    peaux(terrain_mi('Peau_Basalte', 'Basalte', 'Basalte', (1.2, 1.1, 1.15)),
          terrain_mi('Peau_Brule', 'Basalte', 'Basalte', (0.6, 0.5, 0.45)))
    sol = sol_mi('Sol_Cendre', 'Cendre')
    teindre(sol, 'Sols')
    teindre(sol_mi('Sol_BasalteFond', 'Basalte'), 'Fond')
    teindre(terrain_mi('Roche_Porte', 'Basalte', 'Basalte', (0.7, 0.6, 0.8)), 'PorteVolcan')
    cacher('Murs', 'Decor', 'ZonesMob', 'Horizon')
    lave = lambda x, y: 18000 <= y <= 56000 and 28600 <= x <= 31200
    co = Couloirs(paths, {'*': 350.0, 'R1_Pont': 0.0, 'R2': 200.0, 'Grotte': 900.0, 'Porte_Volcan': 1200.0},
                  ignore=lambda nom, x, y: nom == 'R1_Pont' and lave(x, y))

    def hauteur(x, y):
        d, zin, z, w = co.en(x, y)
        est = y / 100.0
        if zin is not None:
            h = zin - 30
        else:
            h = z - 30 + w * doux((d - 160) / 300.0) + (bruit(x / 700, y / 700) - 0.4) * 300 * doux((d - 200) / 600.0)
            pays = (-700 if est < 95 else doux((est - 110) / 420.0) * 3800 + (bruit(x / 5000, y / 5000) - 0.3) * 1500)
            if est > 560:
                pays += (est - 560) * 30
            h += (pays - h) * doux((d - 1200) / 4000.0)
        if est < 100:                         # la mer
            h = min(h, -600 + max(0.0, est - 80) * 30) if zin is None else h
        if lave(x, y):
            h = min(h, 300.0)
        return h

    h_en = terrain('SM_Terrain_C3', -8000, 5000, 64000, 75000, 200.0, hauteur,
                   terrain_mi('Terrain_C3', 'Cendre', 'Basalte'))
    basalte = unreal.load_asset(GR + '/MI_Roche_Porte')
    for t in (0.3, 0.5, 0.7):            # piles du pont de basalte
        x, y = M(260 - 5 * t, 190 + 224 * t)
        if lave(x, y):
            poser(CUBE, x, y, 700, (3, 3, 12), 0, basalte, 'Habillage/Terrain')
    semer(['ArbreMortA', 'ArbreMortB'], 45, 14000, 20000, 24000, 33000, co, h_en, 180, 2200, 500, 900, True, 3)
    semer(['ArbreMortA', 'ArbreMortB'], 60, 0, 10000, 55000, 50000, co, h_en, 250, 4000, 350, 800, True, 4, 0)
    semer(['RocheGrosse'], 130, 0, 9500, 57000, 52000, co, h_en, 220, 2500, 200, 650, False, 5, -100)
    semer(['RocheMoyenne', 'AmasPierres'], 160, 0, 9500, 57000, 52000, co, h_en, 120, 900, 60, 180, False, 6, -100)
    semer(['Souche'], 25, 15000, 20000, 25000, 33000, co, h_en, 100, 1200, 80, 150, False, 7)
    x, y = M(474, 410)
    prop('ArcheRuine', x - 0, y - 800, 2400, 1100, yaw=90)
    prop('TorchePied', *M(466, 402), 2400, 220)
    prop('TorchePied', *M(466, 418), 2400, 220)


def c4a(paths, C):
    peaux(terrain_mi('Peau_Ocre', 'RocheOcre', 'RocheOcre', (0.95, 0.9, 0.85)),
          terrain_mi('Peau_Sec', 'TerreOcre', 'TerreOcre', (0.45, 0.35, 0.28)))
    teindre(sol_mi('Sol_Ocre', 'TerreOcre'), 'Sols', 'Fond')
    teindre(terrain_mi('Roche_Arche', 'RocheOcre', 'RocheOcre'), 'Arches')
    cacher('Murs', 'ZonesMob')
    co = Couloirs(paths, {'Entree': 1100.0, 'Voie_Haute': 600.0, 'Voie_Basse': 1500.0, 'Sortie': 700.0,
                          'Scorpion': 900.0, 'R1': 1300.0})
    belv = M(240, 405)

    def hauteur(x, y):
        d, zin, z, w = co.en(x, y)
        if zin is not None:
            return zin - 30
        w *= 0.1 + 0.9 * doux((math.hypot(x - belv[0], y - belv[1]) - 2000) / 2500.0)
        cran = 200.0 * round((bruit(x / 2600, y / 2600) - 0.5) * 6)         # mesas en gradins
        h = z - 30 + w * doux((d - 160) / 250.0) + cran * doux((d - 500) / 900.0)
        nord = doux((x - 41500) / 2500.0) * doux((d - 250) / 800.0)          # vue degagee depuis le belvedere
        return h * (1 - nord) - 100 * nord

    h_en = terrain('SM_Terrain_C4a', -6000, -6000, 52000, 56000, 200.0, hauteur,
                   terrain_mi('Terrain_C4a', 'TerreOcre', 'RocheOcre'))
    semer(['RocheGrosse'], 40, 0, 0, 45000, 50000, co, h_en, 200, 1800, 200, 600, False, 3)
    semer(['RocheMoyenne', 'AmasPierres'], 100, 0, 0, 45000, 50000, co, h_en, 80, 500, 50, 160, False, 4)
    semer(['ArbreMortA'], 14, 27000, 21000, 37000, 33000, co, h_en, 150, 900, 300, 500, True, 5)
    for dx, dy, h in ((-9, 4, 420), (9, 7, 300), (-7, 11, 180)):
        prop('PilierBrise', *M(240 + dx, 405 + dy), 4000, h)
    random.seed(8)
    for dx, dy in ((-11, -6), (-6, 12), (12, -3)):
        palmier(*M(265 + dx, 325 + dy), 2400, random.uniform(500, 700))


def c4b(paths, C):
    peaux(terrain_mi('Peau_Gres', 'RocheOcre', 'RocheOcre', (1.15, 1.1, 1.0)),
          terrain_mi('Peau_Sec', 'TerreOcre', 'TerreOcre', (0.45, 0.35, 0.28)))
    sable = sol_mi('Sol_Sable', 'Sable', (1.0, 1.08, 1.2), 900.0)
    teindre(sable, 'Fond')
    teindre(terrain_mi('Roche_Imperial', 'Pierre', 'Pierre', (0.45, 0.4, 0.6)), 'Murs', 'Tours')
    teindre(terrain_mi('Roche_Horizon', 'Pierre', 'Pierre', (0.3, 0.27, 0.45)), 'Horizon/Capitale')
    teindre(sol_mi('Sol_Piste', 'Sable', (0.72, 0.72, 0.75), 500.0), 'Traces')
    dunes = [(a.get_actor_location(), a.get_actor_scale3d()) for a in acteurs('Dunes')]
    cacher('Dunes', 'ZonesMob', 'Mats', 'Caravane', 'Ruines')
    co = Couloirs(paths, {})

    def hauteur(x, y):
        h = -4.0
        for p, s in dunes:                    # meme forme que les cones de collision du greybox
            r = math.hypot((x - p.x) / (s.x * 50), (y - p.y) / (s.y * 50))
            if r < 1:
                h = max(h, s.z * 100 * (1 - r))
        loin = doux(max(-x, x - 40000, y - 55000, 0) / 6000.0)
        h += loin * (bruit(x / 3500, y / 3500) * 1400)
        if y < 3200:
            h = -600 if y < 2600 else h
        return h

    h_en = terrain('SM_Terrain_C4b', -12000, 1500, 52000, 70000, 250.0, hauteur,
                   instance('Terrain_C4b', maitre_terrain(), {'TexSol': 'Sable', 'TexRoche': 'Sable'},
                            {'TileSol': 900.0}, (1.0, 1.08, 1.2)))
    random.seed(9)
    semer(['RocheMoyenne', 'AmasPierres'], 90, 500, 4000, 39500, 54000, co, h_en, 500, 6000, 50, 180, False, 3)
    semer(['ArbreMortA', 'ArbreMortB'], 14, 500, 4000, 39500, 54000, co, h_en, 800, 6000, 200, 420, True, 4)
    semer(['RocheGrosse'], 25, -6000, 56000, 46000, 68000, co, h_en, 1000, 90000, 500, 1500, False, 5)
    for i, (x, y, z, lx, ly, h, yaw) in enumerate(boites('Caravane')):
        prop('CharretteCassee' if i != 1 else 'CaisseBrisee', x, y, z, 220 if i != 1 else 130, yaw=yaw)
        prop('Caisse', x + 250, y - 180, z, 90)
        prop('Tonneau', x - 220, y + 200, z, 110)
    for i, (x, y, z, lx, ly, h, yaw) in enumerate(boites('Ruines')):
        prop(('PilierIntact', 'MurRuine', 'PilierEnfoui', 'StatueUsee')[i % 4], x, y, z, max(h, 300), yaw=i * 50)
        prop('PilierBrise', x + 500, y + 300, z, 260)
    for x, y, z, lx, ly, h, yaw in boites('Mats'):
        prop('Menhir', x, y, z, h * 0.55, yaw=0)
        poser(CUBE, x, y, z + h * 0.8, (0.25, 0.25, h / 200.0), 0, unreal.load_asset(GR + '/MI_Roche_Imperial'))
        poser(CUBE, x, y + 130, z + h - 120, (0.08, 2.4, 1.4), 0,
              unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Lave'), 'Habillage/Props', ombre=False)
    for x, y in ((165, 280), (270, 370), (165, 370), (270, 280)):          # camp a l'interieur du poste
        ux, uy = M(x * C['sx'], y * C['sy'])
        if co.en(ux, uy)[0] > 250:
            prop('TenteLambeaux', ux, uy, 0, 320)
            prop('TorchePied', ux + 350, uy, 0, 230)
            prop('Caisse', ux - 300, uy + 150, 0, 100)
    ux, uy = M(350 * C['sx'], 225 * C['sy'])                                # oasis
    random.seed(10)
    for dx, dy in ((-900, -500), (-600, -900), (800, 600), (-1100, 300), (500, 1000), (1000, -700)):
        palmier(ux + dx, uy + dy, 0, random.uniform(550, 800))
    poser(CUBE, ux - 900, uy - 900, -46, (6, 8, 1.0), 25,
          unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Mer'), 'Habillage/Props', ombre=False)


def c5(paths, C):
    peaux(terrain_mi('Peau_Gres', 'RocheOcre', 'RocheOcre', (1.15, 1.1, 1.0)),
          terrain_mi('Peau_Sec', 'TerreOcre', 'TerreOcre', (0.45, 0.35, 0.28)))
    teindre(sol_mi('Sol_Sable', 'Sable', (1.0, 1.08, 1.2), 900.0), 'Fond')
    teindre(sol_mi('Sol_Rue', 'Sable', (0.75, 0.74, 0.75), 500.0), 'Traces')
    teindre(sol_mi('Sol_Bois', 'TerreChemin', (0.55, 0.4, 0.3), 200.0), 'Quai')
    adobe = [terrain_mi('Adobe_%s' % n, 'Adobe', 'Adobe', t) for n, t in
             (('Clair', (1.15, 1.05, 0.95)), ('Base', (1, 0.92, 0.85)), ('Rose', (1.05, 0.8, 0.7)))]
    teindre(adobe[1], 'Murs', 'Repos')
    teindre(terrain_mi('Roche_Imperial', 'Pierre', 'Pierre', (0.45, 0.4, 0.6)), 'Entrepot', 'PorteVillage')
    cacher('ZonesMob')
    bois = unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Bois')
    toiles = [unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_' + n) for n in ('Lave', 'Mer', 'Ocre')]
    toiles[0] = sol_mi('Toile_Rouge', 'Adobe', (0.9, 0.2, 0.15), 200.0)
    co = Couloirs(paths, {})
    random.seed(11)
    maisons = list(acteurs('Maisons', 'Repos'))
    for i, a in enumerate(maisons):
        p, s, yaw = a.get_actor_location(), a.get_actor_scale3d(), a.get_actor_rotation().yaw
        a.static_mesh_component.set_material(0, adobe[i % 3])
        haut = p.z + s.z * 50
        cy, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

        def loc(dx, dy):
            return p.x + dx * cy - dy * sy_, p.y + dx * sy_ + dy * cy

        for dx, dy, lx, ly in ((s.x * 50, 0, 0.3, s.y), (-s.x * 50, 0, 0.3, s.y), (0, s.y * 50, s.x, 0.3),
                               (0, -s.y * 50, s.x, 0.3)):                    # acroteres
            x, y = loc(dx, dy)
            poser(CUBE, x, y, haut + 20, (lx + 0.3, ly + 0.3, 0.45), yaw, adobe[(i + 1) % 3])
        cote = -1 if p.x > 17500 else 1                                        # porte vers la rue principale
        x, y = loc(cote * (s.x * 50 + 3), 0)
        poser(CUBE, x, y, 130, (0.12, 1.4, 2.6), yaw, bois)
        for dy in (-s.y * 28, s.y * 28):
            x, y = loc(cote * (s.x * 50 + 3), dy)
            poser(CUBE, x, y, 230, (0.12, 0.9, 0.9), yaw, bois)
        if i % 2 == 0:
            x, y = loc(cote * (s.x * 50 + 110), 0)
            if co.en(x, y)[0] > 150:
                poser(CUBE, x, y, 290, (2.3, s.y * 0.7, 0.07), yaw, toiles[i % 3], pitch=-cote * 12)
        if i % 3 == 0:
            x, y = loc(cote * (s.x * 50 + 90), s.y * 40)
            if co.en(x, y)[0] > 100:
                prop(random.choice(['Tonneau', 'Caisse', 'TasFoin']), x, y, 0, random.uniform(90, 130))
    semer(['RocheMoyenne', 'AmasPierres'], 50, 500, 39000, 35000, 50000, co, lambda x, y: 0, 400, 9000, 50, 180,
          False, 3)
    random.seed(12)
    n = essais = 0
    while n < 30 and essais < 3000:
        essais += 1
        x, y = random.uniform(1500, 33000), random.uniform(10800, 38500)
        if co.en(x, y)[0] > 200 and all(
                math.hypot(x - a.get_actor_location().x, y - a.get_actor_location().y) >
                max(a.get_actor_scale3d().x, a.get_actor_scale3d().y) * 60 + 200 for a in maisons):
            palmier(x, y, 0, random.uniform(500, 850))
            n += 1
    for x, y in ((244, 96), (258, 96)):
        ux, uy = M(x, y)
        poser(CUBE, ux, uy, 280, (3.0, 4.6, 0.07), 0, toiles[0], 'Habillage/Props', pitch=8)
        for dy in (-200, 200):
            poser(CUBE, ux, uy + dy, 140, (0.15, 0.15, 2.8), 0, bois)
        prop('Caisse', ux - 250, uy, 0, 80)
    prop('Panneau', *M(392, 160), 0, 250, yaw=0)
    prop('Brasero', *M(292, 188), 0, 160)
    prop('Caisse', *M(112, 175), 0, 110)
    prop('Tonneau', *M(115, 156), 0, 120)


RESULT = {}
for nom in CARTES:
    src = '/Game/Maps/Test/L_%s_Greybox' % nom
    dst = '/Game/Maps/Test/L_%s_Habille' % nom
    les.load_level(src)
    assert unreal.EditorLoadingAndSavingUtils.save_map(ues.get_editor_world(), dst)
    les.load_level(dst)
    paths, C = donnees(nom)
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.TextRenderActor):
            a.set_actor_hidden_in_game(True)
            a.set_is_temporarily_hidden_in_editor(False)
    NB[0] = 0
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.SkyLight):
            a.light_component.set_intensity(6.0 if nom == 'C5' else 3.0 if nom == 'C3' else 2.2)
        if isinstance(a, unreal.DirectionalLight) and nom in ('C4b', 'C5'):
            a.light_component.set_intensity(7.0)
            if nom == 'C5':
                a.set_actor_rotation(rot(-30, 100), False)
    {'C3': c3, 'C4a': c4a, 'C4b': c4b, 'C5': c5}[nom](paths, C)
    les.save_current_level()
    RESULT[nom] = {'poses': NB[0]}
RESULT

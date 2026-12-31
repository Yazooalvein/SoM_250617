"""MAP-Mines -- version organique et habillee du puits devore.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
1. Rejoue greybox_puits.py dans /Game/Maps/Test/L_Puits_Organique (meme gameplay, memes passages ; greybox intact).
2. Remplace chaque volume du greybox par un volume subdivise, deforme par UN champ de bruit en coordonnees monde
   (les volumes voisins bougent ensemble : pas de nouveau jour). Les sols restent exacts.
3. Habille : etais, rails, torches, rochers, stalactites, cristaux, sable ; lumieres de grotte.
Apres execution, relancer 'RebuildNavigation' et sauvegarder : la reconstruction lancee par le script finit trop tot.
"""
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DIR = '/Game/Maps/Test/Puits'
MAP_ORG = '/Game/Maps/Test/L_Puits_Organique'
src = open(PROJ + 'Outils/greybox_puits.py', encoding='utf-8').read()
src = src.replace("'/Game/Maps/Test/L_Test_Puits'", "'%s'" % MAP_ORG)
g = {'unreal': unreal}
exec(src, g)
assert g['MAP'] == MAP_ORG

eas, les, EAL, V, mesh, pt, z_de = [g[k] for k in ('eas', 'les', 'EAL', 'V', 'mesh', 'pt', 'z_de')]


def rot(pitch=0.0, yaw=0.0, roll=0.0):
    return unreal.Rotator(pitch=pitch, yaw=yaw, roll=roll)
CUBE, CYL, TERRE, FIN, z_rampe, BALCONS = [g[k] for k in ('CUBE', 'CYL', 'TERRE', 'FIN', 'z_rampe', 'BALCONS')]
CONE = unreal.load_asset('/Engine/BasicShapes/Cone')
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
world = g['ues'].get_editor_world()
random.seed(31)

P = unreal.GeometryScript_Primitives
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits
LST = unreal.GeometryScript_List
# bruit, doux, positions : repris des souterrains organiques
SOUT = open(PROJ + 'Outils/organique_souterrain.py', encoding='utf-8').read()
exec(SOUT[SOUT.index('def bruit('):SOUT.index('def seg(')])
exec(SOUT[SOUT.index('def positions('):SOUT.index('def volume(')])

if not EAL.does_directory_exist(DIR):
    EAL.make_directory(DIR)
for p in EAL.list_assets(DIR):
    EAL.delete_asset(p)


# ---------------------------------------------------------------- matieres
def roche_mi(nom, sol, roche, teinte):
    mi = AT.create_asset(nom, DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, unreal.load_asset('/Game/Art/Ground/M_Terrain_A1'))
    for k, t in (('TexSol', sol), ('TexRoche', roche)):
        MEL.set_material_instance_texture_parameter_value(mi, k, unreal.load_asset('/Game/Art/Ground/T_Ground_' + t))
    MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*teinte))
    EAL.save_loaded_asset(mi)
    return mi


def mi_simple(nom, couleur, emissif=0.0):
    m = AT.create_asset(nom, DIR, unreal.Material, unreal.MaterialFactoryNew())
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property('constant', unreal.LinearColor(*couleur))
    MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR)
    if emissif:
        k = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 200)
        k.set_editor_property('const_b', emissif)
        MEL.connect_material_expressions(c, '', k, 'A')
        MEL.connect_material_property(k, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


MI_HAUT = roche_mi('MI_Puits_Haut', 'Cendre', 'RocheOcre', (0.42, 0.38, 0.4, 1))
MI_BAS = roche_mi('MI_Puits_Bas', 'Cendre', 'Basalte', (0.85, 0.78, 0.72, 1))
MI_ANTRE = roche_mi('MI_Puits_Antre', 'Basalte', 'Basalte', (0.72, 0.6, 0.9, 1))
MI_PAROI = roche_mi('MI_Puits_Paroi', 'Cendre', 'Basalte', (1.0, 0.88, 0.85, 1))
BOIS = mi_simple('M_Puits_Bois', (0.12, 0.065, 0.03, 1))
FER = mi_simple('M_Puits_Fer', (0.05, 0.05, 0.055, 1))
CRISTAL = mi_simple('M_Puits_Cristal', (0.7, 0.25, 1.0, 1), 4.0)
ROC = unreal.load_asset('/Game/Art/Ground/MI_Peau_Basalte')
SABLE = unreal.load_asset('/Game/Art/Ground/MI_Sol_Sable')


# ---------------------------------------------------------------- roche
def sol_sous(x, y, z):
    """sol le plus haut sous le point (cm) : le bruit s'efface a son voisinage."""
    r, a = math.hypot(x, y), math.degrees(math.atan2(y, x)) % 360
    sols = [0.0]
    if r > 1150:
        sols += [z_de(a + 360 * k) for k in range(3) if a + 360 * k <= FIN]
    if r > 2850 and (a >= 280 or a <= 4):
        sols.append(z_rampe(a if a >= 280 else 360 + a))
    if r > 2500 and abs((a - 7.5 + 180) % 360 - 180) < 12:
        sols.append(5800.0)
    dessous = [s for s in sols if s <= z + 130]
    return max(dessous) if dessous else z - 900.0


def champ(x, y, z):
    """position -> position deformee."""
    k = doux((z - sol_sous(x, y, z) - 70.0) / 180.0)

    def b(ech, dec):
        return (bruit((x + z * 0.71) / ech + dec, (y - z * 0.53) / ech + dec * 1.7) - 0.5) * 2
    dx = k * (120 * b(620.0, 3.1) + 45 * b(210.0, 11.0))
    dy = k * (120 * b(620.0, 17.3) + 45 * b(210.0, 29.0))
    dz = k * (110 * b(700.0, 41.0) + 40 * b(240.0, 53.0))
    return V(x + dx, y + dy, z + dz)


def colonnes(q):
    r, a = math.hypot(q.x, q.y), math.atan2(q.y, q.x)
    d = 90.0 * (bruit(math.cos(a) * 9.0 + q.z / 2600.0, math.sin(a) * 9.0) - 0.5) * 2
    return V(q.x * (r + d) / r, q.y * (r + d) / r, q.z)


def forme_boite(a):
    """volume subdivise equivalent au cube (ou au disque) du greybox -> (maillage, couleurs)."""
    c = a.static_mesh_component
    disque = c.static_mesh == CYL
    sol = c.get_material(0) == TERRE
    paroi_puits = str(a.get_folder_path()) == 'Puits'
    if paroi_puits:                      # plus epaisse et un peu en retrait : plus de lames aux bords des ouvertures
        s0, l0 = a.get_actor_scale3d(), a.get_actor_location()
        r0 = math.hypot(l0.x, l0.y)
        a.set_actor_scale3d(V(s0.x, 1.6, s0.z))
        a.set_actor_location(V(l0.x * (r0 - 20) / r0, l0.y * (r0 - 20) / r0, l0.z), False, False)
    t, s = a.get_actor_transform(), a.get_actor_scale3d()
    pas = [max(1, min(48, int(math.ceil(v * 100.0 / 90.0)))) for v in (s.x, s.y, s.z)]
    m = unreal.DynamicMesh()
    P.append_box(m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 100.0, 100.0, 100.0, *pas)
    pts, cols = [], []
    for p in positions(m):
        u, v, w = p.x / 100.0, p.y / 100.0, p.z / 100.0
        if disque:
            r, ang = max(abs(u), abs(v)), math.atan2(v, u)
            u, v = math.cos(ang) * r, math.sin(ang) * r
        q = unreal.MathLibrary.transform_location(t, V(u * 100.0, v * 100.0, (w - 0.5) * 100.0))
        if paroi_puits:
            q = colonnes(q)
        q = champ(q.x, q.y, q.z)
        if paroi_puits:                  # relief borne : ni dans les galeries, ni sur le passage au fond de l'antre
            r_ = math.hypot(q.x, q.y)
            k_ = max(1560.0 if q.z > 700 else 1690.0, min(1880.0, r_)) / r_
            q = V(q.x * k_, q.y * k_, q.z)
        pts.append(q)
        col = 0.0 if sol and w > 0.99 else 1.0
        cols.append(unreal.LinearColor(col, col, col, 1))
    ME.set_all_mesh_vertex_positions(m, LST.convert_array_to_vector_list(pts))
    return m, cols


def statique(nom, m, cols=None):
    if cols:
        unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(m, LST.convert_array_to_color_list(cols))
    opt = unreal.GeometryScriptSplitNormalsOptions()
    opt.set_editor_property('opening_angle_deg', 50.0)
    unreal.GeometryScript_Normals.compute_split_normals(m, opt, unreal.GeometryScriptCalculateNormalsOptions())
    o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    o.set_editor_property('enable_nanite', False)
    o.set_editor_property('enable_collision', True)
    o.set_editor_property('collision_mode', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    chemin = DIR + '/' + nom
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(m, chemin, o)
    sm = unreal.load_asset(chemin)
    EAL.save_loaded_asset(sm)
    return sm


def poser(sm, dossier, label, mat):
    a = eas.spawn_actor_from_object(sm, V(0, 0, 0))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(label)
    a.set_folder_path(dossier)
    return a


lots, a_detruire = {}, []
for a in list(eas.get_all_level_actors()):
    dossier = str(a.get_folder_path())
    nom_classe = a.get_class().get_name()
    if nom_classe in ('TextRenderActor', 'DirectionalLight', 'SkyLight', 'SkyAtmosphere', 'PointLight'):
        a_detruire.append(a)
        continue
    if nom_classe != 'StaticMeshActor' or dossier.split('/')[0] in ('Passages', 'Gameplay'):
        continue
    if dossier.startswith('Reperes') or a.get_actor_label().startswith('Antre/Sable') or a.tags:
        a_detruire.append(a)
        continue
    m, cols = forme_boite(a)
    z = a.get_actor_location().z
    cle = 'Paroi' if dossier == 'Puits' else 'Antre' if z < 900 else 'Bas' if z < 3400 else 'Haut'
    cle = (cle, int((math.degrees(math.atan2(a.get_actor_location().y, a.get_actor_location().x)) % 360) // 60))
    total, couleurs = lots.setdefault(cle, (unreal.DynamicMesh(), []))
    ME.append_mesh(total, m, unreal.Transform())
    couleurs.extend(cols)
    a_detruire.append(a)
for a in a_detruire:
    eas.destroy_actor(a)

for (zone, secteur), (total, couleurs) in sorted(lots.items()):
    nom = 'SM_Puits_%s_%d' % (zone, secteur)
    poser(statique(nom, total, couleurs), 'Roche/' + zone, nom,
          {'Antre': MI_ANTRE, 'Bas': MI_BAS, 'Haut': MI_HAUT, 'Paroi': MI_PAROI}[zone])

# tas de sable : dome bas, meme etiquette que le greybox (amortit la chute)
m = unreal.DynamicMesh()
P.append_box(m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 100.0, 100.0, 100.0, 18, 18, 1)
pts = []
for p in positions(m):
    r, ang = max(abs(p.x), abs(p.y)) / 50.0, math.atan2(p.y, p.x)
    d = r * (620.0 + 110.0 * (bruit(math.cos(ang) * 2.5, math.sin(ang) * 2.5) - 0.5) * 2)
    haut = 75.0 * (1 - r * r) + 12.0 * bruit(p.x / 9.0, p.y / 9.0) * (1 - r)
    pts.append(V(d * math.cos(ang), 950.0 + d * math.sin(ang), haut if p.z > 50 else -30.0))
ME.set_all_mesh_vertex_positions(m, LST.convert_array_to_vector_list(pts))
tas = poser(statique('SM_Puits_Sable', m), 'Roche/Antre', 'Tas_Sable', SABLE)
tas.tags = ['AmortiChute']


# ---------------------------------------------------------------- habillage
def prop(dossier, nom, loc, h, yaw=None, mat=None, roll=0.0, collide=False):
    """accessoire V2 pose base a loc, hauteur h (cm)."""
    sm = unreal.load_asset('/Game/Art/_V2/Props/SM_Prop_%s_V2' % nom)
    bb = sm.get_bounding_box()
    k = h / (bb.max.z - bb.min.z)
    z = loc[2] + bb.max.z * k if roll else loc[2] - bb.min.z * k - 5
    a = eas.spawn_actor_from_object(sm, V(loc[0], loc[1], z),
                                    rot(0, random.uniform(0, 360) if yaw is None else yaw, roll))
    a.set_actor_scale3d(V(k, k, k))
    c = a.static_mesh_component
    if mat:
        for i in range(c.get_num_materials()):
            c.set_material(i, mat)
    if not collide:
        c.set_collision_profile_name('NoCollision')
        c.set_editor_property('can_ever_affect_navigation', False)
    a.set_folder_path('Decor/' + dossier)
    return a


def forme(dossier, m, loc, dim, yaw=0.0, mat=BOIS, pitch=0.0, roll=0.0):
    a = mesh('Decor/' + dossier, m, loc, dim, rot(pitch, yaw), mat)
    a.set_actor_rotation(rot(pitch, yaw, roll), False)
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.static_mesh_component.set_editor_property('can_ever_affect_navigation', False)
    return a


def lumiere(loc, force, portee, couleur=(1.0, 0.58, 0.25), ombres=False):
    li = eas.spawn_actor_from_class(unreal.PointLight, V(*loc))
    c = li.point_light_component
    c.set_editor_property('intensity', force)
    c.set_editor_property('attenuation_radius', portee)
    c.set_editor_property('cast_shadows', ombres)
    c.set_light_color(unreal.LinearColor(couleur[0], couleur[1], couleur[2], 1))
    li.set_folder_path('Lumieres')


def ouvert(t):
    return any(a - 0.1 <= t <= b + 0.1 for a, b, _ in BALCONS)


# galeries : etais, torches, rochers au pied de la paroi exterieure, stalactites, rails
i, t = 0, 18.0
while t < FIN - 8:
    z, yaw = z_de(t), t + 90
    for r in (2555.0, 1885.0):
        if r > 2000 or not ouvert(t):
            forme('Etais', CUBE, pt(t, r, z + 280), (0.45, 0.45, 5.8), t, pitch=random.uniform(-3, 3))
    forme('Etais', CUBE, pt(t, 2220, z + 560), (7.2, 0.55, 0.5), t, roll=random.uniform(-3, 3))
    if i % 2 == 0:
        prop('Torches', 'TorcheMurale', pt(t + 1.0, 2515, z + 220), 110, yaw=t + 180)
        lumiere(pt(t + 1.0, 2440, z + 350), 45000.0, 1700.0)
    i, t = i + 1, t + 17.0
t = 5.0
while t < FIN - 5:
    z = z_de(t)
    prop('Rochers', random.choice(('AmasPierres', 'RocheMoyenne')), pt(t, random.uniform(2500, 2580), z),
         random.uniform(70, 170), mat=ROC)
    for _ in range(2):
        h = random.uniform(0.6, 1.7)
        forme('Stalactites', CONE, pt(t + random.uniform(-4, 4), random.uniform(1980, 2500), z + 700 - h * 45),
              (h * 0.45, h * 0.45, h), 0.0, ROC, roll=180.0)
    t += 9.0
for k in range(int((FIN - 6) / 3.0)):
    t0, t1 = 3.0 + 3.0 * k, 6.0 + 3.0 * k
    za, zb, tm = z_de(t0), z_de(t1), (t0 + t1) / 2
    ln = math.radians(3.0) * 2200.0
    pitch = math.degrees(math.atan2(zb - za, ln))
    for r in (2145.0, 2255.0):
        a, b = pt(t0, r, za), pt(t1, r, zb)
        forme('Rails', CUBE, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (za + zb) / 2 + 12),
              (math.dist(a, b) / 100, 0.12, 0.12), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), FER, pitch)
    forme('Rails', CUBE, pt(tm, 2200, (za + zb) / 2 + 5), (1.7, 0.25, 0.08), tm, BOIS)



def maillage(nom, sx, sy, sz, forme, label):
    """boite [-0.5, 0.5]^2 x [0, 1] deformee par forme(u, v, w) -> point monde."""
    m = unreal.DynamicMesh()
    P.append_box(m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 100.0, 100.0, 100.0, sx, sy, sz)
    ME.set_all_mesh_vertex_positions(m, LST.convert_array_to_vector_list(
        [forme(p.x / 100.0, p.y / 100.0, p.z / 100.0) for p in positions(m)]))
    a = poser(statique(nom, m), 'Roche/Paroi', label, MI_PAROI)
    a.static_mesh_component.set_editor_property('can_ever_affect_navigation', False)
    return a


# balcons : encorbellement de roche qui remonte vers la paroi
for n_, (t0, t1, _) in enumerate(BALCONS):
    def console(u, v, w, t0=t0, t1=t1):
        t = (t0 + t1) / 2 + u * (t1 - t0 - 1.0)
        k = v + 0.5                                  # 0 = levre du balcon, 1 = dans la paroi
        r = 1255.0 + k * 575.0
        fond = z_de(t) - 130.0 - (60.0 + 420.0 * k * k) * (1.0 - 1.2 * u * u)
        z = fond + w * (z_de(t) - 85.0 - fond)
        q = V(*pt(t, r, z))
        if w > 0.99:
            return q
        d = 70.0 * (bruit(q.x / 190.0 + q.z / 260.0, q.y / 190.0) - 0.5) * 2
        return V(q.x + d, q.y + d, q.z + d * 0.6)
    maillage('SM_Puits_Console_%d' % n_, 14, 8, 6, console, 'Console_%d' % n_)

# piliers d'un seul tenant, aux angles sans balcon ; ils naissent au-dessus des trous de l'antre
for n_, ang in enumerate((50, 72, 140, 172, 232, 260, 322)):
    base = random.uniform(150, 210)
    def pilier(u, v, w, ang=ang, base=base, n_=n_):
        z = 620.0 + w * (6550.0 - 620.0)
        rr, th = 2 * max(abs(u), abs(v)), math.atan2(v, u)
        ep = base * (0.75 + 0.6 * bruit(z / 650.0, n_ * 7.3)) * (1.0 + 0.3 * (bruit(th * 2.2 + n_, z / 300.0) - 0.5))
        ep *= 0.25 + 0.75 * doux((z - 620.0) / 500.0)          # pied effile
        cx, cy, _ = pt(ang + 3.0 * (bruit(z / 1100.0, n_ * 3.1) - 0.5), 1790.0, z)
        x, y = cx + math.cos(th) * ep * rr, cy + math.sin(th) * ep * rr
        k = min(1.0, 1825.0 / math.hypot(x, y))            # jamais dans les galeries (bord interieur a 1800)
        return V(x * k, y * k, z)
    maillage('SM_Puits_Pilier_%d' % n_, 10, 10, 90, pilier, 'Pilier_%d' % n_)

# antre : rochers et cristaux entre les trous du Jewel, deblais devant chaque trou
for a in g['TROUS_ANTRE']:
    for d in (-11, 11):
        prop('Antre', 'RocheMoyenne', pt(a + d, 1660, 0), random.uniform(160, 300), mat=ROC, collide=True)
    prop('Antre', 'AmasPierres', pt(a + 3, 1560, 0), 70, mat=ROC)
    lumiere(pt(a, 1900, 300), 9000.0, 900.0, (0.6, 0.2, 1.0))
for a in (38, 128, 196, 263, 308):
    for i in range(6):
        h = 3.0 if i == 0 else 1.5
        ang = 2 * math.pi * i / 5
        r = 0 if i == 0 else 90
        x, y, _ = pt(a, 1660, 0)
        forme('Cristaux', CONE, (x + math.cos(ang) * r, y + math.sin(ang) * r, h * 35), (h * 0.28, h * 0.28, h), 0.0,
              CRISTAL, 0.0 if i == 0 else 22 * math.cos(ang), 0.0 if i == 0 else 22 * math.sin(ang))
    lumiere(pt(a, 1560, 260), 22000.0, 1500.0, (0.7, 0.3, 1.0))
# sable : deux braseros pour le voir depuis l'avancee
for x in (-760.0, 760.0):
    prop('Antre', 'Brasero', (x, 950.0, 0.0), 130, collide=True)
    lumiere((x, 950.0, 240.0), 35000.0, 1500.0)

# depot au depart, coffre du fouet, pied des monte-charge
for nom, t, r, h in (('Tonneau', 9, 2480, 110), ('Caisse', 12, 2500, 100), ('CharretteCassee', 195, 2480, 190),
                     ('Caisse', 420, 2500, 100), ('CaisseBrisee', 424, 2470, 80), ('Tonneau', 416, 2510, 110),
                     ('CharretteCassee', 726, 2470, 190), ('Caisse', 770, 2500, 100)):
    prop('Depots', nom, pt(t, r, z_de(t)), h)
lumiere(pt(420, 2400, z_de(420) + 300), 15000.0, 900.0, (0.4, 0.75, 1.0))

# entree et rampe R1
for r in (2900.0, 3500.0, 4050.0):
    for c in (-1, 1):
        a = math.radians(7.5)
        x = r * math.cos(a) - c * 240 * math.sin(a)
        y = r * math.sin(a) + c * 240 * math.cos(a)
        forme('Etais', CUBE, (x, y, 6080.0), (0.45, 0.45, 5.8), 7.5)
    forme('Etais', CUBE, pt(7.5, r, 6370), (0.5, 5.6, 0.5), 7.5)
    lumiere(pt(7.5, r, 6150), 30000.0, 1400.0)
for t in (288, 312, 336):
    lumiere(pt(t, 3200, z_rampe(t) + 420), 30000.0, 1600.0)
    prop('Torches', 'TorcheMurale', pt(t, 3400, z_rampe(t) + 220), 110, yaw=t + 180)

# puits : jour tombant du plafond, halos pour lire la profondeur
li = eas.spawn_actor_from_class(unreal.SpotLight, V(0, 0, 6350), rot(-90))
c = li.spot_light_component
for k, v in (('intensity', 3000000.0), ('attenuation_radius', 8000.0), ('outer_cone_angle', 24.0),
             ('inner_cone_angle', 8.0), ('volumetric_scattering_intensity', 3.0)):
    c.set_editor_property(k, v)
c.set_light_color(unreal.LinearColor(0.65, 0.8, 1.0, 1))
li.set_folder_path('Lumieres')
# puits : halos froids au centre, touches chaudes qui accrochent les piliers
for z in (900, 2400, 3900, 5400):
    lumiere((0, 0, z), 220000.0, 3600.0, (0.6, 0.6, 1.0))
for i_, ang in enumerate((60, 150, 240, 330, 60, 150, 240, 330)):
    lumiere(pt(ang + 45 * (i_ // 4), 1250, 1500 + 620 * i_), 40000.0, 1900.0, (1.0, 0.65, 0.4))

for a in eas.get_all_level_actors():
    if a.get_class().get_name() == 'ExponentialHeightFog':
        fc = a.component
        fc.set_editor_property('fog_density', 0.01)
        fc.set_editor_property('enable_volumetric_fog', True)
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 3000))
ppv.set_editor_property('unbound', True)
s = ppv.get_editor_property('settings')
for k, v in (('override_auto_exposure_min_brightness', True), ('auto_exposure_min_brightness', 8.2),
             ('override_auto_exposure_max_brightness', True), ('auto_exposure_max_brightness', 8.2)):
    s.set_editor_property(k, v)
ppv.set_editor_property('settings', s)
ppv.set_folder_path('Ciel')

# ---------------------------------------------------------------- passages : blocs en rochers, passerelle en bois
rocher = EAL.duplicate_asset('/Game/Art/_V2/Props/SM_Prop_RocheMoyenne_V2', DIR + '/SM_Puits_Bloc')
sml = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
if sml.get_simple_collision_count(rocher) == 0:
    sml.add_simple_collisions(rocher, unreal.ScriptCollisionShapeType.NDOP26)
EAL.save_loaded_asset(rocher)
bb = rocher.get_bounding_box()

# tablier de planches, au gabarit du cube de 1 m qu'il remplace (longueur X), ferrures sur les cotes
m = unreal.DynamicMesh()
bois, fer = unreal.GeometryScriptPrimitiveOptions(), unreal.GeometryScriptPrimitiveOptions()
fer.set_editor_property('material_id', 1)
centre_ = unreal.GeometryScriptPrimitiveOriginMode.CENTER
for i in range(5):
    t = unreal.Transform(location=V(-40.0 + 20.0 * i, random.uniform(-2, 2), 0))
    P.append_box(m, bois, t, 17.0, 100.0, 100.0 - 6 * (i % 2), origin=centre_)
for y in (-44.0, 44.0):
    P.append_box(m, fer, unreal.Transform(location=V(0, y, -10)), 102.0, 4.0, 90.0, origin=centre_)
tablier = statique('SM_Puits_Tablier', m)
sml.add_simple_collisions(tablier, unreal.ScriptCollisionShapeType.BOX)
tablier.get_editor_property('body_setup').set_editor_property(
    'collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_DEFAULT)
EAL.save_loaded_asset(tablier)
for a in eas.get_all_level_actors():
    dossier = str(a.get_folder_path())
    c = a.static_mesh_component if a.get_class().get_name() == 'StaticMeshActor' else None
    if dossier == 'Passages/Mur':
        centre, s = a.get_actor_location(), a.get_actor_scale3d()
        dim = [s.x * 130.0, max(s.y, 1.6) * 130.0, s.z * 130.0]
        k = [dim[0] / (bb.max.x - bb.min.x), dim[1] / (bb.max.y - bb.min.y), dim[2] / (bb.max.z - bb.min.z)]
        c.set_static_mesh(rocher)
        for i in range(c.get_num_materials()):
            c.set_material(i, ROC)
        a.set_actor_scale3d(V(*k))
        a.set_actor_location(V(centre.x, centre.y, centre.z - (bb.min.z + bb.max.z) / 2 * k[2]), False, False)
    elif dossier == 'Passages/Passerelle':
        c.set_static_mesh(tablier)
        c.set_material(0, BOIS)
        c.set_material(1, FER)
    elif a.get_class().get_name().startswith('BP_Shortcut_'):
        porte = a.get_editor_property('DoorMesh')
        porte.set_material(0, BOIS)

unreal.SystemLibrary.execute_console_command(world, 'RebuildNavigation')
les.save_current_level()

# ---------------------------------------------------------------- verification (memes controles que le greybox)
g['TROUS'].clear()
g['BLOQUE'].clear()
g['FUITES'].clear()
code = src[src.index('for off in (-200.0, 0.0, 200.0):'):src.index('BLOQUE = [x for x in BLOQUE')]
exec(code, g)
fuites = src[src.index('yeux = [pt(t, r_de(t)'):src.index('ext = j.get_actor_bounds')]
exec(fuites, g)
passages = set(a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith('Passages'))
bloque = [x for x in g['BLOQUE'] if x[2] != 'R1_Porte' and x[2] not in passages]
RESULT = {'acteurs': len(eas.get_all_level_actors()), 'trous': len(g['TROUS']), 'trous_ex': g['TROUS'][:12],
          'bloque': len(bloque), 'bloque_ex': bloque[:12], 'fuites_total': sum(g['FUITES'].values()),
          'fuites': sorted(g['FUITES'].items(), key=lambda x: -x[1])[:12]}
print(RESULT)

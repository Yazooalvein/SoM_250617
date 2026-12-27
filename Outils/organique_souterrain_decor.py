# MAP-VillageGnome -- decor et gameplay des souterrains. Execute par organique_souterrain.py (ETAPE 'decor'),
# dans son espace de noms (GALERIES, SALLES, PUITS, GOUFFRE, eas, V...). Relancable.
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder')
CONE = unreal.load_asset('/Engine/BasicShapes/Cone')
W = unreal.EditorLoadingAndSavingUtils
random.seed(27)
les.load_level(MAP)
for a in list(eas.get_all_level_actors()):
    if not a.get_actor_label().startswith('Grotte_'):
        eas.destroy_actor(a)


def rot(pitch=0.0, yaw=0.0, roll=0.0):
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def U(e, n, z):
    return V(n * 100.0, e * 100.0, z * 100.0)


def cap(de, dn):
    """lacet UE d'une direction (est, nord)."""
    return math.degrees(math.atan2(de, dn))


def ranger(a, dossier, label=None):
    a.set_folder_path(dossier)
    if label:
        a.set_actor_label(label)
    return a


def mi_simple(nom, couleur, emissif=0.0):
    p = DIR + '/' + nom
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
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


BOIS = mi_simple('M_Cave_Bois', (0.12, 0.065, 0.03, 1))
FER = mi_simple('M_Cave_Fer', (0.05, 0.05, 0.055, 1))
PIERRE = mi_simple('M_Cave_Pierre', (0.17, 0.14, 0.11, 1))
TOIT = mi_simple('M_Cave_Toit', (0.16, 0.06, 0.035, 1))
FEU = mi_simple('M_Cave_Fenetre', (1.0, 0.55, 0.18, 1), 6.0)
EAU = mi_simple('M_Cave_Eau', (0.02, 0.18, 0.22, 1), 0.6)
CRISTAL = mi_simple('M_Cave_Cristal', (0.2, 0.75, 1.0, 1), 4.0)
CRISTAL2 = mi_simple('M_Cave_Cristal_Jewel', (0.7, 0.25, 1.0, 1), 4.0)


def mesh(dossier, m, e, n, z, dim, yaw=0.0, mat=None, collide=True, pitch=0.0, roll=0.0, cache=False, label=None):
    """dim = (longueur X, largeur Y, hauteur Z) en metres pour les formes de base (1 m)."""
    a = eas.spawn_actor_from_object(m, U(e, n, z), rot(pitch, yaw, roll))
    a.set_actor_scale3d(V(*dim))
    c = a.static_mesh_component
    if mat:
        c.set_material(0, mat)
    if not collide:
        c.set_collision_profile_name('NoCollision')
    if cache:
        a.set_actor_hidden_in_game(True)
        c.set_visibility(False)
        c.set_collision_profile_name('InvisibleWall')
    return ranger(a, dossier, label)


def prop(dossier, nom, e, n, z, h, yaw=None, collide=False):
    m = unreal.load_asset('/Game/Art/_V2/Props/SM_Prop_%s_V2' % nom)
    assert m, nom
    bb = m.get_bounding_box()
    k = h * 100.0 / (bb.max.z - bb.min.z)
    a = eas.spawn_actor_from_object(m, U(e, n, z) - V(0, 0, bb.min.z * k + 5),
                                    rot(0, random.uniform(0, 360) if yaw is None else yaw))
    a.set_actor_scale3d(V(k, k, k))
    if not collide:
        a.static_mesh_component.set_collision_profile_name('NoCollision')
    return ranger(a, dossier)


def lumiere(dossier, e, n, z, force, portee, couleur=(1.0, 0.58, 0.25), ombres=False):
    li = eas.spawn_actor_from_class(unreal.PointLight, U(e, n, z))
    c = li.point_light_component
    c.set_editor_property('intensity', force)
    c.set_editor_property('attenuation_radius', portee * 100.0)
    c.set_light_color(unreal.LinearColor(couleur[0], couleur[1], couleur[2], 1))
    c.set_editor_property('cast_shadows', ombres)
    return ranger(li, dossier)


def puits_de_jour(e, n, z, force=900000.0):
    li = eas.spawn_actor_from_class(unreal.SpotLight, U(e, n, z), rot(-90))
    c = li.spot_light_component
    for k, v in (('intensity', force), ('attenuation_radius', 3800.0), ('outer_cone_angle', 22.0),
                 ('inner_cone_angle', 8.0), ('volumetric_scattering_intensity', 3.0)):
        c.set_editor_property(k, v)
    c.set_light_color(unreal.LinearColor(0.65, 0.8, 1.0, 1))
    ranger(li, 'Village/Lumieres')


def point_sur(nom, s):
    """(e, n, z, ux, uy) a s metres le long d'une galerie, et sa longueur totale."""
    pts = GALERIES[nom][3]
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    for a, b in zip(pts, pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= ln:
            t = s / ln
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t,
                    (b[0] - a[0]) / ln, (b[1] - a[1]) / ln), total
        s -= ln
    return None, total


def libre(e, n, z, marge, sauf=None):
    """vrai si aucune galerie de ce niveau ne passe a moins de marge metres du bord."""
    for nom, (_, larg, _, pts) in GALERIES.items():
        for a, b in zip(pts, pts[1:]):
            d, t = seg(e, n, a, b)
            if nom != sauf and abs(a[2] + (b[2] - a[2]) * t - z) < 5 and d < larg / 2.0 + marge:
                return False
    return True


# ---------------------------------------------------------------- galeries : lanternes, etais, rails
def braseros(dossier, e, n, z, de, dn, ecart, force=30000.0):
    """paire symetrique de part et d'autre d'un passage d'axe (de, dn) : c'est le signal "on passe ici"."""
    ln = math.hypot(de, dn)
    ux, uy = de / ln, dn / ln
    for c in (-1, 1):
        x, y = e - uy * ecart * c, n + ux * ecart * c
        prop(dossier, 'Brasero', x, y, z, 1.3, yaw=cap(ux, uy), collide=True)
        lumiere(dossier, x, y, z + 2.2, force, 12.0)


# tunnel : lanternes regulieres, toujours a droite en venant de l'arene
s_ = 8.0
while True:
    p, total = point_sur('Tunnel', s_)
    if p is None or s_ > total - 8:
        break
    e, n, z, ux, uy = p
    prop('Tunnel/Decor', 'TorchePied', e + uy * 2.6, n - ux * 2.6, z, 2.3, yaw=cap(ux, uy))
    lumiere('Tunnel/Lumieres', e + uy * 2.4, n - ux * 2.4, z + 3.0, 45000.0, 17.0)
    s_ += 12.0

# Mines : etais reguliers, une torche murale un etai sur deux, toujours a droite dans le sens de la descente
for nom, (zone, larg, haut, pts) in GALERIES.items():
    if zone != 'Mines':
        continue
    s_, i = 5.0, 0
    while True:
        p, total = point_sur(nom, s_)
        if p is None or s_ > total - 4:
            break
        e, n, z, ux, uy = p
        yaw = cap(ux, uy)
        if all(math.hypot(e - q[0], n - q[1]) > 7 for q in PUITS.values()):
            d = larg / 2.0 - 1.0
            poses = []
            for c in (-1, 1):                       # c = 1 : a gauche ; -1 : a droite
                x, y = e - uy * d * c, n + ux * d * c
                if libre(x, y, z, -0.6, nom):       # pas de poteau dans un carrefour
                    mesh('Mines/Etais', CUBE, x, y, z + 2.6, (0.45, 0.45, 5.4), yaw, BOIS)
                    poses.append(c)
            if len(poses) == 2:
                mesh('Mines/Etais', CUBE, e, n, z + 5.4, (0.55, larg - 1.2, 0.5), yaw, BOIS, False)
            if i % 2 == 0 and -1 in poses:
                x, y = e + uy * (d - 0.45), n - ux * (d - 0.45)
                prop('Mines/Torches', 'TorcheMurale', x, y, z + 2.2, 1.1, yaw=cap(uy, -ux))
                lumiere('Mines/Lumieres', e + uy * (d - 1.1), n - ux * (d - 1.1), z + 3.4, 45000.0, 17.0)
        s_, i = s_ + 8.0, i + 1

# antre : meme principe, braseros en paires dans la galerie d'acces
braseros('Jewel/Decor', 268, 703.2, 12, 1, 0.11, 3.2)

for nom in ('A', 'B', 'C'):                      # rails
    pts = GALERIES[nom][3]
    for a, b in zip(pts, pts[1:]):
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        h = math.hypot(dx, dy)
        yaw, pitch = cap(dx, dy), math.degrees(math.atan2(dz, h))
        ux, uy = dx / h, dy / h
        for d in (-0.55, 0.55):
            mesh('Mines/Rails', CUBE, (a[0] + b[0]) / 2 - uy * d, (a[1] + b[1]) / 2 + ux * d, (a[2] + b[2]) / 2 + 0.12,
                 (math.hypot(h, dz), 0.12, 0.12), yaw, FER, False, pitch)
        for k in range(int(h / 1.2)):
            t = (k + 0.5) * 1.2 / h
            mesh('Mines/Rails', CUBE, a[0] + dx * t, a[1] + dy * t, a[2] + dz * t + 0.05, (0.25, 1.7, 0.08), yaw,
                 BOIS, False, pitch)


# ---------------------------------------------------------------- concretions, rochers, cristaux
ROC_MINE = unreal.load_asset('/Game/Art/Ground/MI_Peau_Basalte')
ROC_VILLAGE = materiau_roche('MI_Cave_Ouvrage', 'Cendre', 'Basalte', (0.95, 0.75, 0.62, 1))


def rocher(dossier, nom, e, n, z, h, mat, yaw=None, collide=True):
    a = prop(dossier, nom, e, n, z, h, yaw, collide)
    for i in range(a.static_mesh_component.get_num_materials()):
        a.static_mesh_component.set_material(i, mat)
    return a


def cristaux(dossier, e, n, z, mat, couleur, taille=1.0, eclaire=True):
    """gerbe toujours construite de la meme facon : un grand au centre, cinq petits en couronne."""
    for i in range(6):
        h = (2.6 if i == 0 else 1.3) * taille
        ang = 2 * math.pi * i / 5
        r = 0 if i == 0 else 0.75 * taille
        mesh(dossier, CONE, e + math.cos(ang) * r, n + math.sin(ang) * r, z + h * 0.35, (h * 0.28, h * 0.28, h),
             0.0, mat, False, 0.0 if i == 0 else 22 * math.cos(ang), 0.0 if i == 0 else 22 * math.sin(ang))
    if eclaire:
        lumiere(dossier, e, n, z + 2.0 * taille, 18000.0 * taille, 12.0 * taille, couleur)


def bords(c, retrait):
    o = centre(c)
    for a, b in zip(c, c[1:] + c[:1]):
        e, n = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        d = math.hypot(o[0] - e, o[1] - n)
        yield e + (o[0] - e) * retrait / d, n + (o[1] - n) * retrait / d


for zone, nom in (('Village', 'Village'), ('Mines', 'Entree'), ('Mines', 'Effondree'), ('Mines', 'Cristaux'),
                  ('Jewel', 'Jewel')):
    z, haut, c = SALLES[nom]
    o = centre(c)
    for i in range(55 if nom in ('Village', 'Jewel') else 24):   # stalactites
        e, n = o[0] + random.uniform(-45, 45), o[1] + random.uniform(-45, 45)
        if not dedans(e, n, c):
            continue
        r = math.hypot(e - o[0], n - o[1]) / max(1.0, rayon(o, c, math.atan2(n - o[1], e - o[0])))
        if r > 0.8:
            continue
        h = random.uniform(1.5, 5.0)
        mesh(zone + '/Concretions', CONE, e, n, z + haut * (1 - 0.45 * r ** 3) + 0.8 - h / 2,
             (h * 0.3, h * 0.3, h), random.uniform(0, 360), PIERRE, False, 0.0, 180.0)

# salle des cristaux : une gerbe au milieu de chaque paroi libre ; antre : couronne reguliere autour du Jewel
for e, n in bords(SALLES['Cristaux'][2], 2.8):
    if libre(e, n, 34, 0.8):
        cristaux('Mines/Cristaux', e, n, 34, CRISTAL, (0.3, 0.8, 1.0), 1.2)
for e, n in bords(SALLES['Jewel'][2], 4.0):
    if libre(e, n, 12, 1.0):
        cristaux('Jewel/Cristaux', e, n, 12, CRISTAL2, (0.75, 0.35, 1.0), 1.8)

# galerie effondree : un seul eboulis, contre la paroi nord-est, gros blocs au fond et petits devant
for nom, e, n, h in (('RocheGrosse', 172, 775, 4.2), ('RocheGrosse', 166, 773, 3.6), ('RocheMoyenne', 177, 773, 2.2),
                     ('RocheMoyenne', 162, 770, 2.0), ('RocheMoyenne', 170, 771, 2.4), ('AmasPierres', 175, 770, 1.2),
                     ('AmasPierres', 166, 769, 1.0), ('AmasPierres', 172, 767, 0.9)):
    rocher('Mines/Eboulis', nom, e, n, 46, h, ROC_MINE)
for e, n, yaw, p in ((168, 770, 30, 24), (174, 771, -50, 38)):     # etais brises dans l'eboulis
    mesh('Mines/Eboulis', CUBE, e, n, 47.6, (5.0, 0.45, 0.45), yaw, BOIS, False, p)

# salle d'entree : braseros a chaque depart de galerie, depot de materiel contre la paroi sud-ouest
braseros('Mines/Decor', 237.4, 683.5, 58, 14, 18, 3.4)
prop('Mines/Depot', 'CharretteCassee', 209.5, 661, 58, 1.7, yaw=cap(1, -1), collide=True)
for nom, e, n in (('Caisse', 212, 656.5), ('Caisse', 213.2, 655.8), ('Tonneau', 214.8, 655.2), ('Tonneau', 216, 654.8)):
    prop('Mines/Depot', nom, e, n, 58, 1.0, yaw=cap(1, -0.6), collide=True)

for z, e, n, force in ((58, 222, 664, 260000), (46, 175, 756, 500000), (34, 138, 677, 120000), (12, 298, 706, 900000)):
    lumiere('Jewel/Lumieres' if z == 12 else 'Mines/Lumieres', e, n, z + 8, force, 45.0,
            (0.7, 0.45, 1.0) if z == 12 else (1.0, 0.62, 0.32))

# ---------------------------------------------------------------- village
for e, n in ((145, 609), (118, 608), (168, 606), (145, 590), (122, 588), (170, 590), (142, 642), (115, 634),
             (176, 632)):
    lumiere('Village/Lumieres', e, n, 79, 180000.0, 36.0, (1.0, 0.66, 0.36))
for e, n in ((138, 606), (150, 644), (118, 594), (178, 605)):
    puits_de_jour(e, n, 95)


# eau, ponts et levres de roche du gouffre
def sur_gouffre(d):
    for a, b in zip(GOUFFRE, GOUFFRE[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= ln or b == GOUFFRE[-1]:
            t = min(d / ln, 1.0)
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        d -= ln


def roche_fondue(nom, sx, sy, sz, forme, sol=None):
    """maillage de roche organique (meme matiere que la grotte), collision exacte."""
    m = unreal.DynamicMesh()
    volume(m, sx, sy, sz, forme)
    cols = []
    for p in positions(m):
        r = 0 if sol and sol(p.y / 100.0, p.x / 100.0, p.z / 100.0) else 1
        cols.append(unreal.LinearColor(r, r, r, 1))
    unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(m, LST.convert_array_to_color_list(cols))
    unreal.GeometryScript_Normals.recompute_normals(m, unreal.GeometryScriptCalculateNormalsOptions())
    return statique(nom, m)


def statique(nom, m):
    chemin_ = DIR + '/' + nom
    if EAL.does_asset_exist(chemin_):
        EAL.delete_asset(chemin_)
    o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    o.set_editor_property('enable_nanite', False)
    o.set_editor_property('enable_collision', True)
    o.set_editor_property('collision_mode', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(m, chemin_, o)
    sm = unreal.load_asset(chemin_)
    EAL.save_loaded_asset(sm)
    return sm


MI_VILLAGE = materiau_roche('MI_Cave_Ouvrage', 'Cendre', 'Basalte', (0.95, 0.75, 0.62, 1))


def poser_roche(sm, dossier, label):
    a = eas.spawn_actor_from_object(sm, V(0, 0, 0))
    a.static_mesh_component.set_material(0, MI_VILLAGE)
    return ranger(a, dossier, label)


for a, b in zip(GOUFFRE, GOUFFRE[1:]):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    mesh('Village/Gouffre', CUBE, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 60.2, (ln + 2, 9.0, 0.2), cap(dx, dy), EAU,
         False)
    lumiere('Village/Lumieres', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 63, 14000.0, 14.0, (0.2, 0.7, 0.8))

# ponts : arche naturelle, tablier plat, rebords bosseles qui s'evasent aux deux tetes
for i, (pe, pn) in enumerate(PONTS):
    def forme(u, v, w, pe=pe, pn=pn):
        n = pn + u * 13.0
        larg = 5.4 * (1 + 0.45 * (2 * u) ** 6) * (1 + 0.22 * (bruit(n / 1.7, v * 3 + pe) - 0.5) * abs(2 * v))
        levre = (0.75 * doux((abs(v) - 0.34) / 0.1) * (0.55 + 0.9 * bruit(n / 1.3 + 5, v * 9 + pe))
                 * doux((0.5 - abs(u)) / 0.12))
        haut = 70.03 + levre
        bas = 69.1 - 3.2 * (2 * u) ** 4 - 1.1 * bruit(n / 2.1, v * 4 + 2)
        return pe - v * larg, n, bas + w * (haut - bas)

    poser_roche(roche_fondue('SM_Pont_%d' % (i + 1), 44, 18, 3, forme,
                             sol=lambda e, n, z, pe=pe: abs(e - pe) < 1.9 and z > 69.9), 'Village/Ponts',
                'Pont_%d' % (i + 1))
    for c in (-1, 1):                                             # garde-fou invisible le long des rebords
        mesh('Village/Ponts', CUBE, pe + 2.5 * c, pn, 72.0, (9.0, 0.3, 4.0), 0.0, cache=True)
    braseros('Village/Ponts', pe, pn - 8.0, 70, 0, 1, 3.4, 18000.0)

# levres : bourrelet de roche continu sur chaque rive, interrompu aux ponts
total_g = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(GOUFFRE, GOUFFRE[1:]))
k = 0
for c in (-1, 1):
    troncons, cours = [], []
    for j in range(int(total_g * 2) + 1):
        e, n, ux, uy = sur_gouffre(j * 0.5)
        x, y = e - uy * 3.6 * c, n + ux * 3.6 * c
        if dedans(x, y, SALLES['Village'][2]) and all(abs(x - p[0]) > 3.0 for p in PONTS):
            cours.append(j * 0.5)
        elif cours:
            troncons.append(cours)
            cours = []
    for t in troncons + ([cours] if cours else []):
        d0, d1 = t[0], t[-1]
        if d1 - d0 < 2:
            continue

        def forme(u, v, w, d0=d0, d1=d1, c=c):
            d = d0 + (u + 0.5) * (d1 - d0)
            e, n, ux, uy = sur_gouffre(d)
            bout = doux(min(d - d0, d1 - d) / 1.2)
            gros = 0.6 + 0.9 * bruit(d / 1.6 + c * 7, 0.5)
            lat = c * (3.55 + 0.45 * (bruit(d / 2.3, c * 3) - 0.5)) + v * 1.3 * (0.7 + 0.5 * bruit(d / 1.1, 9 + c))
            h = (0.25 + 0.95 * gros * max(0.0, 1 - (2 * v) ** 2) ** 0.5) * (0.35 + 0.65 * bout)
            h *= 1 + 0.3 * (bruit(d * 1.9, v * 6) - 0.5)
            return e - uy * lat, n + ux * lat, 69.8 + w * h

        poser_roche(roche_fondue('SM_Levre_%02d' % k, max(8, int((d1 - d0) * 2.5)), 8, 2, forme), 'Village/Gouffre',
                    'Levre_%02d' % k)
        for j in range(int((d1 - d0) / 2) + 1):                   # barriere invisible derriere la levre
            d = min(d1, d0 + j * 2.0 + 1.0)
            e, n, ux, uy = sur_gouffre(d)
            mesh('Village/Gouffre', CUBE, e - uy * 3.6 * c, n + ux * 3.6 * c, 72.0, (2.2, 0.3, 4.0), cap(ux, uy),
                 cache=True)
        k += 1

# piliers et habitat troglodyte : la meme roche que la paroi du village
MI_PAROI = unreal.load_asset(DIR + '/MI_Cave_Village')
PORTE = mi_simple('M_Cave_Porte', (0.055, 0.025, 0.01, 1))
BOOL = unreal.GeometryScript_MeshBooleans


def maillage(sx, sy, sz, forme):
    m = unreal.DynamicMesh()
    volume(m, sx, sy, sz, forme)
    return m


def fondre(nom, m, dossier, label):
    unreal.GeometryScript_VertexColors.set_mesh_constant_vertex_color(
        m, unreal.LinearColor(1, 1, 1, 1), unreal.GeometryScriptColorFlags(), True)
    unreal.GeometryScript_Normals.recompute_normals(m, unreal.GeometryScriptCalculateNormalsOptions())
    a = poser_roche(statique(nom, m), dossier, label)
    a.static_mesh_component.set_material(0, MI_PAROI)
    return a


# piliers : stalagmite et stalactite soudees, taille fine au milieu, pied et tete evases
z_v, haut_v, contour_v = SALLES['Village']
o_v = centre(contour_v)
for i, (e, n, ray) in enumerate(((120, 604, 2.2), (166, 597, 2.6), (133, 586, 1.8), (176, 604, 2.0),
                                 (108, 613, 1.8), (158, 640, 1.6))):
    r_ = math.hypot(e - o_v[0], n - o_v[1]) / rayon(o_v, contour_v, math.atan2(n - o_v[1], e - o_v[0]))
    sommet = z_v + haut_v * (1 - 0.45 * r_ ** 3) + 2.5

    def forme(u, v, w, e=e, n=n, ray=ray, sommet=sommet, i=i):
        r = 2 * max(abs(u), abs(v))
        ang = math.atan2(v, u)
        z = 69.4 + w * (sommet - 69.4)
        profil = 0.62 + 0.75 * abs(2 * w - 1.05) ** 3 + 0.8 * max(0.0, 1 - w * 7) ** 2
        cannelure = (1 + 0.55 * (bruit(math.cos(ang) * 2.6 + i * 9, math.sin(ang) * 2.6 + z / 7.0) - 0.5)
                     + 0.3 * (bruit(math.cos(ang) * 5 + z / 2.2, math.sin(ang) * 5 + i) - 0.5))
        d = r * ray * profil * cannelure
        return e + math.cos(ang) * d, n + math.sin(ang) * d, z

    fondre('SM_Pilier_%d' % i, maillage(20, 20, 44, forme), 'Village/Piliers', 'Pilier_%d' % i)

# habitat troglodyte : (point de la paroi, demi-largeur, hauteur, avancee)
MAISONS = (((111, 579), 4.6, 8.0, 5.0), ((126.5, 572), 4.2, 7.0, 5.0), ((156, 575), 4.8, 8.6, 5.2),
           ((177, 585), 4.4, 7.4, 5.0), ((192, 601), 4.2, 7.8, 4.8), ((181, 640), 4.4, 7.2, 5.0),
           ((165, 652), 4.0, 8.2, 5.0), ((123, 649.5), 4.8, 8.4, 5.2), ((107, 638.5), 4.2, 7.0, 4.8))


def vers_interieur(e, n):
    """(point de la paroi le plus proche, normale vers l'interieur)."""
    meilleur = None
    for a, b in zip(contour_v, contour_v[1:] + contour_v[:1]):
        d, t = seg(e, n, a, b)
        if meilleur is None or d < meilleur[0]:
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
            px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if not dedans(px + nx, py + ny, contour_v):
                nx, ny = -nx, -ny
            meilleur = (d, (px, py), (nx, ny))
    return meilleur[1], meilleur[2]


for i, (ancre, large, haut, avance) in enumerate(MAISONS):
    (pe, pn), (de, dn) = vers_interieur(*ancre)
    te, tn = dn, -de                                   # le long de la paroi

    def lieu(lat, prof, z, pe=pe, pn=pn, de=de, dn=dn, te=te, tn=tn):
        return pe + te * lat + de * prof, pn + tn * lat + dn * prof, z

    def facade(s, w, avance=avance):
        """avancee de la facade ; s de -1 a 1 en largeur, w de 0 a 1 en hauteur."""
        return avance * (1 - 0.35 * s ** 4) * (1 - 0.38 * w ** 2)

    def forme(u, v, w, large=large, haut=haut, i=i, lieu=lieu, facade=facade):
        s = 2 * u
        z = 69.6 + w * haut * (1 - 0.42 * s ** 4) * (1 + 0.22 * (bruit(s * 3 + i * 5, v * 4) - 0.5) * w)
        lat = s * large * (1 - 0.22 * w ** 2)
        lisse = doux((abs(lat) - 1.3) / 1.0) if z < 73.4 else 1.0     # propre autour de la porte
        avant = facade(s, w) + lisse * (1.1 * (bruit(lat / 1.7 + i * 7, z / 1.7) - 0.5)
                                        + 0.4 * (bruit(lat / 0.6, z / 0.6 + i) - 0.5))
        prof = -3.0 + (v + 0.5) * (avant + 3.0)
        return lieu(lat, prof, z)

    m = maillage(34, 8, 30, forme)

    def creux(lat, z0, larg, h, fond, lieu=lieu):
        """niche en plein cintre taillee dans la facade, depuis la profondeur fond."""
        def f(u, v, w):
            cintre = 1.0 if w < 0.6 else math.sqrt(max(0.05, 1 - ((w - 0.6) / 0.4) ** 2))
            return lieu(lat + u * larg * cintre, fond + (v + 0.5) * 5.0, z0 + w * h)
        BOOL.apply_mesh_boolean(m, unreal.Transform(), maillage(8, 2, 10, f), unreal.Transform(),
                                unreal.GeometryScriptBooleanOperation.SUBTRACT, unreal.GeometryScriptMeshBooleanOptions())

    porte_prof = facade(0, 0.2) - 1.1
    creux(0.0, 69.5, 2.0, 3.3, porte_prof)
    fenetres = [(-large * 0.55, 71.4), (large * 0.55, 71.6)] + ([(0.3, 74.3)] if haut > 7.6 else [])
    for lat, z in fenetres:
        prof = facade(lat / large, (z - 69.6) / haut) - 0.6
        creux(lat, z, 1.1, 1.2, prof)
    fondre('SM_Maison_%d' % i, m, 'Village/Maisons', 'Maison_%d' % i)

    yaw = cap(de, dn)

    def pose(lat, prof, z, dim, mat, yaw=yaw, lieu=lieu):
        x, y, z_ = lieu(lat, prof, z)
        mesh('Village/Maisons', CUBE, x, y, z_, dim, yaw, PORTE if mat == BOIS else mat, False)

    pose(0.0, porte_prof + 0.06, 71.3, (0.12, 2.1, 3.2), BOIS)                  # vantail
    for c in (-1, 1):
        pose(c * 1.05, porte_prof + 0.55, 71.2, (0.35, 0.28, 2.6), BOIS)        # jambages
    pose(0.0, porte_prof + 0.55, 72.65, (0.4, 2.5, 0.28), BOIS)                 # linteau
    for lat, z in fenetres:
        prof = facade(lat / large, (z - 69.6) / haut) - 0.6
        pose(lat, prof + 0.06, z + 0.6, (0.1, 1.15, 1.2), FEU)
        pose(lat, prof + 0.14, z + 0.6, (0.08, 0.1, 1.2), BOIS)                 # croisillons
        pose(lat, prof + 0.14, z + 0.6, (0.08, 1.15, 0.1), BOIS)
        pose(lat, prof + 0.35, z - 0.05, (0.4, 1.35, 0.14), BOIS)               # appui
    x, y, _ = lieu(0.0, facade(0, 0.2) + 1.0, 0)
    lumiere('Village/Lumieres', x, y, 73.4, 9000.0, 9.0)
    # le stock de la maison, a droite de la porte : meme disposition, deux variantes en alternance
    lot = (('Tonneau', 'Tonneau', 'Caisse'), ('Caisse', 'Caisse', 'Tonneau'))[i % 2]
    for nom, lat, avant in zip(lot, (-2.2, -3.1, -2.7), (0.8, 0.5, 1.6)):
        x, y, _ = lieu(lat, facade(lat / large, 0) + avant, 0)
        prop('Village/Stocks', nom, x, y, 70, 1.0, yaw=yaw, collide=True)

# forge (sud-ouest) : foyer creuse dans la paroi, conduit de roche jusqu'a la voute, enclume et bac devant
(pe, pn), (de, dn) = vers_interieur(98.5, 594)
te, tn = dn, -de


def lieu_f(lat, prof, z):
    return pe + te * lat + de * prof, pn + tn * lat + dn * prof, z


def massif(u, v, w):
    s = 2 * u
    z = 69.6 + w * 6.8 * (1 - 0.4 * s ** 4)
    lat = s * 5.6 * (1 - 0.2 * w ** 2)
    lisse = doux((abs(lat) - 2.0) / 1.0) if z < 73.6 else 1.0
    avant = 5.2 * (1 - 0.35 * s ** 4) * (1 - 0.38 * w ** 2) + lisse * (1.0 * (bruit(lat / 1.7, z / 1.7) - 0.5)
                                                                     + 0.4 * (bruit(lat / 0.6, z / 0.6) - 0.5))
    return lieu_f(lat, -3.0 + (v + 0.5) * (avant + 3.0), z)


def voute_foyer(u, v, w):
    cintre = 1.0 if w < 0.5 else math.sqrt(max(0.05, 1 - ((w - 0.5) / 0.5) ** 2))
    return lieu_f(u * 3.4 * cintre, 2.2 + (v + 0.5) * 6.0, 70.9 + w * 2.6)


m = maillage(40, 8, 30, massif)
BOOL.apply_mesh_boolean(m, unreal.Transform(), maillage(14, 2, 12, voute_foyer), unreal.Transform(),
                        unreal.GeometryScriptBooleanOperation.SUBTRACT, unreal.GeometryScriptMeshBooleanOptions())
fondre('SM_Forge_Foyer', m, 'Village/Forge', 'Forge_Foyer')


def conduit(u, v, w):
    r, ang = 2 * max(abs(u), abs(v)), math.atan2(v, u)
    z = 74.0 + w * 17.0
    d = r * (1.7 - 0.8 * w) * (1 + 0.45 * (bruit(math.cos(ang) * 2.5 + z / 3.0, math.sin(ang) * 2.5) - 0.5))
    return lieu_f(math.cos(ang) * d, 1.2 - 1.6 * w + math.sin(ang) * d, z)


fondre('SM_Forge_Conduit', maillage(14, 14, 24, conduit), 'Village/Forge', 'Forge_Conduit')

SPHERE = unreal.load_asset('/Engine/BasicShapes/Sphere')
for k in range(22):                                                     # braises sur la sole
    lat, prof = -1.2 + (k % 7) * 0.4 + 0.15 * (k % 3), 2.7 + (k // 7) * 0.45
    x, y, _ = lieu_f(lat, prof, 0)
    d = 0.28 + 0.12 * ((k * 5) % 4) / 3.0
    mesh('Village/Forge', SPHERE, x, y, 71.0, (d, d, d * 0.7), 0.0, FEU if k % 3 else FER, False)
x, y, _ = lieu_f(0.0, 3.4, 0)
lumiere('Village/Forge', x, y, 72.3, 40000.0, 12.0, (1.0, 0.38, 0.08))


def enclume(u, v, w):
    """profil : semelle, taille fine, table longue terminee en corne."""
    longueur, larg = (1.0, 0.65) if w < 0.25 else ((0.55, 0.32) if w < 0.62 else (1.7, 0.55))
    s = 2 * u
    corne = max(0.0, (s - 0.35) / 0.65) if w >= 0.62 else 0.0
    bas = 0.22 * corne
    return lieu_f(u * longueur, 7.2 + v * larg * (1 - 0.85 * corne), 70.7 + bas + w * (0.85 - bas))


x, y, _ = lieu_f(0.0, 7.2, 0)
mesh('Village/Forge', CYL, x, y, 70.35, (1.0, 1.0, 0.75), mat=BOIS)        # billot
a_ = poser_roche(statique('SM_Forge_Enclume', (lambda m_: (unreal.GeometryScript_Normals.set_per_face_normals(m_), m_)[1])(
    maillage(24, 6, 24, enclume))), 'Village/Forge', 'Forge_Enclume')
a_.static_mesh_component.set_material(0, FER)


def cuve(u, v, w):
    r, ang = 2 * max(abs(u), abs(v)), math.atan2(v, u)
    d = r * (1.15 + 0.12 * (bruit(math.cos(ang) * 3, math.sin(ang) * 3 + w * 2) - 0.5))
    return lieu_f(3.9 + math.cos(ang) * d * 1.25, 6.0 + math.sin(ang) * d, 69.8 + w * 1.05)


def creux_cuve(u, v, w):
    r, ang = 2 * max(abs(u), abs(v)), math.atan2(v, u)
    return lieu_f(3.9 + math.cos(ang) * r * 1.05, 6.0 + math.sin(ang) * r * 0.8, 70.25 + w * 1.2)


m = maillage(12, 12, 6, cuve)
BOOL.apply_mesh_boolean(m, unreal.Transform(), maillage(12, 12, 2, creux_cuve), unreal.Transform(),
                        unreal.GeometryScriptBooleanOperation.SUBTRACT, unreal.GeometryScriptMeshBooleanOptions())
fondre('SM_Forge_Cuve', m, 'Village/Forge', 'Forge_Cuve')
x, y, _ = lieu_f(3.9, 6.0, 0)
mesh('Village/Forge', CYL, x, y, 70.62, (1.9, 2.3, 0.04), cap(de, dn), EAU, False)

# combustible et stock a droite du foyer, alignes comme devant les maisons
for nom, lat, prof in (('Tonneau', -4.0, 5.2), ('Tonneau', -5.0, 4.8), ('Caisse', -4.4, 6.2)):
    x, y, _ = lieu_f(lat, prof, 0)
    prop('Village/Forge', nom, x, y, 70, 1.05, yaw=cap(de, dn), collide=True)

# place de la fontaine : quatre braseros en carre ; chaque sortie du village encadree par sa paire
for dx, dy in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
    prop('Village/Place', 'Brasero', 138 + dx, 608 + dy, 70, 1.3, yaw=0, collide=True)
    lumiere('Village/Place', 138 + dx, 608 + dy, 72.2, 14000.0, 10.0)
braseros('Village/Seuils', 138, 578, 70, 0, 1, 4.6)          # arrivee du tunnel
braseros('Village/Seuils', 98, 610, 70, -1, 0, 6.0)          # porte du Jewel
braseros('Village/Seuils', 192, 623.5, 70, 1, -0.05, 3.2)     # entree des Mines
# depart des Mines : la charrette et son chargement ranges le long de la paroi
prop('Village/Depot', 'CharretteCassee', 180, 610, 70, 1.7, yaw=cap(0, 1), collide=True)
for nom, e, n in (('Caisse', 182.6, 608), ('Caisse', 182.6, 609.3), ('Tonneau', 182.6, 610.8), ('Caisse', 182.6, 612.2)):
    prop('Village/Depot', nom, e, n, 70, 1.0, yaw=0, collide=True)
prop('Village/Place', 'Panneau', 141.8, 581, 70, 2.0, yaw=cap(0, -1), collide=True)

for dx in (-4.0, 4.0):
    prop('Village/Autel', 'PilierIntact', 150 + dx, 649, 70, 6.0, yaw=0, collide=True)
prop('Village/Autel', 'StatueUsee', 150, 652, 70, 4.5, yaw=180, collide=True)
prop('Village/Autel', 'DalleGravee', 150, 647, 70, 0.3, yaw=0)
cristaux('Village/Autel', 150, 654, 70, mi_simple('M_Cave_Cristal_Gnome', (0.35, 1.0, 0.4, 1), 4.0),
         (0.4, 1.0, 0.45), 1.2)


# ---------------------------------------------------------------- gameplay
def bp(chemin, e, n, z, label, dossier, yaw=0.0):
    a = eas.spawn_actor_from_class(EAL.load_blueprint_class(chemin), U(e, n, z), rot(0, yaw))
    return ranger(a, dossier, label)


def reglages(a, paires):
    for k, v in paires:
        a.set_editor_property(k, v)


def porte(label, sid, e, n, z, yaw, largeur, haut, action, **plus):
    a = bp('/Game/Systems/World/BP_Shortcut_Door', e, n, z, label, 'Gameplay/Raccourcis', yaw)
    reglages(a, (('ShortcutID', sid), ('bOpenFromFront', True), ('OpenedHeight', haut * 100.0),
                 ('OpenedOffset', V(0, 0, 0)), ('OpenedRotation', rot()), ('bKeepCollisionWhenOpen', False),
                 ('OpenDuration', 3.0), ('ActionText', unreal.Text(action))) + tuple(plus.items()))
    for k, v in (('relative_scale3d', V(0.4, largeur, haut)), ('relative_location', V(0, 0, haut * 50.0))):
        a.get_editor_property('DoorMesh').set_editor_property(k, v)
    a.get_editor_property('DoorMesh').set_material(0, BOIS)
    return a


def ascenseur(label, sid, e, n, depart, arrivee, vitesse, action, refus):
    a = bp('/Game/Systems/World/BP_Shortcut_Lift', e, n, depart, label, 'Gameplay/Raccourcis')
    reglages(a, (('TravelOffset', V(0, 0, (arrivee - depart) * 100.0)), ('TravelSpeed', vitesse), ('ShortcutID', sid),
                 ('ActionText', unreal.Text(action)), ('LockedMessage', unreal.Text(refus))))
    for k, v in (('static_mesh', DISQUE),):
        a.get_editor_property('DoorMesh').set_editor_property(k, v)
    for i, mat in enumerate((BOIS, FER)):
        a.get_editor_property('DoorMesh').set_material(i, mat)
    return a


# cloture en rondins autour des puits, ouverte du cote de la sortie
for nom, z, ouvert in (('R2', 58, (0, -1)), ('R2', 34, (-0.5, 0.87)), ('Jewel', 34, (-1, 0)), ('Jewel', 12, (1, 0))):
    e, n = PUITS[nom][0], PUITS[nom][1]
    amax = math.atan2(ouvert[1], ouvert[0])
    avant = None
    for i in range(17):
        ang = amax + 0.85 + i * (2 * math.pi - 1.7) / 16
        x, y = e + math.cos(ang) * (RAYON_PUITS + 0.3), n + math.sin(ang) * (RAYON_PUITS + 0.3)
        mesh('Mines/Puits', CYL, x, y, z + 0.6, (0.22, 0.22, 1.3), mat=BOIS)
        if avant:
            dx, dy = x - avant[0], y - avant[1]
            for h_ in (0.65, 1.15):
                mesh('Mines/Puits', CYL, (x + avant[0]) / 2, (y + avant[1]) / 2, z + h_,
                     (0.11, 0.11, math.hypot(dx, dy)), cap(dx, dy), BOIS, False, 90.0)
            mesh('Mines/Puits', CUBE, (x + avant[0]) / 2, (y + avant[1]) / 2, z + 1.8, (math.hypot(dx, dy) + 0.1,
                 0.2, 3.6), cap(dx, dy), cache=True)
        avant = (x, y)


def disque():
    """plateforme ronde, gabarit d'un cube de 1 m : planches et cerclage de fer."""
    m = unreal.DynamicMesh()
    bois, fer = unreal.GeometryScriptPrimitiveOptions(), unreal.GeometryScriptPrimitiveOptions()
    fer.set_editor_property('material_id', 1)
    for i in range(10):
        y0, y1 = -49.0 + i * 9.8 + 0.25, -49.0 + (i + 1) * 9.8 - 0.25
        x0, x1 = [max(4.0, math.sqrt(max(0.0, 48.0 ** 2 - y * y))) for y in (y0, y1)]
        pts = [unreal.Vector2D(-x0, y0), unreal.Vector2D(x0, y0), unreal.Vector2D(x1, y1), unreal.Vector2D(-x1, y1)]
        P.append_simple_extrude_polygon(m, bois, unreal.Transform(location=V(0, 0, -50)), pts, 97.0 + (i % 3))
    for i in range(40):
        a = 2 * math.pi * (i + 0.5) / 40
        t = unreal.Transform(location=V(math.cos(a) * 48.5, math.sin(a) * 48.5, 0),
                             rotation=rot(0, math.degrees(a) + 90))
        P.append_box(m, fer, t, 8.0, 3.0, 102.0, origin=unreal.GeometryScriptPrimitiveOriginMode.CENTER)
    return statique('SM_Plateforme', m)


DISQUE = disque()

ascenseur('Mines_GrandMonteCharge', 'Shortcut_C2_Mines_GrandMonteCharge', 224, 666, 34, 58, 600.0, 'Actionner',
          "Le monte-charge se commande d'en bas.")
ascenseur('Mines_Ascenseur_Jewel', 'Shortcut_C2_Mines_Ascenseur', 258, 702, 34, 12, 300.0, 'Actionner',
          "L'ascenseur se commande d'en haut.")
porte('Mines_Porte', 'Shortcut_C2_Mines_Porte', 172.6, 700, 50.4, cap(168 - 176, 714 - 692), 9.5, 9.0, 'Ouvrir')
porte('Sortie_Ouest_Porte', 'Shortcut_C2_Village_SortieOuest', 94, 610, 70, cap(1, 0), 10.5, 10.0, 'Ouvrir',
      RequiredBossID='None' if MONDE else 'Boss_Jewel',     # le Jewel n'a pas encore de BP : sortie libre
      LockedMessage=unreal.Text('La sortie est scellee tant que le Jewel retient la montagne.'))


def fontaine(label, fid, e, n, z, dossier):
    a = bp('/Game/Systems/Save/BP_Fountain_Actor', e, n, z, label, dossier)
    for c in a.get_components_by_class(unreal.ActorComponent):
        if 'FountainComponent' in c.get_class().get_name():
            c.set_editor_property('FountainID', fid)
    return a


fontaine('F5_Village', 'Fountain_C2_Village', 138, 608, 70, 'Village/Gameplay')
f = fontaine('F_Jewel', 'Fountain_C2_Jewel', 284, 718, 12, 'Jewel/Gameplay')
reglages(f, (('RequiredBossID', 'Boss_Jewel'), ('bShowWhileLocked', True)))
lumiere('Village/Lumieres', 138, 608, 74, 20000.0, 12.0, (0.4, 0.75, 1.0))
prop('Mines/Gameplay', 'Caisse', 132, 678, 34, 1.0, collide=True)     # coffre Javelot (provisoire)

_sk = [str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(
    '/Game/Art/Mobs/JewelEater', True) if str(a.asset_class_path.asset_name) == 'SkeletalMesh'][0]
_j = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, U(304, 706, 12), rot(0, 180))
_j.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset(_sk))
_j.skeletal_mesh_component.set_collision_profile_name('NoCollision')
_j.set_actor_scale3d(V(3.0, 3.0, 3.0))
ranger(_j, 'Jewel/Gameplay', 'Futur_Jewel')

MOBS = [('Taupe', 244, 692, 58, 10), ('Blob', 220, 718, 58, 10), ('Blob', 246, 722, 58, 10), ('Loup', 172, 752, 46, 11),
        ('Taupe', 180, 764, 46, 11), ('Taupe', 162, 740, 46, 11), ('Loup', 180, 748, 46, 11),
        ('Loup', 130, 740, 43, 11), ('Blob', 150, 698, 34, 12), ('Taupe', 134, 684, 34, 12), ('Loup', 143, 676, 34, 12),
        ('Blob', 200, 690, 34, 13), ('Taupe', 232, 698, 34, 13)]
for i, (nom, e, n, z, niveau) in enumerate(MOBS):
    a = bp('/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint', e, n, z + 1.2,
           'Spawn_Mine_%s_%02d' % (nom, i), 'Mines/Gameplay', 180.0)
    a.set_editor_property('EnemyClass', EAL.load_blueprint_class('/Game/Characters/Enemies/Blueprints/BP_Enemy_' + nom))
    a.set_editor_property('EnemyLevel', niveau)

if not MONDE:
    ranger(eas.spawn_actor_from_class(unreal.PlayerStart, U(152, 517, 67.2), rot(0, cap(6, 15))), 'Village/Gameplay')

tous = [p for g in GALERIES.values() for p in g[3]] + [(p[0], p[1], z) for z, _, c in SALLES.values() for p in c]
lo = [min(p[k] for p in tous) - 8 for k in range(3)]
hi = [max(p[k] for p in tous) + 8 for k in range(3)]
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, U(*[(a + b) / 2 for a, b in zip(lo, hi)]))
nav.set_actor_scale3d(V((hi[1] - lo[1]) / 2, (hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2))
ranger(nav, 'Nav', 'NavBounds_Souterrains')

def exposition(label, centre_=None, demi=None):
    """exposition fixe ; sans boite = partout (carte de test), sinon limitee a la caverne (monde)."""
    e, n, z = centre_ or (180, 650, 50)
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, U(e, n, z))
    if demi:
        ppv.set_actor_scale3d(V(demi[1], demi[0], demi[2]))       # brosse de 2 m : echelle = demi-taille en m
        ppv.set_editor_property('unbound', False)
        ppv.set_editor_property('priority', 10.0)
        ppv.set_editor_property('blend_radius', 300.0)
    else:
        ppv.set_editor_property('unbound', True)
    s = ppv.get_editor_property('settings')
    for k, v in (('override_auto_exposure_min_brightness', True), ('auto_exposure_min_brightness', 8.2),
                 ('override_auto_exposure_max_brightness', True), ('auto_exposure_max_brightness', 8.2)):
        s.set_editor_property(k, v)
    ppv.set_editor_property('settings', s)
    ranger(ppv, 'Ciel', label)


if MONDE:
    exposition('Expo_Tunnel', (146, 548, 73), (16, 30, 10))
    exposition('Expo_Village', (146, 612, 80), (52, 48, 22))
    exposition('Expo_Mines', (200, 718, 52), (84, 68, 22))
    exposition('Expo_Antre', (298, 705, 22), (36, 36, 14))
else:
    exposition('Exposition')
    brume = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, U(180, 650, 40))
    c = brume.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for k, v in (('fog_density', 0.008), ('fog_height_falloff', 0.001), ('enable_volumetric_fog', True)):
        c.set_editor_property(k, v)
    c.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0.004, 0.003, 0.005, 1))
    ranger(brume, 'Ciel')
if MONDE:
    # raccord arene du Gardien (sol jusqu'a n = 508) -> bouche du tunnel (n = 516) : dalle au meme niveau et matiere
    sol_ = mesh('Tunnel/Raccord', CUBE, 152, 511.75, 65.48, (12.5, 18.0, 1.0),
                mat=unreal.load_asset('/Game/Art/Ground/MI_Terrain_C2b_Org'), label='Raccord_Arene')
    nv = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, U(152, 511, 68))
    nv.set_actor_scale3d(V(12, 10, 5))
    ranger(nv, 'Nav', 'NavBounds_Raccord')

    # puits de l'ascenseur des cendres, entierement sous la montagne (Outils/sortie_montagne.py) :
    # salle basse (bouche a l'ouest), puits, palier haut raccorde a la galerie de sortie
    air = unreal.DynamicMesh()
    for e0, e1, n0, n1, z0, z1 in ((57.0, 82.4, 604.0, 616.0, 30.02, 41.8), (77.6, 82.4, 607.6, 612.4, 30.02, 70.5),
                                   (74.0, 82.4, 604.5, 615.5, 70.0, 79.0)):
        volume(air, int(e1 - e0) * 2, int(n1 - n0) * 2, int(z1 - z0) * 2,
               lambda u, v, w: (e0 + (u + 0.5) * (e1 - e0), n0 + (v + 0.5) * (n1 - n0), z0 + w * (z1 - z0)))
    o = unreal.GeometryScriptSolidifyOptions()
    grille = o.get_editor_property('grid_parameters')
    grille.set_editor_property('size_method', unreal.GeometryScriptGridSizingMethod.GRID_CELL_SIZE)
    grille.set_editor_property('grid_cell_size', 60.0)
    o.set_editor_property('grid_parameters', grille)
    o.set_editor_property('surface_search_steps', 5)
    unreal.GeometryScript_MeshVoxelProcessing.apply_mesh_solidify(air, o)
    unreal.GeometryScript_Normals.flip_normals(air)
    res = MQ.get_all_triangle_indices(air, False)
    tris = LST.convert_triangle_list_to_array([r for r in res if isinstance(r, unreal.GeometryScriptTriangleList)][0])
    pts = positions(air)
    ouverts = []
    for k, t in enumerate(tris):
        cy, cx, cz = [sum(getattr(pts[i], c) for i in (t.x, t.y, t.z)) / 300.0 for c in ('y', 'x', 'z')]
        if (cy > 81.7 and 70.2 < cz < 78.8) or (cy < 57.7 and 30.2 < cz):      # raccord galerie, bouche
            ouverts.append(k)
    _, sel = unreal.GeometryScript_MeshSelection.convert_index_array_to_mesh_selection(
        air, ouverts, unreal.GeometryScriptMeshSelectionType.TRIANGLES)
    ME.delete_selected_triangles_from_mesh(air, sel)
    cols = [unreal.LinearColor(1, 1, 1, 1)] * len(positions(air))
    cols = [unreal.LinearColor(0, 0, 0, 1) if (p.z / 100.0 < 30.4 or 69.6 < p.z / 100.0 < 70.3) else c
            for p, c in zip(positions(air), cols)]
    unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(air, LST.convert_array_to_color_list(cols))
    unreal.GeometryScript_Normals.recompute_normals(air, unreal.GeometryScriptCalculateNormalsOptions())
    poser_roche(statique('SM_Puits_Cendres', air), 'Village/Puits', 'Puits_Cendres')
    for e_, z_ in ((68, 36), (80, 52), (79, 74)):          # petit rayon : ces lumieres traversent la roche
        lumiere('Village/Lumieres', e_, 610, z_, 3000.0, 6.0, (1.0, 0.6, 0.3))
les.save_current_level()
RESULT = {'acteurs': len(eas.get_all_level_actors())}

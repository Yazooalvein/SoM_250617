"""Cinematique de la chute a la premiere fontaine (F2) : genere /Game/Systems/Story/Chute/LS_ChuteF2.
A lancer dans l'editeur, L_Monde_Acte1 ouverte. ATTENTION : relancer ecrase les retouches faites a la main."""
import math
import unreal

D = '/Game/Systems/Story/Chute'
FPS = 30
FIN = 400
H = (6870.0, 1470.0)      # trou en surface, et fontaine tombee en bas
HAUT, BAS = 400.0, -3000.0

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acteurs = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

# ne jamais supprimer l'asset : le Blueprint qui le joue perdrait sa reference
if eal.does_asset_exist(D + '/LS_ChuteF2'):
    seq = eal.load_asset(D + '/LS_ChuteF2')
    for b in list(unreal.MovieSceneSequenceExtensions.get_bindings(seq)):
        unreal.MovieSceneBindingExtensions.remove(b)
    for t in list(unreal.MovieSceneSequenceExtensions.get_tracks(seq)):
        unreal.MovieSceneSequenceExtensions.remove_track(seq, t)
else:
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset('LS_ChuteF2', D, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
seq.set_playback_start(0)
seq.set_playback_end(FIN)

EXT = unreal.MovieSceneSequenceExtensions
CST = unreal.MovieSceneKeyInterpolation.CONSTANT
LIN = unreal.MovieSceneKeyInterpolation.LINEAR
AUTO = unreal.MovieSceneKeyInterpolation.AUTO


def spawnable(cls_ou_mesh, nom, regler=None):
    tmp = eas.spawn_actor_from_class(cls_ou_mesh, unreal.Vector(0, 0, 0), unreal.Rotator())
    if regler:
        regler(tmp)
    b = EXT.add_spawnable_from_instance(seq, tmp)
    b.set_display_name(nom)
    eas.destroy_actor(tmp)
    return b


def transform(b, cles, echelle=(1, 1, 1)):
    """cles : [(frame, (x,y,z), (roll,pitch,yaw), interpolation)]"""
    s = b.add_track(unreal.MovieScene3DTransformTrack).add_section()
    s.set_range(0, FIN)
    ch = s.get_all_channels()
    for f, p, r, i in cles:
        for k, v in enumerate(list(p) + list(r) + list(echelle)):
            ch[k].add_key(unreal.FrameNumber(f), float(v), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, i)


def anims(b, plages):
    """plages : [(debut, fin, anim, inverse[, image de depart dans l'anim, vitesse])]"""
    t = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    tick = seq.get_tick_resolution()
    for deb, fin, anim, inverse, *reste in plages:
        s = t.add_section()
        s.set_range(deb, fin)
        p = s.get_editor_property('params')
        p.set_editor_property('animation', eal.load_asset(D + '/' + anim))
        p.set_editor_property('reverse', inverse)
        if reste:
            p.set_editor_property('start_frame_offset', unreal.FrameNumber(int(reste[0] * tick.numerator / tick.denominator / FPS)))
            p.set_editor_property('play_rate', unreal.MovieSceneTimeWarpExtensions.conv_play_rate_to_time_warp_variant(reste[1]))
        s.set_editor_property('params', p)
        s.set_range(deb, fin)      # apres la vitesse : le moteur recalcule la longueur quand on la change


def mesh_statique(comp_source):
    def regler(a):
        c = a.static_mesh_component
        c.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(comp_source.get_editor_property('static_mesh'))
        for i in range(comp_source.get_num_materials()):
            c.set_material(i, comp_source.get_material(i))
        c.set_collision_profile_name('NoCollision')
    return regler


# --- decor qui tombe : copies de F2_Effondrement ---
f2 = acteurs['F2_Effondrement']
comps = {c.get_name(): c for c in f2.get_components_by_class(unreal.StaticMeshComponent)}


def ech(c):
    e = c.get_world_scale()
    return (e.x, e.y, e.z)


def base(c):
    p, r = c.get_world_location(), c.get_world_rotation()
    return (p.x, p.y, p.z), (r.roll, r.pitch, r.yaw)


loin = (H[0], H[1], -6000.0)
pf, rf = base(comps['FountainProp'])
fontaine = spawnable(unreal.StaticMeshActor, 'Fontaine', mesh_statique(comps['FountainProp']))
transform(fontaine, [
    (0, pf, rf, LIN), (90, pf, rf, AUTO),
    (105, (pf[0], pf[1], pf[2] - 8), (rf[0] + 4, rf[1], rf[2]), AUTO),
    (135, (pf[0], pf[1], pf[2] - 14), (rf[0] - 3, rf[1] + 3, rf[2]), AUTO),
    (165, (pf[0] + 15, pf[1], pf[2] - 30), (rf[0] + 14, rf[1] + 4, rf[2]), AUTO),
    (222, (pf[0] + 40, pf[1], -150), (rf[0] + 55, rf[1] + 15, rf[2] + 30), CST),
    (225, (H[0], H[1], -1550), (25, 10, 0), LIN),
    (258, (H[0], H[1], BAS), rf, AUTO), (FIN, (H[0], H[1], BAS), rf, AUTO)], ech(comps['FountainProp']))

ps, rs = base(comps['SlabMesh'])
dalle = spawnable(unreal.StaticMeshActor, 'Dalle', mesh_statique(comps['SlabMesh']))
transform(dalle, [
    (0, ps, rs, LIN), (150, ps, rs, AUTO), (165, (ps[0], ps[1], ps[2] - 2), (rs[0] + 3, rs[1], rs[2]), AUTO),
    (215, (ps[0] - 30, ps[1], -100), (rs[0] + 40, rs[1] + 25, rs[2]), CST), (218, loin, rs, CST)], ech(comps['SlabMesh']))

trou = spawnable(unreal.StaticMeshActor, 'Trou', mesh_statique(comps['HoleMesh']))
ph, rh = base(comps['HoleMesh'])
transform(trou, [(0, loin, rh, CST), (158, (ph[0], ph[1], ph[2] + 1), rh, CST)], ech(comps['HoleMesh']))


# --- personnages : le mesh regarde +Y a yaw 0 ---
def perso(mesh, nom):
    def regler(a):
        a.skeletal_mesh_component.set_skeletal_mesh_asset(eal.load_asset(mesh))
        a.skeletal_mesh_component.set_collision_profile_name('NoCollision')
    return spawnable(unreal.SkeletalMeshActor, nom, regler)


def jeu(nom, mesh, depart, bas, face_haut, face_bas, retard):
    b = perso(mesh, nom)
    x, y = depart
    bx, by = bas
    r1, r2 = (0, 0, face_haut - 90), (0, 0, face_bas - 90)
    ca, sa = math.cos(math.radians(face_bas - 90)), math.sin(math.radians(face_bas - 90))

    def pos(px, py, z):          # position d'acteur = (bx, by) + decalage exprime dans le repere du mesh
        return (bx + px * ca - py * sa, by + px * sa + py * ca, z)

    # les clips deplacent le bassin : l'acteur compense a chaque raccord pour que le corps ne saute pas
    imp = (18, -139)                                   # allonge a la fin de l'impact = (bx, by)
    choc = (imp[0] - 11, imp[1] + 45)                  # bassin au debut de l'extrait d'impact
    rel = (2, 6)                                       # debut du releve : allonge au meme endroit
    fin_rel = (rel[0] - 11, rel[1] - 70)               # debout, a la fin du releve
    t_choc = 276 + retard
    t_rel = t_choc + 40
    t_debout = 358 + retard
    transform(b, [
        (0, (x, y, HAUT), r1, LIN), (105, (x, y, HAUT), r1, AUTO),
        (135, (x - 70, y, HAUT), r1, AUTO), (172 + retard, (x - 70, y, HAUT), r1, AUTO),
        (185 + retard, (x, y + (H[1] - y) * 0.45, HAUT + 10), r1, AUTO),
        (224, (x + (H[0] - x) * 0.6, y + (H[1] - y) * 0.7, 0), (15, 0, face_haut - 90), CST),
        (225, pos(choc[0], choc[1], -2150), r2, LIN),      # sous le plafond : la chute se voit
        (250 + retard, pos(choc[0], choc[1], -2520), r2, LIN),
        (t_choc - 1, pos(choc[0], choc[1], BAS), r2, CST),
        (t_choc, pos(imp[0], imp[1], BAS), r2, CST),
        (t_rel, pos(rel[0], rel[1], BAS), r2, CST),
        (t_debout, pos(fin_rel[0], fin_rel[1], BAS), r2, CST),
        (FIN, pos(fin_rel[0], fin_rel[1], BAS), r2, CST)])
    anims(b, [
        (0, 105, 'A_%s_Idle' % nom, False),
        (105, 135, 'A_%s_Land' % nom, False),
        (135, 172 + retard, 'A_%s_Idle' % nom, False),
        (172 + retard, t_choc, 'A_%s_Cine_Chute' % nom, False),
        (t_choc, t_rel, 'A_%s_Cine_Impact' % nom, False, 32, 1.0),
        (t_rel, t_debout, 'A_%s_Cine_ReleveVentre' % nom, False, 48, 2.9),
        (t_debout, FIN, 'A_%s_Idle' % nom, False)])
    return b


jeu('Hero', '/Game/Art/Characters/Hero/SK_Hero', (H[0] - 250, H[1] - 70), (6620, 2070), 0, 20, 0)
jeu('Pretresse', D + '/SK_Pretresse_Cm', (H[0] - 230, H[1] + 130), (6820, 2220), -20, 0, 3)


# --- cameras et montage ---
def vise(p, c):
    dx, dy, dz = c[0] - p[0], c[1] - p[1], c[2] - p[2]
    return (0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))


def regler_cam(focale):
    def regler(a):
        c = a.get_cine_camera_component()
        fb = c.get_editor_property('filmback')
        fb.set_editor_property('sensor_width', 36.0)
        fb.set_editor_property('sensor_height', 15.1)   # 2.39 : bandes noires
        c.set_editor_property('filmback', fb)
        c.set_editor_property('current_focal_length', focale)
        c.set_editor_property('constrain_aspect_ratio', True)
        fs = c.get_editor_property('focus_settings')
        fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
        c.set_editor_property('focus_settings', fs)
    return regler


montage = seq.add_track(unreal.MovieSceneCameraCutTrack)


def plan(nom, deb, fin, focale, cles, secousse=0.0):
    """cles : [(frame, position, point vise)]"""
    b = spawnable(unreal.CineCameraActor, nom, regler_cam(focale))
    out = []
    if secousse:
        f0, f1 = cles[0][0], cles[-1][0]
        for f in range(f0, f1 + 1, 2):
            t = (f - f0) / float(f1 - f0)
            p = [cles[0][1][i] + (cles[-1][1][i] - cles[0][1][i]) * t for i in range(3)]
            c = [cles[0][2][i] + (cles[-1][2][i] - cles[0][2][i]) * t for i in range(3)]
            p[0] += math.sin(f * 2.1) * secousse
            p[2] += math.cos(f * 2.7) * secousse
            out.append((f, tuple(p), vise(p, c), LIN))
    else:
        out = [(f, p, vise(p, c), AUTO) for f, p, c in cles]
    transform(b, out)
    s = montage.add_section()
    s.set_range(deb, fin)
    s.set_camera_binding_id(EXT.get_binding_id(seq, b))


x, y = H
plan('Cam1_Large', 0, 90, 28.0, [(0, (x - 900, y - 520, 720), (x - 60, y, 500)), (90, (x - 780, y - 460, 660), (x - 60, y, 500))])
plan('Cam2_Fissure', 90, 165, 35.0, [(90, (x + 420, y - 420, 600), (x - 90, y, 490)), (165, (x + 380, y - 390, 580), (x - 90, y, 470))], 4.0)
plan('Cam3_Plongee', 165, 225, 24.0, [(165, (x - 260, y - 120, 1150), (x, y, 400)), (225, (x - 120, y - 60, 1050), (x, y, 300))], 3.0)
plan('Cam4_Impact', 225, 285, 18.0, [(225, (6230, 2480, -2900), (6720, 2130, -2150)), (252, (6230, 2480, -2900), (6720, 2130, -2560)), (278, (6235, 2478, -2900), (6720, 2130, -2930)), (285, (6260, 2470, -2900), (6720, 2130, -2950))])
plan('Cam5_Releve', 285, 374, 35.0, [(285, (6230, 2330, -2870), (6700, 2100, -2950)), (374, (6200, 2350, -2840), (6700, 2100, -2890))])
plan('Cam6_Mante', 374, FIN, 40.0, [(374, (7750, 2250, -2880), (8870, 2070, -2760)), (FIN, (7950, 2230, -2860), (8870, 2070, -2720))])



def lampe(nom, pos, intensite):
    def regler(a):
        c = a.point_light_component
        c.set_editor_property('intensity_units', unreal.LightUnits.UNITLESS)
        c.set_editor_property('intensity', intensite)
        c.set_editor_property('attenuation_radius', 1800.0)
        c.set_editor_property('light_color', unreal.Color(r=170, g=190, b=255, a=255))
        c.set_editor_property('cast_shadows', False)
    b = spawnable(unreal.PointLight, nom, regler)
    transform(b, [(0, pos, (0, 0, 0), CST)])


# lumiere d'appoint : l'arene est tres sombre
lampe('Lumiere_Chute', (6400.0, 2150.0, -2550.0), 120.0)
lampe('Lumiere_Mante', (8350.0, 2350.0, -2500.0), 120.0)

eal.save_asset(D + '/LS_ChuteF2')
print('LS_ChuteF2 ok : %d liaisons' % len(EXT.get_bindings(seq)))

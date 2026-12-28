"""Cinematique de purification de la fontaine apres la Mante : genere /Game/Systems/Story/Purif/LS_PurifMante
et pose la lumiere du trou dans l'arene. A lancer dans l'editeur, L_Monde_Acte1 ouverte.
ATTENTION : relancer ecrase les retouches faites a la main dans la sequence."""
import math
import unreal

D = '/Game/Systems/Story/Purif'
FPS = 30
FIN = 420
F = (6870.0, 1470.0, -3000.0)          # fontaine
HEROS = (6590.0, 1800.0, -3000.0)      # ou le Blueprint place le heros

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EXT = unreal.MovieSceneSequenceExtensions
CST = unreal.MovieSceneKeyInterpolation.CONSTANT
LIN = unreal.MovieSceneKeyInterpolation.LINEAR
AUTO = unreal.MovieSceneKeyInterpolation.AUTO

# ---------- lumiere du trou (decor permanent) ----------
if not eal.does_asset_exist(D + '/M_Trou_Jour'):  # pour changer sa couleur, le supprimer d'abord
    m = at.create_asset('M_Trou_Jour', D, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', True)
    k = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionConstant3Vector)
    k.set_editor_property('constant', unreal.LinearColor(40.0, 36.0, 28.0, 1))
    unreal.MaterialEditingLibrary.connect_material_property(k, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(m)
    eal.save_asset(D + '/M_Trou_Jour')

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.set_current_level_by_name('SL_C2a_Mante')
acteurs = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for nom in ('Trou_Ciel', 'Trou_Faisceau', 'Trou_Halo'):
    if nom in acteurs:
        eas.destroy_actor(acteurs[nom])

disque = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(F[0], F[1], -1600), unreal.Rotator())
disque.static_mesh_component.set_static_mesh(eal.load_asset('/Engine/BasicShapes/Cylinder'))
disque.static_mesh_component.set_material(0, eal.load_asset(D + '/M_Trou_Jour'))
disque.static_mesh_component.set_collision_profile_name('NoCollision')
disque.static_mesh_component.set_editor_property('cast_shadow', False)
disque.set_actor_scale3d(unreal.Vector(4.6, 4.6, 0.05))
disque.set_actor_label('Trou_Ciel')

spot = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(F[0], F[1], -1660), unreal.Rotator(roll=0, pitch=-90, yaw=0))
c = spot.spot_light_component
c.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
c.set_editor_property('intensity', 300000.0)
c.set_editor_property('attenuation_radius', 2600.0)
c.set_editor_property('inner_cone_angle', 18.0)
c.set_editor_property('outer_cone_angle', 44.0)
c.set_editor_property('light_color', unreal.Color(r=255, g=240, b=205, a=255))
c.set_editor_property('volumetric_scattering_intensity', 4.0)
spot.set_actor_label('Trou_Faisceau')

halo = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(F[0], F[1], -2200), unreal.Rotator())
c = halo.point_light_component
c.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
c.set_editor_property('intensity', 10000.0)
c.set_editor_property('attenuation_radius', 2800.0)
c.set_editor_property('light_color', unreal.Color(r=255, g=235, b=200, a=255))
c.set_editor_property('cast_shadows', False)
halo.set_actor_label('Trou_Halo')
for a in (disque, spot, halo):
    a.set_folder_path('Arene_Mantis/Lumiere')

# ---------- sequence ----------
# ne jamais supprimer l'asset : le Blueprint qui le joue perdrait sa reference
if eal.does_asset_exist(D + '/LS_PurifMante'):
    seq = eal.load_asset(D + '/LS_PurifMante')
    for b in list(unreal.MovieSceneSequenceExtensions.get_bindings(seq)):
        unreal.MovieSceneBindingExtensions.remove(b)
    for t in list(unreal.MovieSceneSequenceExtensions.get_tracks(seq)):
        unreal.MovieSceneSequenceExtensions.remove_track(seq, t)
else:
    seq = at.create_asset('LS_PurifMante', D, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
seq.set_playback_start(0)
seq.set_playback_end(FIN)


def spawnable(cls, nom, regler=None):
    tmp = eas.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0), unreal.Rotator())
    if regler:
        regler(tmp)
    b = EXT.add_spawnable_from_instance(seq, tmp)
    b.set_display_name(nom)
    eas.destroy_actor(tmp)
    return b


def transform(b, cles):
    """cles : [(frame, (x,y,z), (roll,pitch,yaw), echelle, interpolation)]"""
    s = b.add_track(unreal.MovieScene3DTransformTrack).add_section()
    s.set_range(0, FIN)
    ch = s.get_all_channels()
    for f, p, r, e, i in cles:
        for k, v in enumerate(list(p) + list(r) + [e, e, e]):
            ch[k].add_key(unreal.FrameNumber(f), float(v), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, i)


def vise(p, c):
    dx, dy, dz = c[0] - p[0], c[1] - p[1], c[2] - p[2]
    return (0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))


def rel(base, dx, dy, dz):
    return (base[0] + dx, base[1] + dy, base[2] + dz)


# fee : apparait a l'epaule du heros, vole en arc, tourne autour de la fontaine, revient
def fee(a):
    a.skeletal_mesh_component.set_skeletal_mesh_asset(eal.load_asset('/Game/Art/Characters/Fee/SK_Fee'))
    a.skeletal_mesh_component.set_collision_profile_name('NoCollision')


epaule = rel(HEROS, 40, -50, 185)
dessus = rel(F, 0, 0, 230)
devant = rel(F, -90, 110, 200)
trajet = [
    (0, epaule, 0.01, CST), (36, epaule, 0.01, AUTO), (50, epaule, 1.6, AUTO), (90, rel(epaule, 10, -20, 25), 1.6, AUTO),
    (125, rel(HEROS, 180, -40, 270), 1.6, AUTO), (160, rel(F, -200, 170, 290), 1.6, AUTO), (185, devant, 1.6, AUTO),
    (215, rel(F, 110, 90, 220), 1.6, AUTO), (245, rel(F, 80, -120, 240), 1.6, AUTO), (275, rel(F, -110, -60, 230), 1.6, AUTO),
    (300, dessus, 1.6, AUTO), (340, rel(F, -90, 100, 220), 1.6, AUTO), (385, rel(epaule, 20, -30, 20), 1.6, AUTO),
    (405, epaule, 1.6, AUTO), (FIN, epaule, 0.01, AUTO)]


def lacet(i):
    """la fee regarde ou elle va ; son mesh regarde +Y a yaw 0"""
    j, k = max(i - 1, 0), min(i + 1, len(trajet) - 1)
    dx, dy = trajet[k][1][0] - trajet[j][1][0], trajet[k][1][1] - trajet[j][1][1]
    if math.hypot(dx, dy) < 5:
        dx, dy = F[0] - trajet[i][1][0], F[1] - trajet[i][1][1]
    return (0, 0, math.degrees(math.atan2(dy, dx)) - 90)


b = spawnable(unreal.SkeletalMeshActor, 'Fee', fee)
transform(b, [(f, p, lacet(i), e, interp) for i, (f, p, e, interp) in enumerate(trajet)])
piste = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
for deb, fin, anim in ((0, 185, 'A_Fee_Vol'), (185, 335, 'A_Fee_Purifie'), (335, FIN, 'A_Fee_Vol')):
    s = piste.add_section()
    s.set_range(deb, fin)
    p = s.get_editor_property('params')
    p.set_editor_property('animation', eal.load_asset('/Game/Art/Characters/Fee/' + anim))
    s.set_editor_property('params', p)


def lampe(intensite, rayon, couleur):
    def regler(a):
        c = a.point_light_component
        c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        c.set_editor_property('intensity', intensite)
        c.set_editor_property('attenuation_radius', rayon)
        c.set_editor_property('light_color', couleur)
        c.set_editor_property('cast_shadows', False)
    return regler


lueur = spawnable(unreal.PointLight, 'Lueur_Fee', lampe(150.0, 420.0, unreal.Color(r=255, g=215, b=140, a=255)))
transform(lueur, [(f, rel(p, 0, 0, 30) if f >= 36 else (0, 0, -20000), (0, 0, 0), 1.0, interp) for f, p, e, interp in trajet])
# eclat au moment de la transformation
eclat = spawnable(unreal.PointLight, 'Eclat', lampe(9000.0, 1400.0, unreal.Color(r=255, g=240, b=200, a=255)))
loin = (0, 0, -20000)
transform(eclat, [(0, loin, (0, 0, 0), 1.0, CST), (251, rel(F, 0, 0, 260), (0, 0, 0), 1.0, CST), (290, loin, (0, 0, 0), 1.0, CST)])
appoint = spawnable(unreal.PointLight, 'Appoint_Personnages', lampe(1500.0, 900.0, unreal.Color(r=185, g=200, b=255, a=255)))
transform(appoint, [(0, rel(HEROS, 150, -120, 330), (0, 0, 0), 1.0, CST)])


def camera(focale):
    def regler(a):
        c = a.get_cine_camera_component()
        fb = c.get_editor_property('filmback')
        fb.set_editor_property('sensor_width', 36.0)
        fb.set_editor_property('sensor_height', 15.1)
        c.set_editor_property('filmback', fb)
        c.set_editor_property('current_focal_length', focale)
        c.set_editor_property('constrain_aspect_ratio', True)
        fs = c.get_editor_property('focus_settings')
        fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE)
        c.set_editor_property('focus_settings', fs)
    return regler


montage = seq.add_track(unreal.MovieSceneCameraCutTrack)


def plan(nom, deb, fin, focale, cles):
    """cles : [(frame, position, point vise)]"""
    b = spawnable(unreal.CineCameraActor, nom, camera(focale))
    transform(b, [(f, p, vise(p, c), 1.0, AUTO) for f, p, c in cles])
    s = montage.add_section()
    s.set_range(deb, fin)
    s.set_camera_binding_id(EXT.get_binding_id(seq, b))


# 1 : le heros, la fee apparait
plan('Cam1_Apparition', 0, 90, 35.0, [(0, rel(HEROS, 330, -260, 190), rel(HEROS, 0, 10, 140)), (90, rel(HEROS, 270, -230, 200), rel(HEROS, 20, -20, 170))])
# 2 : on la suit jusqu'a la fontaine
plan('Cam2_Vol', 90, 185, 26.0, [(90, rel(HEROS, -260, 230, 260), rel(HEROS, 60, -90, 220)), (140, rel(HEROS, -200, 200, 300), rel(F, -150, 150, 240)), (185, rel(F, -460, 450, 280), rel(F, -40, 50, 140))])
# 3 : tour de la fontaine pendant la purification
plan('Cam3_Tour', 185, 310, 22.0, [(185, rel(F, -540, 210, 230), rel(F, 0, 0, 160)), (230, rel(F, -430, -340, 250), rel(F, 0, 0, 160)), (275, rel(F, -90, -560, 270), rel(F, 0, 0, 155)), (310, rel(F, 210, -520, 250), rel(F, 0, 0, 155))])
# 4 : plan large, la lumiere tombe du trou ; la fee revient au heros
plan('Cam4_Large', 310, FIN, 20.0, [(310, rel(F, 300, 800, 230), rel(F, -60, 60, 260)), (FIN, rel(F, 370, 920, 300), rel(F, -110, 120, 220))])

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
eal.save_asset(D + '/LS_PurifMante')
print('LS_PurifMante ok : %d liaisons' % len(EXT.get_bindings(seq)))

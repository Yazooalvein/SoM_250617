"""NAR-Colosse -- l'accroche des mines : grondement, appels du Colosse dans le puits, repliques du forgeron.

Editeur, L_Monde_Acte1 ouvert : g = {'call_tool': call_tool, 'unreal': unreal} ; exec(fichier, g) ;
await g['construire']()   (Blueprints) puis g['poser']()   (zones et statue dans le monde). Relancable.
Les repliques sont provisoires : elles sont toutes ici.
"""
import math
import unreal

eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
DIR = '/Game/Systems/Story'
SECOUSSE = DIR + '/BP_CS_Grondement'
ZONE = DIR + '/BP_StoryTrigger'
FORGERON = DIR + '/BP_NPC_Forgeron'
HERO = '/Game/Characters/Players/Blueprint/BP_SoM_HeroCharacter'
WS = '/Game/Systems/World/BP_WorldStateComponent'
GM = '/Game/Core/BP_SoM_GameMode'
MSG = '/Game/UI/Widgets/Tutorial/UI_TutorialMessage'

AVANT = "« Le Colosse est descendu dans les mines. Depuis ces grondements, il n'est pas remonté. »"
APRES = "« Te voilà entier ! Et lui aussi... » — Le Colosse : « Sous la pierre, une voix m'a parlé. Gnome. »"

# nom, boss qui annule, secousse, texte, position (monde 'm' : est, nord, z / puits 'p' : angle, rayon, z local)
EVENEMENTS = [
    ('Event_Grondement_Village', 'Boss_Jewel', True, "La montagne gronde... Quelque chose remue sous le village.",
     ('m', 138.0, 577.0, 70.0)),
    ('Event_Colosse_Palier1', 'Boss_Jewel', True, "Très loin en bas, une voix appelle.", ('p', 15.0, 2200.0, 5800.0)),
    ('Event_Colosse_Palier2', 'Boss_Jewel', False, "« ...Quelqu'un ?... » La voix monte du puits.",
     ('p', 285.0, 2200.0, 4600.0)),
    ('Event_Colosse_Palier3', 'Boss_Jewel', True, "« Ici ! Méfie-toi des parois ! »", ('p', 195.0, 2200.0, 3400.0)),
]


def ref(p):
    return p + '.' + p.split('/')[-1]


async def ecrire(p, dsl, scope='EventGraph'):
    await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=ref(p), dsl=dsl, scope=scope)


async def compiler(p):
    r = await call_tool('BlueprintToolsets.BlueprintToolset.CompileBlueprint', blueprint={'refPath': ref(p)},
                        bWarningsAsErrors=True)
    eal.save_asset(p, only_if_is_dirty=False)
    return r


def blueprint(p, parent):
    if eal.does_asset_exist(p):
        return eal.load_asset(p), False
    f = unreal.BlueprintFactory()
    f.set_editor_property('parent_class', parent)
    return at.create_asset(p.split('/')[-1], DIR, unreal.Blueprint, f), True


def secousse():
    bp, neuf = blueprint(SECOUSSE, unreal.DefaultCameraShakeBase)
    bel.compile_blueprint(bp)
    cdo = unreal.get_default_object(eal.load_blueprint_class(SECOUSSE))
    motif = unreal.new_object(unreal.PerlinNoiseCameraShakePattern, outer=cdo, name='Motif')
    motif.set_editor_property('duration', 2.2)
    motif.set_editor_property('blend_in_time', 0.3)
    motif.set_editor_property('blend_out_time', 0.9)
    for axe, ampl, freq in (('x', 3.0, 9.0), ('y', 4.0, 11.0), ('z', 6.0, 13.0)):
        s = motif.get_editor_property(axe)
        s.set_editor_property('amplitude', ampl)
        s.set_editor_property('frequency', freq)
        motif.set_editor_property(axe, s)
    for axe in ('pitch', 'yaw', 'roll'):
        s = motif.get_editor_property(axe)
        s.set_editor_property('amplitude', 0.0)
        motif.set_editor_property(axe, s)
    cdo.set_editor_property('root_shake_pattern', motif)
    eal.save_asset(SECOUSSE, only_if_is_dirty=False)


def message(texte, ordre, nom='_m'):
    return """(bind NOM (`|CreateWidget` "%s.%s_C" (`GameplayStatics.GetPlayerController` 0) ""))
      (set `%s.Message` NOM %s)
      (`UserWidget.AddToViewport` NOM %d)""".replace('NOM', nom) % (MSG, MSG.split('/')[-1], MSG, texte, ordre)


def zone_dsl():
    poussiere = ''.join("""
        (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/VFX/Hit/NS_Hit_Stone.NS_Hit_Stone" (+ (`Actor.K2_GetActorLocation` :`self` _h) (`KismetMathLibrary.MakeVector` %.1f %.1f %.1f)))"""
                        % p for p in ((220, 80, 260), (-90, 250, 300), (60, -230, 240), (-240, -60, 330), (330, -120, 280)))
    return """(event `self.ReceiveActorBeginOverlap`
  (params (OtherActor))
  (if (== OtherActor (`GameplayStatics.GetPlayerPawn` 0))
    (bind _h (cast `%(hero)s` (`GameplayStatics.GetPlayerCharacter` 0)))
    (bind _ws (`%(hero)s.WorldState` _h))
    (bind _tue (`%(ws)s.IsBossDefeated` _ws (`self.BossInterdit`)))
    (if (and (not _tue) (not (`%(ws)s.IsFeatureUnlocked` _ws (`self.EventID`))))
      (`%(ws)s.UnlockFeature` _ws (`self.EventID`))
      %(msg)s
      (if (`self.bSecousse`)
        (`PlayerController.ClientStartCameraShake` :`self` (`GameplayStatics.GetPlayerController` 0) :`Shake` "%(cs)s_C" :`Scale` 1.0)%(poussiere)s)
      (`%(gm)s.AutoSave` (cast `%(gm)s` (`GameplayStatics.GetGameMode`))))))
""" % dict(hero=HERO, ws=WS, gm=GM, cs=ref(SECOUSSE), msg=message('(`self.Texte`)', 10), poussiere=poussiere)


async def zone():
    bp, neuf = blueprint(ZONE, unreal.Actor)
    if neuf:
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        sl = unreal.SubobjectDataBlueprintFunctionLibrary
        racine = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        h, _ = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=racine, new_class=unreal.BoxComponent,
                                                                  blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text('Zone'))
        c = sl.get_object_for_blueprint(sl.get_data(h), bp)
        c.set_editor_property('box_extent', unreal.Vector(400, 400, 260))
        c.set_collision_profile_name('Trigger')
        for nom, t in (('EventID', 'name'), ('BossInterdit', 'name'), ('Texte', 'text'), ('bSecousse', 'bool')):
            bel.add_member_variable(bp, nom, bel.get_basic_type_by_name(t))
            bel.set_blueprint_variable_instance_editable(bp, nom, True)
        bel.compile_blueprint(bp)
    await ecrire(ZONE, zone_dsl())
    return await compiler(ZONE)


def forgeron_dsl():
    nain = '/Game/Art/Characters/Nain/A_Nain_'
    return """(event `self.ReceiveBeginPlay`
  (`SkeletalMeshComponent.PlayAnimation` (`self.Nain`) "%(n)sForge.A_Nain_Forge" true)
  (`KismetSystemLibrary.K2_SetTimer` :`Object` self :`FunctionName` "MajColosse" :`Time` 1.0 :`bLooping` true))

(event `MajColosse`
  (bind _h (cast `%(hero)s` (`GameplayStatics.GetPlayerCharacter` 0)))
  (bind _tue (`%(ws)s.IsBossDefeated` (`%(hero)s.WorldState` _h) "Boss_Jewel"))
  (bind _statues (`GameplayStatics.GetAllActorsWithTag` "ColosseVillage"))
  (for _s _statues
    (`Actor.SetActorHiddenInGame` :`self` _s :`bNewHidden` (not _tue))
    (`Actor.SetActorEnableCollision` :`self` _s :`bNewActorEnableCollision` _tue)))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind _foundwidgets (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` "/Game/UI/Widgets/Forge/UI_Forge.UI_Forge_C"))
  (bind _returnvalue (> (`KismetArrayLibrary.Array_Length` _foundwidgets) 0))
  (if (!= _returnvalue (`self.bEnDiscussion`))
    (set `self.bEnDiscussion` _returnvalue)
    (if (`self.bEnDiscussion`)
      (`SkeletalMeshComponent.PlayAnimation` (`self.Nain`) "%(n)sAttente.A_Nain_Attente" true)
      (`SceneComponent.K2_SetWorldRotation` (`self.Nain`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (- (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` (`GameplayStatics.GetPlayerCharacter` 0)))) 90.0)) false false)
      (bind _h2 (cast `%(hero)s` (`GameplayStatics.GetPlayerCharacter` 0)))
      (if (`%(ws)s.IsBossDefeated` (`%(hero)s.WorldState` _h2) "Boss_Jewel")
        %(apres)s
        (else
          %(avant)s))
      (else
        (`SkeletalMeshComponent.PlayAnimation` (`self.Nain`) "%(n)sForge.A_Nain_Forge" true)
        (`SceneComponent.K2_SetRelativeRotation` (`self.Nain`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 -90.0) false false)
        (set `self.PosAnim` 0.0)))
    (elif (`self.bEnDiscussion`)
      _
      (elif (and (< (`self.PosAnim`) 0.99) (>= (`SkeletalMeshComponent.GetPosition` (`self.Nain`)) 0.99))
        (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/VFX/Hit/NS_Hit_Block.NS_Hit_Block" (`KismetMathLibrary.TransformLocation` (`self.GetTransform`) (`KismetMathLibrary.MakeVector` 71.0 17.0 56.0))))))
  (set `self.PosAnim` (`SkeletalMeshComponent.GetPosition` (`self.Nain`))))
""" % dict(n=nain, hero=HERO, ws=WS, apres=message('"%s"' % APRES, 10, '_apres'), avant=message('"%s"' % AVANT, 10, '_avant'))


async def construire():
    secousse()
    a = await zone()
    await ecrire(FORGERON, forgeron_dsl())
    b = await compiler(FORGERON)
    return {'zone': a, 'forgeron': b}


def poser():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    V, SL = unreal.Vector, unreal.SystemLibrary
    assert w.get_name() == 'L_Monde_Acte1'
    decal = unreal.Transform(location=V(66100, 22600, 1000), rotation=unreal.Rotator(roll=0, pitch=0, yaw=-167.5))
    statue_antre = None
    for a in list(eas.get_all_level_actors()):
        nom = a.get_actor_label()
        if nom == 'Colosse_Sorti':
            statue_antre = a
        if nom.startswith('Event_') or nom == 'Colosse_Village':
            eas.destroy_actor(a)
    classe = eal.load_blueprint_class(ZONE)
    for eid, boss, sec, texte, pos in EVENEMENTS:
        if pos[0] == 'm':
            assert les.set_current_level_by_name('SL_C2_Souterrain')
            p = V(pos[2] * 100, pos[1] * 100, pos[3] * 100 + 150)
        else:
            assert les.set_current_level_by_name('SL_C2_Puits')
            r = math.radians(pos[1])
            p = unreal.MathLibrary.transform_location(decal, V(pos[2] * math.cos(r), pos[2] * math.sin(r), pos[3] + 150))
        a = eas.spawn_actor_from_class(classe, p)
        a.set_actor_label(eid)
        a.set_folder_path('Recit')
        for k, v in (('EventID', eid), ('BossInterdit', boss), ('Texte', texte), ('bSecousse', sec)):
            a.set_editor_property(k, v)
    # statue du Colosse pres de la forge (meme mesh que dans l'antre), cachee tant que le Jewel vit
    assert les.set_current_level_by_name('SL_C2_Souterrain')
    sm = statue_antre.static_mesh_component.static_mesh
    ech = statue_antre.get_actor_scale3d()
    forge = [a for a in eas.get_all_level_actors() if a.get_actor_label() == 'PNJ_Forgeron'][0].get_actor_location()
    place = None
    for r in (320, 420, 520):
        for k in range(12):
            c = V(forge.x + r * math.cos(k * 0.524), forge.y + r * math.sin(k * 0.524), forge.z)
            sol = SL.line_trace_single_by_profile(w, V(c.x, c.y, c.z + 150), V(c.x, c.y, c.z - 250), 'Pawn', False, [],
                                                  unreal.DrawDebugTrace.NONE, True)
            if sol is None:
                continue
            z = sol.to_tuple()[4].z
            h = SL.capsule_trace_single_by_profile(w, V(c.x, c.y, z + 200), V(c.x, c.y, z + 205), 90, 180, 'Pawn',
                                                   False, [], unreal.DrawDebugTrace.NONE, True)
            if h is None and abs(z - (forge.z - 100)) < 120:
                place = V(c.x, c.y, z)
                break
        if place:
            break
    assert place, 'pas de place pres de la forge'
    vers = math.degrees(math.atan2(forge.y - place.y, forge.x - place.x))
    s = eas.spawn_actor_from_object(sm, place, unreal.Rotator(roll=0, pitch=0, yaw=vers))
    s.set_actor_scale3d(ech)
    o, e = s.get_actor_bounds(False)
    s.set_actor_location(V(place.x, place.y, place.z + (place.z - (o.z - e.z))), False, True)
    s.set_actor_label('Colosse_Village')
    s.set_folder_path('Recit')
    s.tags = ['ColosseVillage']
    s.set_actor_hidden_in_game(True)
    s.set_actor_enable_collision(False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    return {'zones': len(EVENEMENTS), 'statue': [int(place.y), int(place.x), int(place.z)]}

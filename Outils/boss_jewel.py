"""ENEMY-Jewel -- boss des mines (Docs/Architecture/Boss_Jewel.md) : BP_Boss_Jewel, BP_JewelRock, DT_Prog_Jewel.

Editeur : g = {'call_tool': call_tool, 'unreal': unreal} ; exec(fichier, g) ; await g['construire_jewel']()
Relancable. La mise en place dans l'antre est dans jewel_arene.py.
"""
import json
import re
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
exec(open(PROJ + 'Outils/boss_acte1.py', encoding='utf-8').read(), globals())
TM = open(PROJ + 'Outils/tables_mobs.py', encoding='utf-8').read()
exec(TM[TM.index("import json"):TM.index('eal = unreal.EditorAssetLibrary')], globals())

lib = unreal.DataTableFunctionLibrary
JDIR = BOSS_DIR + '/Jewel'
ROC = JDIR + '/BP_JewelRock'
PATH = BOSS_DIR + '/BP_Boss_Jewel'
REF = PATH + '.BP_Boss_Jewel'
STAT = '/Game/Characters/Enemies/Components/BP_EnemyStatsComponent'
HERO_P = '(`GameplayStatics.GetPlayerCharacter` 0)'
TRACE = []

BOSS['Jewel'] = dict(
    art='JewelEater', nom='Jewel, mangeur de montagne', id='Boss_Jewel', niveau=13, table='Jewel',
    echelle=3.0, rayon=250, demi=250, vitesse=240, balayage=550, onde=450,
    montages={'Griffes': ('Attack_Claw', [(0.8, 'SweepHit'), (1.5, 'SweepHit')]),
              'Balayage': ('Attack_Claw', [(0.05, 'AlerteBalayage'), (1.15, 'Balayage')]),
              'Plongee': ('Idle', [(0.1, 'Plonger')]),
              'DoublePlongee': ('Idle', [(0.1, 'DoublePlonger')]),
              'Eboulement': ('Attack_Claw', [(0.9, 'Eboulement')])},
    attaques=[('Griffes', 0, 560, 2.6, 3, 1, 'Griffes'), ('Balayage', 0, 600, 6, 2, 1, 'Balayage'),
              ('Charge', 450, 3500, 11, 2, 1, 'Plongee'), ('Eboulement', 0, 3500, 13, 2.5, 2, 'Eboulement'),
              ('DoubleCharge', 0, 3500, 12, 3, 3, 'DoublePlongee')],
    zones=[(0, 0, 300, 1.2, False)])


def table():
    chemin = '/Game/Characters/Enemies/Data/DT_Prog_Jewel'
    if not eal.does_asset_exist(chemin):
        eal.duplicate_asset('/Game/Characters/Enemies/Data/DT_Prog_Sporgnon', chemin)
    lignes = []
    for n in range(1, 26):
        d = max(0, round(std_def(n) + 3))
        lignes.append({'Name': str(n), 'HealthMax': round(std_pv(n) * 6.0), 'Attaque': round((5 + 1.4 * (n - 1)) * 1.5),
                       'Defense': d, 'Resistance': d + 3, 'Vitesse': 1, 'VitesseAttaque': 1, 'TenaciteEtat': 90,
                       'EssenceDrop': round(cout_heros(n) * 1.5 * 1.7)})
    assert lib.fill_data_table_from_json_string(unreal.load_asset(chemin), json.dumps(lignes))
    eal.save_asset(chemin, only_if_is_dirty=False)
    drops = unreal.load_asset('/Game/Systems/Items/DT_EnemyDrops')
    rows = [r for r in json.loads(lib.export_data_table_to_json_string(drops)) if r['EnemyID'] != 'Jewel']
    rows.append({'Name': 'Jewel_Fragment_S', 'ItemID': 'Fragment_S', 'QtyMin': 6, 'QtyMax': 6, 'EnemyID': 'Jewel',
                 'Chance': 1.0})
    assert lib.fill_data_table_from_json_string(drops, json.dumps(rows))
    eal.save_asset('/Game/Systems/Items/DT_EnemyDrops', only_if_is_dirty=False)


async def ecrire(ref, dsl, scope=None):
    kw = dict(assetPath=ref, dsl=dsl)
    if scope:
        kw['scope'] = scope
    TRACE.append(scope or 'EventGraph ' + ref.split('.')[-1])
    return await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', **kw)


async def variable(ref, nom, type_, tableau=False):
    bp = eal.load_asset(ref.split('.')[0])
    deja = [str(v) for v in bel.list_member_variable_names(bp)] if hasattr(bel, 'list_member_variable_names') else []
    if nom in deja:
        return
    t = {'bool': 'bool', 'int': 'int', 'real': 'real', 'name': 'name'}.get(type_)
    if type_ == 'vector':
        pt = bel.get_struct_type(unreal.Vector.static_struct())
    elif type_ == 'sequence':
        pt = bel.get_object_reference_type(unreal.AnimSequence.static_class())
    else:
        pt = bel.get_basic_type_by_name(t)
    if tableau:
        pt = bel.get_array_type(pt)
    bel.add_member_variable(bp, nom, pt)


# ---------------------------------------------------------------- rocher
ROC_DSL = """
(event `self.ReceiveBeginPlay`
  (`PrimitiveComponent.SetCollisionEnabled` :`self` (`self.Roc`) :`NewType` "NoCollision"))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (not (`self.bPose`))
    (set `self.Ecoule` (+ (`self.Ecoule`) DeltaSeconds))
    (bind _a (`KismetMathLibrary.FClamp` (/ (`self.Ecoule`) (`KismetMathLibrary.FMax` (`self.Delai`) 0.1)) 0.0 1.0))
    (`SceneComponent.K2_SetRelativeLocation` :`self` (`self.Roc`) :`NewLocation` (`KismetMathLibrary.MakeVector` 0.0 0.0 (* 1500.0 (- 1.0 (* _a _a)))))
    (if (>= (`self.Ecoule`) (`self.Delai`))
      (set `self.bPose` true)
      (if (`self.bReste`)
        (`PrimitiveComponent.SetCollisionEnabled` :`self` (`self.Roc`) :`NewType` "QueryAndPhysics")
        (else (`Actor.K2_DestroyActor` :`self` self))))))
"""


async def rocher():
    mesh = JDIR + '/SM_JewelRock'
    if not eal.does_directory_exist(JDIR):
        eal.make_directory(JDIR)
    if not eal.does_asset_exist(mesh):
        eal.duplicate_asset('/Game/Maps/Test/Puits/SM_Puits_Bloc', mesh)
    if not eal.does_asset_exist(ROC):
        f = unreal.BlueprintFactory()
        f.set_editor_property('parent_class', unreal.Actor)
        bp = at.create_asset('BP_JewelRock', JDIR, unreal.Blueprint, f)
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        sl = unreal.SubobjectDataBlueprintFunctionLibrary
        racine = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        h, _ = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=racine,
                                                                  new_class=unreal.StaticMeshComponent,
                                                                  blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text('Roc'))
        c = sl.get_object_for_blueprint(sl.get_data(h), bp)
        sm = unreal.load_asset(mesh)
        bb = sm.get_bounding_box()
        k = 280.0 / max(bb.max.x - bb.min.x, bb.max.y - bb.min.y)
        c.set_editor_property('static_mesh', sm)
        c.set_editor_property('relative_scale3d', unreal.Vector(k, k, k))
        c.set_editor_property('can_character_step_up_on', unreal.CanBeCharacterBase.ECB_NO)
        c.set_material(0, unreal.load_asset('/Game/Art/Ground/MI_Peau_Basalte'))
        for nom, t in (('Delai', 'real'), ('Ecoule', 'real'), ('bReste', 'bool'), ('bPose', 'bool')):
            bel.add_member_variable(bp, nom, bel.get_basic_type_by_name(t))
        for nom in ('Delai', 'bReste'):
            bel.set_blueprint_variable_instance_editable(bp, nom, True)
        bel.compile_blueprint(bp)
        unreal.get_default_object(eal.load_blueprint_class(ROC)).set_editor_property('tags', ['RocherJewel'])
    await ecrire(ROC + '.BP_JewelRock', ROC_DSL)
    bp = eal.load_asset(ROC)
    bel.compile_blueprint(bp)
    eal.save_asset(ROC, only_if_is_dirty=False)


# ---------------------------------------------------------------- boss
VARS = (('Centre', 'vector', False), ('DepartC', 'vector', False), ('ArriveeC', 'vector', False), ('Etat', 'int', False),
        ('T0', 'real', False), ('DureeC', 'real', False), ('bTouche', 'bool', False), ('AngleSortie', 'real', False),
        ('Ecart', 'real', False), ('ChargesRestantes', 'int', False), ('TempsDos', 'real', False),
        ('DerniereRuade', 'real', False), ('bEtourdi', 'bool', False), ('Angles', 'real', True),
        ('AnimCourse', 'sequence', False), ('AnimRecul', 'sequence', False), ('AnimRepos', 'sequence', False), ('bIntro', 'bool', False))

FONCTIONS = {
    # zone au sol a une position monde ; Mul 0 = annonce visuelle seule
    'ZoneA': """
(fn `ZoneA`
  (params (Pos :type "Vector Structure") (Rayon :type "Float (double-precision)") (Annonce :type "Float (double-precision)") (Mul :type "Float (double-precision)"))
  (bind _z (`|SpawnActorFromClass` "%s.BP_GroundAOE_C" (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` (.x Pos) (.y Pos) (- (.z (`self.Centre`)) (`CapsuleComponent.GetScaledCapsuleHalfHeight` (`self.CapsuleComponent`)))) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" self self))
  (set `%s.Damage` _z (* (`%s.GetStatValue` (`self.EnemyStats`) "Attaque") Mul))
  (set `%s.Radius` _z Rayon)
  (set `%s.WarnTime` _z Annonce))
""" % (AOE, AOE, STAT, AOE, AOE),
    'Dire': """
(fn `Dire`
  (params (Texte :type "Text"))
  (bind _w (`|CreateWidget` "/Game/UI/Widgets/Tutorial/UI_TutorialMessage.UI_TutorialMessage_C" (`GameplayStatics.GetPlayerController` 0) ""))
  (set `/Game/UI/Widgets/Tutorial/UI_TutorialMessage.Message` _w Texte)
  (`UserWidget.AddToViewport` _w 0))
""",
    # sous terre : invisible et intouchable
    'Cacher': """
(fn `Cacher`
  (params (bCache :type Boolean))
  (`Actor.SetActorHiddenInGame` :`self` self :`bNewHidden` bCache)
  (`Actor.SetActorEnableCollision` :`self` self :`bNewActorEnableCollision` (not bCache)))
""",
    # pendant une charge : ni IA, ni deplacement, ni rotation ; le heros n'est pas pousse
    'Figer': """
(fn `Figer`
  (params (bFige :type Boolean))
  (bind _ai (cast `AIController` (`Pawn.GetController` :`self` self) :!pure true))
  (bind _cerveau (`AIController.BrainComponent` _ai))
  (if bFige
    (`/Game/Characters/Enemies/Patterns/BP_EnemyPatternComponent.StopPattern` (`self.BossPatterns`))
    (`BrainComponent.StopLogic` :`self` _cerveau :`Reason` "Jewel")
    (`CharacterMovementComponent.DisableMovement` :`self` (`self.CharacterMovement`))
    (set `CharacterMovementComponent.bUseControllerDesiredRotation` (`self.CharacterMovement`) false)
    (`PrimitiveComponent.SetCollisionResponseToChannel` :`self` (`self.CapsuleComponent`) :`Channel` "ECC_Pawn" :`NewResponse` "ECR_Ignore")
    (else
      (`CharacterMovementComponent.SetMovementMode` :`self` (`self.CharacterMovement`) :`NewMovementMode` "MOVE_Walking")
      (set `CharacterMovementComponent.bUseControllerDesiredRotation` (`self.CharacterMovement`) true)
      (`PrimitiveComponent.SetCollisionResponseToChannel` :`self` (`self.CapsuleComponent`) :`Channel` "ECC_Pawn" :`NewResponse` "ECR_Block")
      (`BrainComponent.RestartLogic` :`self` _cerveau))))
""",
    'Lumieres': """
(fn `Lumieres`
  (params (bNoir :type Boolean))
  (bind _a (`GameplayStatics.GetAllActorsWithTag` "LumiereAntre"))
  (for _l _a
    (`Actor.SetActorHiddenInGame` :`self` _l :`bNewHidden` bNoir)))
""",
    'Montrer': """
(fn `Montrer`
  (params (Etiquette :type Name) (bVisible :type Boolean))
  (bind _a (`GameplayStatics.GetAllActorsWithTag` Etiquette))
  (for _x _a
    (`Actor.SetActorHiddenInGame` :`self` _x :`bNewHidden` (not bVisible))))
""",
    'Nettoyer': """
(fn `Nettoyer`
  (bind _a (`GameplayStatics.GetAllActorsWithTag` "RocherJewel"))
  (for _r _a
    (`Actor.K2_DestroyActor` :`self` _r)))
""",
    'Rocher': """
(fn `Rocher`
  (params (Pos :type "Vector Structure") (Delai :type "Float (double-precision)") (bReste :type Boolean))
  (bind _r (`|SpawnActorFromClass` "%s.BP_JewelRock_C" (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` (.x Pos) (.y Pos) (- (.z (`self.Centre`)) (- (`CapsuleComponent.GetScaledCapsuleHalfHeight` (`self.CapsuleComponent`)) 60.0))) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" self self))
  (set `%s.Delai` _r Delai)
  (set `%s.bReste` _r bReste))
""" % (ROC, ROC, ROC),
    # le trou le plus proche de l'angle demande, parmi ceux de l'arene
    'ChoisirTrou': """
(fn `ChoisirTrou`
  (params (Angle :type "Float (double-precision)"))
  (set `self.Ecart` 999.0)
  (for _t (`self.Angles`)
    (bind _d (`KismetMathLibrary.Abs` (`KismetMathLibrary.NormalizeAxis` (- _t Angle))))
    (if (< _d (`self.Ecart`))
      (set `self.Ecart` _d)
      (set `self.AngleSortie` _t))))
""",
    'Lancer': """
(fn `Lancer`
  (params (Arrivee :type "Vector Structure") (Vitesse :type "Float (double-precision)") (NouvelEtat :type Integer))
  (set `self.DepartC` (`Actor.K2_GetActorLocation` :`self` self))
  (set `self.ArriveeC` Arrivee)
  (set `self.DureeC` (`KismetMathLibrary.FMax` (/ (`KismetMathLibrary.Vector_Distance` (`self.DepartC`) Arrivee) Vitesse) 0.25))
  (set `self.T0` (`GameplayStatics.GetTimeSeconds`))
  (set `self.bTouche` false)
  (set `self.Etat` NouvelEtat)
  (`Actor.K2_SetActorRotation` :`self` self :`NewRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.DepartC`) Arrivee)))))
""",
}

EVENTS = """
(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  ; le Jewel est pose au centre de l'antre ; il reste sous la montagne jusqu'a la rencontre
  (set `self.Centre` (`Actor.K2_GetActorLocation` :`self` self))
  (`self.Cacher` true))

(event `self.HandleBossEvent`
  (params (EventName))
  (if (== EventName "SweepHit")
    (`self.DoSweepHit`)
    (elif (== EventName "AlerteBalayage")
      (`self.ZoneA` (+ (`Actor.K2_GetActorLocation` :`self` self) (* (`Actor.GetActorForwardVector` :`self` self) 300.0)) 350.0 1.1 0.0)
      (elif (== EventName "Balayage")
        (`self.Balayer`)
        (elif (== EventName "Plonger")
          (set `self.ChargesRestantes` 0)
          (`self.Plonger`)
          (elif (== EventName "DoublePlonger")
            (set `self.ChargesRestantes` 1)
            (`self.Plonger`)
            (elif (== EventName "Eboulement")
              (`self.Ebouler`))))))))

(event `Balayer`
  ; demi-cercle devant la bete
  (bind _e (- (`Actor.K2_GetActorLocation` :`self` %(hero)s) (`Actor.K2_GetActorLocation` :`self` self)))
  (`PlayerController.ClientStartCameraShake` :`self` (`GameplayStatics.GetPlayerController` 0) :`Shake` "/Game/Systems/Camera/CS_EnemyDeath.CS_EnemyDeath_C")
  (if (and (<= (`KismetMathLibrary.VSizeXY` _e) (`self.SweepRange`)) (>= (`KismetMathLibrary.Dot_VectorVector` (`Actor.GetActorForwardVector` :`self` self) (`KismetMathLibrary.Normal` _e)) 0.0))
    (`self.DamageHero` 2.3)))

(event `Plonger`
  (`self.Figer` true)
  (bind _ici (- (`Actor.K2_GetActorLocation` :`self` self) (`self.Centre`)))
  (`self.ChoisirTrou` (`KismetMathLibrary.DegAtan2` (.y _ici) (.x _ici)))
  (`self.Dire` "Le Colosse : Il rentre dans la roche !")
  (`self.Lancer` (+ (`self.Centre`) (`KismetMathLibrary.MakeVector` (* 1600.0 (`KismetMathLibrary.DegCos` (`self.AngleSortie`))) (* 1600.0 (`KismetMathLibrary.DegSin` (`self.AngleSortie`))) 0.0)) 1600.0 1))

(event `Surgir`
  ; sortie d'un trou a peu pres a l'oppose du heros ; la ligne de charge est annoncee au sol
  (set `self.Etat` 2)
  (`self.Cacher` true)
  (bind _h (- (`Actor.K2_GetActorLocation` :`self` %(hero)s) (`self.Centre`)))
  (`self.ChoisirTrou` (+ (`KismetMathLibrary.DegAtan2` (.y _h) (.x _h)) (`KismetMathLibrary.RandomFloatInRange` 110.0 250.0)))
  (bind _trou (+ (`self.Centre`) (`KismetMathLibrary.MakeVector` (* 1600.0 (`KismetMathLibrary.DegCos` (`self.AngleSortie`))) (* 1600.0 (`KismetMathLibrary.DegSin` (`self.AngleSortie`))) 0.0)))
  (bind _v (- (`Actor.K2_GetActorLocation` :`self` %(hero)s) _trou))
  (bind _dir (`KismetMathLibrary.Normal` (`KismetMathLibrary.MakeVector` (.x _v) (.y _v) 0.0)))
  (set `self.ArriveeC` (+ _trou (* _dir (`KismetMathLibrary.FClamp` (+ (`KismetMathLibrary.VSizeXY` _v) 700.0) 1200.0 2700.0))))
  (bind _c (- (`self.ArriveeC`) (`self.Centre`)))
  (if (> (`KismetMathLibrary.VSizeXY` _c) 1400.0)
    (set `self.ArriveeC` (+ (`self.Centre`) (* (`KismetMathLibrary.Normal` _c) 1400.0))))
  (`Actor.K2_SetActorLocation` :`self` self :`NewLocation` _trou)
  (`self.ZoneA` _trou 350.0 1.4 0.0)
  (`self.ZoneA` (`KismetMathLibrary.VLerp` _trou (`self.ArriveeC`) 0.3) 200.0 1.4 0.0)
  (`self.ZoneA` (`KismetMathLibrary.VLerp` _trou (`self.ArriveeC`) 0.6) 200.0 1.4 0.0)
  (`self.ZoneA` (`KismetMathLibrary.VLerp` _trou (`self.ArriveeC`) 0.9) 200.0 1.4 0.0)
  (`PlayerController.ClientStartCameraShake` :`self` (`GameplayStatics.GetPlayerController` 0) :`Shake` "/Game/Systems/Camera/CS_HitReceived.CS_HitReceived_C")
  (`KismetSystemLibrary.Delay` 1.4)
  (if (and (== (`self.Etat`) 2) (`self.bEncounterActive`))
    (`self.Cacher` false)
    (`self.Lancer` (`self.ArriveeC`) 1350.0 3)
    (bind _anim (`AnimInstance.PlaySlotAnimationAsDynamicMontage` :`self` (`SkeletalMeshComponent.GetAnimInstance` :`self` (`self.SkeletalMesh`)) :`Asset` (`self.AnimCourse`) :`SlotNodeName` "DefaultSlot" :`InPlayRate` 1.5 :`LoopCount` 4))))

(event `FinEtape`
  (if (== (`self.Etat`) 1)
    (`self.Surgir`)
    (else
      (set `self.Etat` 0)
      (if (> (`self.ChargesRestantes`) 0)
        (set `self.ChargesRestantes` (- (`self.ChargesRestantes`) 1))
        (`self.Surgir`)
        (else (`self.Figer` false))))))

(event `Percuter`
  ; il a charge dans un rocher : sonne, grande ouverture
  (set `self.Etat` 0)
  (set `self.ChargesRestantes` 0)
  (set `self.bEtourdi` true)
  (`/Game/Systems/Combat/BPFL_CombatFX.SpawnShockwave` (- (`Actor.K2_GetActorLocation` :`self` self) (`KismetMathLibrary.MakeVector` 0.0 0.0 (`CapsuleComponent.GetScaledCapsuleHalfHeight` (`self.CapsuleComponent`)))) 450.0)
  (`PlayerController.ClientStartCameraShake` :`self` (`GameplayStatics.GetPlayerController` 0) :`Shake` "/Game/Systems/Camera/CS_EnemyDeath.CS_EnemyDeath_C")
  (`self.Dire` "Il s'est brise le bec sur la roche : frappe !")
  (bind _anim (`AnimInstance.PlaySlotAnimationAsDynamicMontage` :`self` (`SkeletalMeshComponent.GetAnimInstance` :`self` (`self.SkeletalMesh`)) :`Asset` (`self.AnimRecul`) :`SlotNodeName` "DefaultSlot" :`InPlayRate` 0.5 :`LoopCount` 2))
  (`KismetSystemLibrary.Delay` 3.2)
  (if (and (`self.bEtourdi`) (not (`self.bIsDead`)))
    (set `self.bEtourdi` false)
    (`self.Figer` false)))

(event `Ebouler`
  (`self.Nettoyer`)
  (`self.Dire` "Le plafond ! Bouge !")
  (`PlayerController.ClientStartCameraShake` :`self` (`GameplayStatics.GetPlayerController` 0) :`Shake` "/Game/Systems/Camera/CS_EnemyDeath.CS_EnemyDeath_C")
  (bind _h (`Actor.K2_GetActorLocation` :`self` %(hero)s))
  (`self.ZoneA` _h 200.0 1.3 2.0)
  (`self.Rocher` _h 1.3 false)
  (bind _p1 (+ (`self.Centre`) (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.RandomFloatInRange` 300.0 1100.0) (`KismetMathLibrary.RandomFloatInRange` 300.0 1100.0) 0.0)))
  (`self.ZoneA` _p1 200.0 1.5 2.0)
  (`self.Rocher` _p1 1.5 true)
  (bind _p2 (+ (`self.Centre`) (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.RandomFloatInRange` -1100.0 -300.0) (`KismetMathLibrary.RandomFloatInRange` 100.0 900.0) 0.0)))
  (`self.ZoneA` _p2 200.0 1.7 2.0)
  (`self.Rocher` _p2 1.7 true)
  (bind _p3 (+ (`self.Centre`) (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.RandomFloatInRange` -600.0 600.0) (`KismetMathLibrary.RandomFloatInRange` -1200.0 -500.0) 0.0)))
  (`self.ZoneA` _p3 200.0 1.9 2.0)
  (`self.Rocher` _p3 1.9 true)
  (bind _p4 (+ _h (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.RandomFloatInRange` -600.0 600.0) (`KismetMathLibrary.RandomFloatInRange` -600.0 600.0) 0.0)))
  (`self.ZoneA` _p4 200.0 2.1 2.0)
  (`self.Rocher` _p4 2.1 false))

(event `Ruer`
  ; le heros reste colle dans son dos
  (`self.ZoneA` (`Actor.K2_GetActorLocation` :`self` self) 450.0 0.8 0.0)
  (bind _anim (`AnimInstance.PlaySlotAnimationAsDynamicMontage` :`self` (`SkeletalMeshComponent.GetAnimInstance` :`self` (`self.SkeletalMesh`)) :`Asset` (`self.AnimRecul`) :`SlotNodeName` "DefaultSlot"))
  (`KismetSystemLibrary.Delay` 0.8)
  (if (and (`self.bEncounterActive`) (== (`self.Etat`) 0) (not (`self.bIsDead`)))
    (`/Game/Systems/Combat/BPFL_CombatFX.SpawnShockwave` (- (`Actor.K2_GetActorLocation` :`self` self) (`KismetMathLibrary.MakeVector` 0.0 0.0 (`CapsuleComponent.GetScaledCapsuleHalfHeight` (`self.CapsuleComponent`)))) 450.0)
    (if (<= (`KismetMathLibrary.VSizeXY` (- (`Actor.K2_GetActorLocation` :`self` %(hero)s) (`Actor.K2_GetActorLocation` :`self` self))) 450.0)
      (`self.DamageHero` 1.7))))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  ; la rencontre est ouverte par la base (declencheur d'arene) : ne pas surcharger StartEncounter (erreur interne du
  ; compilateur), on detecte son debut ici
  (if (and (`self.bEncounterActive`) (not (`self.bIsDead`)))
    (if (not (`self.bIntro`))
      (set `self.bIntro` true)
      (`self.Entree`)
      (else (`self.Combattre` DeltaSeconds)))))

(event `Combattre`
  (params (DeltaSeconds :type "Float (double-precision)"))
    (if (or (== (`self.Etat`) 1) (== (`self.Etat`) 3))
      (bind _a (`KismetMathLibrary.FClamp` (/ (- (`GameplayStatics.GetTimeSeconds`) (`self.T0`)) (`self.DureeC`)) 0.0 1.0))
      (`Actor.K2_SetActorLocation` :`self` self :`NewLocation` (`KismetMathLibrary.VLerp` (`self.DepartC`) (`self.ArriveeC`) _a))
      (if (== (`self.Etat`) 3)
        (bind _ecart (- (`Actor.K2_GetActorLocation` :`self` %(hero)s) (`Actor.K2_GetActorLocation` :`self` self)))
        (if (and (not (`self.bTouche`)) (< (`KismetMathLibrary.VSizeXY` _ecart) 270.0))
          (set `self.bTouche` true)
          (`self.DamageHero` 3.0))
        (bind _rocs (`GameplayStatics.GetAllActorsWithTag` "RocherJewel"))
        (for _r _rocs
          (if (and (== (`self.Etat`) 3) (< (`KismetMathLibrary.VSizeXY` (- (`Actor.K2_GetActorLocation` :`self` _r) (`Actor.K2_GetActorLocation` :`self` self))) 400.0))
            (`Actor.K2_DestroyActor` :`self` _r)
            (`self.Percuter`))))
      (if (and (>= _a 1.0) (or (== (`self.Etat`) 1) (== (`self.Etat`) 3)))
        (`self.FinEtape`))
      (else
        (if (and (== (`self.Etat`) 0) (not (`self.bEtourdi`)))
          (bind _v (- (`Actor.K2_GetActorLocation` :`self` %(hero)s) (`Actor.K2_GetActorLocation` :`self` self)))
          (if (and (< (`KismetMathLibrary.Dot_VectorVector` (`Actor.GetActorForwardVector` :`self` self) (`KismetMathLibrary.Normal` _v)) -0.1) (< (`KismetMathLibrary.VSizeXY` _v) 500.0))
            (set `self.TempsDos` (+ (`self.TempsDos`) DeltaSeconds))
            (else (set `self.TempsDos` 0.0)))
          (if (and (> (`self.TempsDos`) 1.0) (> (- (`GameplayStatics.GetTimeSeconds`) (`self.DerniereRuade`)) 6.0))
            (set `self.TempsDos` 0.0)
            (set `self.DerniereRuade` (`GameplayStatics.GetTimeSeconds`))
            (`self.Ruer`))))))

(event `Entree`
  (set `self.ChargesRestantes` 0)
  (set `self.Etat` 2)
  (`self.Figer` true)
  (`self.Dire` "Le Colosse : Il arrive ! Ne reste pas sur sa route !")
  (`KismetSystemLibrary.Delay` 1.5)
  (`self.Surgir`))

(event `/Game/Systems/Fight/BPI_TakeDamage.ReceiveDamage`
  (params (DamageAmount) (Instigator) (Causer))
  (`parent.ReceiveDamage` DamageAmount Instigator Causer)
  (if (and (== (`self.Phase`) 2) (not (`self.bIsDead`)) (<= (/ (`%(stat)s.GetStatValue` (`self.EnemyStats`) "HealthCurrent") (`%(stat)s.GetStatValue` (`self.EnemyStats`) "HealthMax")) 0.3))
    (set `self.Phase` 3)
    (`/Game/Characters/Enemies/Patterns/BP_EnemyPatternComponent.SetPhase` (`self.BossPatterns`) 3)
    (`self.OnPhaseChanged` 3)))

(event `self.OnPhaseChanged`
  (params (NewPhase))
  (if (== NewPhase 2)
    (`self.Dire` "Le Colosse : La montagne se fend !")
    (elif (== NewPhase 3)
      (`self.Lumieres` true)
      (`self.Dire` "Il a brise les lumieres...")
      (`KismetSystemLibrary.Delay` 5.0)
      (if (and (== (`self.Phase`) 3) (not (`self.bIsDead`)))
        (`self.Montrer` "LanterneColosse" true)
        (`self.Dire` "Le Colosse : Tiens ! De la lumiere !")))))

(event `self.OnPlayerDied`
  (`parent.OnPlayerDied`)
  (set `self.bIntro` false)
  (set `self.Etat` 0)
  (set `self.bEtourdi` false)
  (set `self.ChargesRestantes` 0)
  (`self.Nettoyer`)
  (`self.Lumieres` false)
  (`self.Montrer` "LanterneColosse" false)
  (`self.Figer` false)
  (`Actor.K2_SetActorLocation` :`self` self :`NewLocation` (`self.Centre`))
  (`self.Cacher` true))

(event `self.KillMeNow`
  (set `self.Etat` 0)
  (set `self.bEtourdi` false)
  (`self.Cacher` false)
  (`self.Nettoyer`)
  (`self.Lumieres` false)
  (`self.Montrer` "ColosseSorti" true)
  (`self.Dire` "Le Colosse : Tu l'as eu... Sors-moi de cette fente !")
  (`parent.KillMeNow`))
""" % {'hero': HERO_P, 'stat': STAT}


async def boss():
    await un_boss('Jewel')
    bp = eal.load_asset(PATH)
    for nom, type_, tableau in VARS:
        await variable(REF, nom, type_, tableau)
    bel.compile_blueprint(bp)
    # les fonctions et evenements existent avant qu'on les appelle : signatures d'abord
    for nom, dsl in FONCTIONS.items():
        await fonction(bp, REF, nom, dsl)
    bel.compile_blueprint(bp)
    await ecrire(REF, EVENTS)
    bel.compile_blueprint(bp)
    cdo = unreal.get_default_object(eal.load_blueprint_class(PATH))
    for k, v in (('Angles', [60.0, 105.0, 150.0, -120.0, -75.0, -30.0]),
                 ('AnimCourse', unreal.load_asset('/Game/Art/Mobs/JewelEater/A_JewelEater_Run')),
                 ('AnimRecul', unreal.load_asset('/Game/Art/Mobs/JewelEater/A_JewelEater_Hit')),
                 ('lock_dot_offset', 40.0), ('Phase2Threshold', 0.6)):
        cdo.set_editor_property(k, v)
    cdo.set_editor_property('TurnRate', 90.0)
    patterns = []
    for s_ in cdo.get_editor_property('patterns'):
        s_ = s_.copy()
        txt = s_.export_text()
        if 'AM_B_JewelEater_Griffes' in txt or 'AM_B_JewelEater_Balayage' in txt:
            s_.import_text(re.sub(r'(PlayRate_14_[0-9A-F]+=)[0-9.]+', r'\g<1>0.85', txt))
        patterns.append(s_)
    cdo.set_editor_property('patterns', patterns)
    lu = await call_tool('BlueprintToolsets.BlueprintDslToolset.Read', assetPath=REF, scope='DoSweepHit')
    d = lu['dsl']
    if ' 0.5))' in d:
        await ecrire(REF, d.replace(' 0.5))', ' 0.7))'), 'DoSweepHit')
    bel.compile_blueprint(bp)
    eal.save_asset(PATH, only_if_is_dirty=False)


async def construire_jewel():
    table()
    await rocher()
    await boss()
    return 'ok'

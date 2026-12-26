"""ENEMY-Acte1, lot 3 -- BP_GroundAOE : zone d'attaque au sol annoncee, reutilisable par tous les boss.

Le lanceur pose Damage / Radius / WarnTime juste apres SpawnActor ; BombMesh (composant Bombe) est
facultatif : affiche et tombe pendant l'annonce si bBombe est vrai.
Usage : execute_python, g = {'call_tool': call_tool} ; exec(fichier, g) ; await g['construire']()
"""
import unreal

DOSSIER = '/Game/Characters/Enemies/Patterns/Attacks'
BP = DOSSIER + '/BP_GroundAOE'
MAT = DOSSIER + '/M_ZoneSol'
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
bel = unreal.BlueprintEditorLibrary

DSL = """
(event `self.ReceiveBeginPlay`
  ; le lanceur pose Damage / Radius / WarnTime apres SpawnActor : on attend une image
  (`KismetSystemLibrary.Delay` 0.05
    (:`then`
      (`SceneComponent.SetRelativeScale3D` :`self` (`self.Disque`) :`NewScale3D` (`KismetMathLibrary.MakeVector` (/ (`self.Radius`) 50.0) (/ (`self.Radius`) 50.0) 0.02))
      (`SceneComponent.SetVisibility` :`self` (`self.Bombe`) :`bNewVisibility` (`self.bBombe`))
      (`KismetSystemLibrary.Delay` (`self.WarnTime`)
        (:`then` (`self.Exploser`))))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (double-precision)"))
  (set `self.Elapsed` (+ (`self.Elapsed`) DeltaSeconds))
  (`SceneComponent.K2_SetRelativeLocation` :`self` (`self.Bombe`) :`NewLocation` (`KismetMathLibrary.MakeVector` 0.0 0.0 (`KismetMathLibrary.Lerp` 900.0 30.0 (`KismetMathLibrary.FClamp` (/ (`self.Elapsed`) (`KismetMathLibrary.FMax` (`self.WarnTime`) 0.1)) 0.0 1.0)))))

(event `Exploser`
  (bind _ecart (- (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerCharacter` 0)) (`self.K2_GetActorLocation`)))
  (`PlayerController.ClientStartCameraShake` (`GameplayStatics.GetPlayerController` 0) "/Game/Systems/Camera/CS_EnemyDeath.CS_EnemyDeath_C" 1.0 "World" (struct))
  (if (and (<= (`KismetMathLibrary.VSizeXY` _ecart) (`self.Radius`)) (< (`KismetMathLibrary.Abs` (.z _ecart)) 250.0))
    (message `/Game/Systems/Fight/BPI_TakeDamage.ReceiveDamage` (`GameplayStatics.GetPlayerCharacter` 0) (`self.Damage`) (`self.GetOwner`) self))
  (`self.K2_DestroyActor`))
"""


def materiau():
    if eal.does_asset_exist(MAT):
        return eal.load_asset(MAT)
    m = at.create_asset('M_ZoneSol', DOSSIER, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    mel = unreal.MaterialEditingLibrary
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property('constant', unreal.LinearColor(1.0, 0.08, 0.02, 1.0))
    o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200)
    o.set_editor_property('r', 0.45)
    mel.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(o, '', unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m)
    eal.save_asset(MAT, only_if_is_dirty=False)
    return m


def composant(bp, sds, parent, classe, nom):
    p = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=classe, blueprint_context=bp)
    h, raison = sds.add_new_subobject(p)
    sds.rename_subobject(h, unreal.Text(nom))
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    return lib.get_object_for_blueprint(lib.get_data(h), bp)


async def construire():
    mat = materiau()
    if not eal.does_asset_exist(BP):
        f = unreal.BlueprintFactory()
        f.set_editor_property('parent_class', unreal.Actor)
        bp = at.create_asset('BP_GroundAOE', DOSSIER, unreal.Blueprint, f)
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        racine = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        disque = composant(bp, sds, racine, unreal.StaticMeshComponent, 'Disque')
        disque.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Cylinder'))
        disque.set_material(0, mat)
        bombe = composant(bp, sds, racine, unreal.StaticMeshComponent, 'Bombe')
        for c in (disque, bombe):
            c.set_collision_profile_name('NoCollision')
        maillage = unreal.load_asset('/Game/Art/Mobs/Artificier/SM_Prop_BombeArtificier')
        if maillage is None:
            trouves = [a for a in eal.list_assets('/Game/Art', True) if 'BombeArtificier' in a and '/SM_' in a]
            maillage = unreal.load_asset(trouves[0]) if trouves else unreal.load_asset('/Engine/BasicShapes/Sphere')
        bombe.set_editor_property('static_mesh', maillage)
        reel = bel.get_basic_type_by_name('real')
        booleen = bel.get_basic_type_by_name('bool')
        for nom, t in (('Damage', reel), ('Radius', reel), ('WarnTime', reel), ('Elapsed', reel), ('bBombe', booleen)):
            bel.add_member_variable(bp, nom, t)
        bel.compile_blueprint(bp)
        cdo = unreal.get_default_object(eal.load_blueprint_class(BP))
        cdo.set_editor_property('Damage', 10.0)
        cdo.set_editor_property('Radius', 250.0)
        cdo.set_editor_property('WarnTime', 1.1)
    ecrit = await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=BP + '.BP_GroundAOE', dsl=DSL)
    bp = eal.load_asset(BP)
    bel.compile_blueprint(bp)
    eal.save_asset(BP, only_if_is_dirty=False)
    return {'avertissements': ecrit.get('warnings', []), 'bombe': str(maillage_bombe(bp))}


def maillage_bombe(bp):
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = lib.get_object_for_blueprint(lib.get_data(h), bp)
        if o and o.get_name().startswith('Bombe'):
            m = o.get_editor_property('static_mesh')
            return m.get_name() if m else None

"""ENEMY-Acte1, lots 3 et 4 -- boss Fauve, Artificier, Gardien (BP_Boss_*), sur le modele de la Mante.

Chaque boss est une copie de BP_Enemy_Boss1 (enfant de BP_Enemy_Boss_Base) : memes fonctions
(DoSweepHit, DoLeapTakeoff, DoLeapImpact, DamageHero), plus PoserZone (BP_GroundAOE), Charger et,
pour l'Artificier, AppelerDrone. Attaques = montages AM_B_* avec AN_EnemyEvent.
Usage : execute_python, g = {'call_tool': call_tool} ; exec(fichier, g) ; await g['construire'](['...'])
"""
import unreal

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
bel = unreal.BlueprintEditorLibrary
AL = unreal.AnimationLibrary

BOSS_DIR = '/Game/Characters/Enemies/Boss'
MODELE = BOSS_DIR + '/BP_Enemy_Boss1'
NOTIF = '/Game/Characters/Enemies/Animations/AN_EnemyEvent'
AOE = '/Game/Characters/Enemies/Patterns/Attacks/BP_GroundAOE'
DRONE = '/Game/Characters/Enemies/Blueprints/BP_Enemy_DroneBraise'
STATS = '/Game/Characters/Enemies/Components/BP_EnemyStatsComponent'

# montage : (clip, [(temps s, evenement)])
# attaque : (nom, portee min, portee max, cooldown, poids, phase min, montage)
BOSS = {
    'Fauve': dict(
        art='FauveObsidienne', nom='Fauve ray\u00e9', id='Boss_Fauve', niveau=17, table='FauveObsidienne',
        echelle=1.4, rayon=150, demi=170, vitesse=420, balayage=450, onde=420,
        montages={'Griffes': ('Attack', [(0.67, 'SweepHit')]),
                  'Bond': ('Attack', [(0.35, 'LeapTakeoff'), (1.15, 'LeapImpact')]),
                  'Charge': ('Attack', [(0.35, 'Charge'), (0.8, 'SweepHit')]),
                  'Rugissement': ('Idle', [(0.6, 'Zones')])},
        attaques=[('Griffes', 0, 420, 2.2, 3, 1, 'Griffes'), ('Bond', 450, 1400, 6, 2, 1, 'Bond'),
                  ('Charge', 500, 1300, 7, 1.5, 1, 'Charge'), ('Rugissement', 0, 1600, 10, 2, 2, 'Rugissement')],
        zones=[(0, 0, 320, 1.1, False), (380, 260, 260, 1.4, False), (-330, -320, 260, 1.7, False)]),
    'Artificier': dict(
        art='Artificier', nom='Artificier imp\u00e9rial', id='Boss_Artificier', niveau=20, table='Artificier',
        echelle=1.1, rayon=55, demi=110, vitesse=360, balayage=300, onde=300,
        montages={'Sabre': ('Attack', [(0.67, 'SweepHit')]),
                  'Bombes': ('Attack', [(0.55, 'Zones')]),
                  'Assaut': ('Attack', [(0.3, 'Charge'), (0.75, 'SweepHit')]),
                  'Drone': ('Idle', [(0.8, 'Drone')])},
        attaques=[('Sabre', 0, 300, 2.0, 3, 1, 'Sabre'), ('Bombes', 350, 1700, 5, 2.5, 1, 'Bombes'),
                  ('Assaut', 400, 1100, 7, 1.5, 1, 'Assaut'), ('Drone', 0, 1700, 22, 3, 2, 'Drone')],
        zones=[(0, 0, 260, 1.2, True), (340, -220, 230, 1.5, True), (-260, 320, 230, 1.8, True)]),
    'Gardien': dict(
        art='Boss2', nom='Gardien des cristaux', id='Boss_Gardien', niveau=9, table='Gardien',
        echelle=2.5, rayon=180, demi=190, vitesse=260, balayage=500, onde=480,
        montages={'Entaille': ('Attack_Slash', [(0.95, 'SweepHit')]),
                  'Frappe': ('Attack_Slam', [(1.2, 'LeapImpact')]),
                  'Tourbillon': ('Attack_Spin', [(0.9, 'LeapImpact'), (1.7, 'LeapImpact')]),
                  'Charge': ('Charge', [(0.15, 'Charge'), (0.7, 'SweepHit')]),
                  'Cristaux': ('Roar', [(1.1, 'Zones')])},
        attaques=[('Entaille', 0, 480, 2.8, 3, 1, 'Entaille'), ('Frappe', 0, 520, 6, 2, 1, 'Frappe'),
                  ('Tourbillon', 0, 540, 9, 1.5, 2, 'Tourbillon'), ('Charge', 550, 1400, 7, 2, 1, 'Charge'),
                  ('Cristaux', 0, 1600, 9, 2, 2, 'Cristaux')],
        zones=[(0, 0, 280, 1.2, False), (420, 0, 230, 1.45, False), (-420, 0, 230, 1.7, False),
               (0, 420, 230, 1.95, False), (0, -420, 230, 2.2, False)]),
}


def dossier(c):
    return '/Game/Art/Mobs/' + c['art']


def montage(c, nom, clip, events):
    d, art = dossier(c), c['art']
    path = '%s/AM_B_%s_%s' % (d, art, nom)
    if eal.does_asset_exist(path):
        return path
    seq = eal.load_asset('%s/A_%s_%s' % (d, art, clip))
    f = unreal.AnimMontageFactory()
    f.set_editor_property('source_animation', seq)
    f.set_editor_property('target_skeleton', seq.get_editor_property('skeleton'))
    m = at.create_asset('AM_B_%s_%s' % (art, nom), d, unreal.AnimMontage, f)
    AL.add_animation_notify_track(m, 'Boss')
    cls = eal.load_blueprint_class(NOTIF)
    for t, ev in events:
        AL.add_animation_notify_event(m, 'Boss', t, cls).set_editor_property('EventName', ev)
    eal.save_asset(path, only_if_is_dirty=False)
    return path


def montage_mort(c):
    d, art = dossier(c), c['art']
    path = '%s/AM_%s_Death' % (d, art)
    if not eal.does_asset_exist(path):
        seq = eal.load_asset('%s/A_%s_Death' % (d, art))
        f = unreal.AnimMontageFactory()
        f.set_editor_property('source_animation', seq)
        f.set_editor_property('target_skeleton', seq.get_editor_property('skeleton'))
        m = at.create_asset('AM_%s_Death' % art, d, unreal.AnimMontage, f)
        m.set_editor_property('enable_auto_blend_out', False)
        eal.save_asset(path, only_if_is_dirty=False)
    return path


async def abp(c):
    d, art = dossier(c), c['art']
    path = '%s/ABP_%s' % (d, art)
    if eal.does_asset_exist(path):
        return path
    sk = eal.load_asset('%s/SK_%s' % (d, art))
    a = eal.duplicate_asset('/Game/Art/Mobs/Sporgnon/ABP_Sporgnon', path)
    a.set_editor_property('target_skeleton', sk.get_editor_property('skeleton'))
    seq = lambda n: '%s/A_%s_%s.A_%s_%s' % (d, art, n, art, n)
    dsl = ("(animgraph `AnimGraph`\n  (bind Hop (`SequencePlayer` :`Sequence` %s))\n"
           "  (bind Idle (`SequencePlayer` :`Sequence` %s))\n"
           "  (bind Locomotion (`TwoWayBlend` :`A` Idle :`B` Hop :`Alpha` (`KismetMathLibrary.MapRangeClamped` (`self.Speed`) 0.0 100.0 0.0 1.0)))\n"
           "  (bind Montages (`Slot` :`Source` Locomotion))\n  (bind Root_0 (`Root` :`Result` Montages)))\n") % (seq('Walk'), seq('Idle'))
    await call_tool('AnimBlueprintToolset.AnimBlueprintDslToolset.Write', assetPath='%s.ABP_%s' % (path, art), dsl=dsl)
    bel.compile_blueprint(a)
    eal.save_asset(path, only_if_is_dirty=False)
    return path


def pose_zone(z):
    return "(`self.PoserZone` %.1f %.1f %.1f %.2f %s)" % (z[0], z[1], z[2], z[3], 'true' if z[4] else 'false')


async def graphe(cle, c, ref):
    """Remplace la branche SpawnShards heritee de la Mante par Charge / Zones / Drone (Edit cible)."""
    lu = await call_tool('BlueprintToolsets.BlueprintDslToolset.Read', assetPath=ref, scope='EventGraph')
    dsl = lu['dsl']
    debut = dsl.find('(elif (== EventName "SpawnShards")')
    if debut < 0:
        return                                  # deja fait
    fin_txt = '(`self.SpawnShard` 20.0)'
    ancien = dsl[debut:dsl.find(fin_txt, debut) + len(fin_txt)]
    nouveau = ('(elif (== EventName "Charge") (`self.Charger`) (elif (== EventName "Zones") '
               + ' '.join(pose_zone(z) for z in c['zones']))
    nouveau += ' (elif (== EventName "Drone") (`self.AppelerDrone`)))' if cle == 'Artificier' else ')'
    await call_tool('BlueprintToolsets.BlueprintDslToolset.Edit', assetPath=ref, scope='EventGraph',
                    revision=lu['revision'], edits=[{'oldString': ancien, 'newString': nouveau}])


ZONE_DSL = """
(fn `PoserZone`
  (params (OffsetX :type "Float (double-precision)") (OffsetY :type "Float (double-precision)") (Rayon :type "Float (double-precision)") (Annonce :type "Float (double-precision)") (AvecBombe :type Boolean))
  (bind _p (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerCharacter` 0)))
  (bind _z (`|SpawnActorFromClass` "%s.BP_GroundAOE_C" (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` (+ (.x _p) OffsetX) (+ (.y _p) OffsetY) (- (.z _p) 88.0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" self self))
  (set `%s.Damage` _z (`%s.GetStatValue` (`self.EnemyStats`) "Attaque"))
  (set `%s.Radius` _z Rayon)
  (set `%s.WarnTime` _z Annonce)
  (set `%s.bBombe` _z AvecBombe))
""" % (AOE, AOE, STATS, AOE, AOE, AOE)

CHARGE_DSL = """
(fn `Charger`
  (bind _ecart (- (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerCharacter` 0)) (`self.K2_GetActorLocation`)))
  (bind _dir (`KismetMathLibrary.Normal2D` (`KismetMathLibrary.Conv_VectorToVector2D` _ecart)))
  (`self.LaunchCharacter` (* (`KismetMathLibrary.Conv_Vector2DToVector` _dir 0.15) 2200.0) true true))
"""

DRONE_DSL = """
(fn `AppelerDrone`
  (bind _d (`|SpawnActorFromClass` "%s.BP_Enemy_DroneBraise_C" (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 0.0 0.0 250.0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AdjustIfPossibleButAlwaysSpawn" "MultiplyWithRoot" self :`EnemyLevel` 19))
  (`Actor.SetLifeSpan` :`self` _d :`InLifespan` 30.0))
""" % DRONE


def sous_objets(bp):
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        data = lib.get_data(h)
        o = lib.get_object_for_blueprint(data, bp)
        if o:
            out[str(lib.get_variable_name(data))] = o
    return out


async def fonction(bp, ref, nom, dsl):
    if not any(g.get_name() == nom for g in bel.list_graphs(bp)):
        bel.add_function_graph(bp, nom)
    r = await call_tool('BlueprintToolsets.BlueprintDslToolset.Write', assetPath=ref, dsl=dsl, scope=nom)
    return r.get('warnings', [])


async def un_boss(cle):
    c = BOSS[cle]
    d, art = dossier(c), c['art']
    path = '%s/BP_Boss_%s' % (BOSS_DIR, cle)
    ref = '%s.BP_Boss_%s' % (path, cle)
    montages = {n: montage(c, n, clip, ev) for n, (clip, ev) in c['montages'].items()}
    mort = montage_mort(c)
    anim = await abp(c)
    bp = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(MODELE, path)

    avert = []
    avert += await fonction(bp, ref, 'PoserZone', ZONE_DSL)
    avert += await fonction(bp, ref, 'Charger', CHARGE_DSL)
    if cle == 'Artificier':
        avert += await fonction(bp, ref, 'AppelerDrone', DRONE_DSL)
    await graphe(cle, c, ref)
    bel.compile_blueprint(bp)

    so = sous_objets(bp)
    cdo = unreal.get_default_object(eal.load_blueprint_class(path))
    mesh = so['SkeletalMesh']
    mesh.set_editor_property('skeletal_mesh_asset', eal.load_asset('%s/SK_%s' % (d, art)))
    mesh.set_editor_property('anim_class', eal.load_blueprint_class(anim))
    mesh.set_editor_property('relative_location', unreal.Vector(0, 0, -c['demi']))
    mesh.set_editor_property('relative_rotation', unreal.Rotator(roll=0, pitch=0, yaw=-90))
    mesh.set_editor_property('relative_scale3d', unreal.Vector(c['echelle'], c['echelle'], c['echelle']))
    cap = cdo.get_editor_property('capsule_component')
    cap.set_editor_property('capsule_radius', float(c['rayon']))
    cap.set_editor_property('capsule_half_height', float(c['demi']))
    cdo.get_editor_property('character_movement').set_editor_property('max_walk_speed', float(c['vitesse']))
    for o in so.values():
        if 'EnemyStats' in o.get_name():
            o.set_editor_property('ProgressionTable', eal.load_asset('/Game/Characters/Enemies/Data/DT_Prog_' + c['table']))

    modele = cdo.get_editor_property('patterns')[0]
    patterns = []
    for nom, mini, maxi, cd, poids, phase, m in c['attaques']:
        s = modele.copy()
        am = "/Script/Engine.AnimMontage'%s.%s'" % (montages[m], montages[m].split('/')[-1])
        s.import_text(
            '(PatternName_2_5FCBB702423A4F34B165C3BBE50CADAA="%s",RangeMin_4_F792745A47F61D808B958CA57D4B75FA=%s,'
            'RangeMax_6_A39EC5FD4133A146849A4A93D929FD69=%s,Cooldown_8_4E37253942A8B645FA665FA7DFFF74B6=%s,'
            'Weight_10_73337F2A4B4183B3763107AC5B54A7C6=%s,MinPhase_12_C4AB016B459F3975C8397F8D849377C0=%d,'
            'PlayRate_14_5349C51A4D32A00B8430BFAFF5D20694=1,Montage_16_D2246D284D7225D999EAAFB4EA1B23C8="%s")'
            % (nom, mini, maxi, cd, poids, phase, am))
        patterns.append(s)
    for prop, val in (('patterns', patterns), ('BossID', c['id']), ('bHeroCannotDie', False),
                      ('enemy_name', unreal.Text(c['nom'])), ('EnemyLevel', c['niveau']), ('DropID', c['table']),
                      ('lock_dot_offset', c['demi'] * 0.4), ('SweepRange', float(c['balayage'])),
                      ('LeapImpactRadius', float(c['onde'])), ('death_montage', eal.load_asset(mort)),
                      ('hit_montage', None)):
        cdo.set_editor_property(prop, val)
    bel.compile_blueprint(bp)
    eal.save_asset(path, only_if_is_dirty=False)
    cdo = unreal.get_default_object(eal.load_blueprint_class(path))
    return {'patterns': [str(p.export_text())[:60] for p in cdo.get_editor_property('patterns')][:1],
            'nb': len(cdo.get_editor_property('patterns')), 'mort': cdo.get_editor_property('death_montage').get_name(),
            'mesh': sous_objets(bp)['SkeletalMesh'].get_editor_property('skeletal_mesh_asset').get_name(),
            'avertissements': [a[:160] for a in avert if 'kept' not in a]}


async def construire(cles):
    return {cle: await un_boss(cle) for cle in cles}

"""ENEMY-Acte1, lot 1 -- remplace les bouche-trous de C3 / C4a / C4b par les mobs de l'acte 1.

Usage : L_Monde_Acte1 ouverte dans l'editeur, execute_python avec exec(open(<ce fichier>).read()).
Les positions des BP_EnemySpawnPoint sont conservees ; seuls la classe, le niveau et le nom changent.
Relancable : un point est reconnu par son sous-niveau, son groupe et son rang (Spawn_<Mob>_<groupe>_<rang>).
Le groupe SL_C4b 141 (capitaine) n'est pas touche : remplace par le boss Artificier au lot 3.
"""
import re
import unreal

BPD = '/Game/Characters/Enemies/Blueprints/BP_Enemy_'
BRA, CAL, DAR, GOB, GRO = 'Braisillon', 'Calebrasille', 'Dardecendre', 'GobelinCendre', 'Grondver'
CUI, FAU, PIA, DRO = 'Cuirasablon', 'Faucharde', 'PiafPillard', 'DroneBraise'
LOU, KNI = 'Loup', 'Knight'

# sous-niveau : {groupe: (niveau, [mob par rang])}
PLAN = {
    'SL_C3': {
        318: (14, [BRA, BRA, DAR]), 196: (15, [GOB, GOB, BRA]), 238: (15, [GOB, DAR]),
        94: (15, [CAL, CAL, BRA]), 98: (15, [GRO, CAL]), 228: (16, [DAR, GOB]),
        340: (16, [GRO, GRO]), 348: (17, [GOB, GOB, CAL]), 268: (17, [GRO, DAR]),
    },
    'SL_C4a': {
        68: (18, [LOU, LOU, PIA]), 286: (18, [CUI, CUI, PIA]),
        190: (19, [LOU, FAU, CUI]), 334: (19, [FAU, FAU, CUI]),
    },
    'SL_C4b': {
        154: (20, [KNI, KNI]), 90: (20, [PIA, PIA, CUI]), 246: (21, [FAU, CUI, CUI]),
        40: (21, [FAU, PIA]), 187: (22, [KNI, KNI, DRO]),
    },
}

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
fait, paquets = [], {}
for a in eas.get_all_level_actors():
    if 'EnemySpawnPoint' not in a.get_class().get_name():
        continue
    niveau_carte = a.get_path_name().split(':')[0].split('.')[-1]
    m = re.match(r'Spawn_[A-Za-z]+_(\d+)_(\d+)$', a.get_actor_label())
    if niveau_carte not in PLAN or not m:
        continue
    groupe, rang = int(m.group(1)), int(m.group(2))
    if groupe not in PLAN[niveau_carte]:
        continue
    lvl, mobs = PLAN[niveau_carte][groupe]
    mob = mobs[rang]
    classe = unreal.EditorAssetLibrary.load_blueprint_class(BPD + mob)
    a.modify()
    a.set_editor_property('EnemyClass', classe)
    a.set_editor_property('EnemyLevel', lvl)
    a.set_actor_label('Spawn_%s_%d_%d' % (mob, groupe, rang))
    paquets[niveau_carte] = a.get_outermost()
    fait.append((niveau_carte, mob, lvl))

attendu = sum(len(m) for p in PLAN.values() for _, m in p.values())
enregistre = None
if len(fait) == attendu:
    enregistre = unreal.EditorLoadingAndSavingUtils.save_packages(list(paquets.values()), False)
RESULT = {'modifies': len(fait), 'attendu': attendu, 'enregistre': enregistre,
          'par_mob': {m: sum(1 for f in fait if f[1] == m) for m in sorted({f[1] for f in fait})}}

"""SYS-ZoneLevel -- regle EnemyLevel de chaque BP_EnemySpawnPoint de la carte ouverte.

Usage : dans l'editeur (carte ouverte), execute_python avec  exec(open(<ce fichier>).read())
Source des plages : /Game/Systems/Zones/DT_ZoneLevels (ZoneA / ZoneB / ZoneC : MinLevel, MaxLevel).
Methode : chaque spawn a un tag de zone ; niveau = round(Min + t * (Max - Min)),
t = distance au point d'entree de la zone / distance du spawn le plus lointain (0 = debut, 1 = fin).
Les spawns tagues "ZoneSkip" (mini-boss) ne sont pas touches.
Carte : L_C2a_VillageExit_Habille. Pour une autre carte, adapter ZONE_OF et ENTRY.
"""
import json
import math

DT_PATH = '/Game/Systems/Zones/DT_ZoneLevels'
# Zone d'un spawn (d'apres le nom du point) ; les mobs volants (Dardelle) suivent la zone C
ZONE_OF = {
    'ZoneA': ['Spawn_Lapyn_00', 'Spawn_Lapyn_01', 'Spawn_Lapyn_02', 'Spawn_Lapyn_03'],
    'ZoneB': ['Spawn_Lapyn_04', 'Spawn_Lapyn_05', 'Spawn_Sporgnon_06', 'Spawn_Sporgnon_07',
              'Spawn_Sporgnon_08', 'Spawn_Sporgnon_09'],
    'ZoneC': ['Spawn_Dardelle_10', 'Spawn_Lapyn_11', 'Spawn_Dardelle_13', 'Spawn_Dardelle_14',
              'Spawn_Sporgnon_15', 'Spawn_Sporgnon_16', 'Spawn_Dardelle_17', 'Spawn_Dardelle_18'],
}
# Point d'entree de chaque zone (X, Y) : debut du parcours
ENTRY = {'ZoneA': (-7050.0, 1250.0), 'ZoneB': (-7110.0, 7000.0), 'ZoneC': (1818.0, 10669.0)}

dt = unreal.load_asset(DT_PATH)
rows = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
ranges = {r['Name']: (int(r['MinLevel']), int(r['MaxLevel'])) for r in rows}

by_label = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if 'EnemySpawnPoint' in a.get_class().get_name():
        by_label[a.get_actor_label()] = a

report = []
for zone, labels in ZONE_OF.items():
    lo, hi = ranges[zone]
    ex, ey = ENTRY[zone]
    dist = {}
    for lb in labels:
        loc = by_label[lb].get_actor_location()
        dist[lb] = math.hypot(loc.x - ex, loc.y - ey)
    dmax = max(dist.values()) or 1.0
    for lb in labels:
        t = dist[lb] / dmax
        lvl = int(round(lo + t * (hi - lo)))
        a = by_label[lb]
        old = a.get_editor_property('EnemyLevel')
        a.set_editor_property('EnemyLevel', lvl)
        a.tags = [unreal.Name(zone)]
        report.append((lb, zone, round(t, 2), old, lvl))
report

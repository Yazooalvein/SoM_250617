"""ENEMY-Acte1, lot 2 -- tables de progression (niveaux 1 a 25) et butin de chaque ennemi.

Usage : dans l'editeur, execute_python avec exec(open(<ce fichier>).read()). Relancable.
Pour reequilibrer : changer MOBS (profils) ou les courbes, puis relancer.

Courbes de reference (mob standard) :
  PV      70 / 90 / 115 puis +11 par niveau      (~7 coups d'epee du heros a tout niveau)
  Attaque 5 + 1.4 par niveau                     (~8 % des PV du heros)
  Defense 1 / 2 / 3 puis +0.6 ; Resistance = Defense + 3
  Essence cout du niveau heros / 12 (Economy_Drops 10.2), x0.55 faible, x1 standard, x2.2 elite
  Boss    Essence = cout du niveau heros x coefficient
Les lignes deja jouees sont conservees telles quelles (FIGE).
"""
import json
import unreal

DATA = '/Game/Characters/Enemies/Data/'
BPD = '/Game/Characters/Enemies/Blueprints/'
NIVEAUX = range(1, 26)


def cout_heros(n):
    return 50.0 * n ** 1.8 if n <= 9 else 2610.0 + 40 * (n - 9)


def std_pv(n):
    return {1: 70, 2: 90}.get(n, 115 + 11 * (n - 3))


def std_def(n):
    return {1: 1, 2: 2}.get(n, 3 + 0.6 * (n - 3))


# nom : (PV x, Attaque x, Defense +, Tenacite, Essence x)
MOBS = {
    'EnemyBase': (1.2, 1.1, 2, 25, 1.0),
    'Knight': (1.3, 1.15, 4, 35, 1.0),
    'Lapyn': (0.72, 0.8, -1, 20, 0.55),
    'Sporgnon': (1.0, 1.0, 0, 20, 1.0),
    'Dardelle': (0.57, 1.15, -1, 20, 1.0),
    'Loup': (0.85, 1.1, 0, 20, 1.0),
    'Blob': (0.8, 0.9, 3, 20, 0.55),
    'Taupe': (1.8, 1.35, 2, 40, 2.2),
    'Braisillon': (0.8, 1.0, 0, 20, 1.0),
    'Calebrasille': (1.3, 1.1, 1, 30, 1.0),
    'Dardecendre': (0.65, 1.2, 0, 20, 1.0),
    'GobelinCendre': (0.9, 1.05, 0, 20, 1.0),
    'Grondver': (1.8, 1.3, 3, 40, 2.2),
    'Cuirasablon': (1.6, 1.1, 5, 40, 2.2),
    'Faucharde': (0.9, 1.35, 0, 20, 1.0),
    'PiafPillard': (0.7, 1.1, -1, 20, 1.0),
    'DroneBraise': (0.55, 1.15, 0, 20, 0.55),
}
# boss : (PV x, Attaque x, Defense +, Tenacite, Essence x cout du niveau)
BOSS = {
    'GrandLapyn': (1.0, 1.15, 1, 20, 0.17),
    'Boss1': (2.9, 1.3, 1, 90, 0.55),
    'Gardien': (4.5, 1.4, 3, 90, 0.9),
    'FauveObsidienne': (5.0, 1.5, 2, 90, 1.5),
    'Artificier': (4.5, 1.4, 3, 90, 1.6),
}
# (PV, Attaque, Defense, Resistance, Tenacite, Essence) : valeurs deja validees en jeu
FIGE = {
    'EnemyBase': {1: (100, 5, 2, 5, 25, 4), 2: (130, 7, 4, 7, 25, 15), 3: (170, 9, 6, 9, 25, 30)},
    'Lapyn': {1: (50, 4, 0, 3, 20, 2), 2: (65, 5, 1, 4, 20, 8), 3: (85, 7, 2, 6, 20, 17)},
    'Sporgnon': {1: (70, 5, 1, 3, 20, 4), 2: (90, 6, 2, 4, 20, 15), 3: (115, 8, 3, 6, 20, 30)},
    'Dardelle': {1: (40, 6, 0, 3, 20, 4), 2: (52, 7, 0, 4, 20, 15), 3: (68, 9, 1, 5, 20, 30)},
    'GrandLapyn': {5: (140, 12, 4, 10, 20, 150)},
    'Boss1': {5: (400, 14, 4, 10, 90, 500)},
}
# butin des ennemis sans lignes : (objet, chance, quantite). Pas de materiau de forge (a designer).
STD = [('Bonbon', 0.12, 1), ('Noix', 0.08, 1), ('Fragment_S', 0.02, 1)]
ELITE = [('Bonbon', 0.15, 1), ('Noix', 0.10, 1), ('Fragment_S', 0.08, 1)]
FLORE = [('Bonbon', 0.12, 1), ('Herbe', 0.10, 1), ('Fragment_S', 0.02, 1)]
BUTIN = {
    'Knight': STD, 'Braisillon': STD, 'Calebrasille': FLORE, 'Dardecendre': STD, 'GobelinCendre': STD,
    'Grondver': ELITE, 'Cuirasablon': ELITE, 'Faucharde': STD, 'PiafPillard': STD, 'DroneBraise': STD,
    'FauveObsidienne': [('Fragment_S', 1.0, 4)], 'Artificier': [('Fragment_S', 1.0, 5)],
}


def bonus_essence(nom, n):
    """x1.7 a partir du Gardien (niveau 9 et plus), pour approcher le niveau 25 (27/12/2026)."""
    return 1.7 if n >= 9 and nom not in ('GrandLapyn', 'Boss1') else 1.0


def ligne(nom, n):
    if nom in MOBS:
        pv, att, dfs, ten, ess = MOBS[nom]
        essence = cout_heros(n) / 12.0 * ess
    else:
        pv, att, dfs, ten, ess = BOSS[nom]
        essence = cout_heros(n) * ess
    if n in FIGE.get(nom, {}):
        v = FIGE[nom][n]
    else:
        defense = max(0, round(std_def(n) + dfs))
        v = (round(std_pv(n) * pv), round((5 + 1.4 * (n - 1)) * att), defense, defense + 3, ten, round(essence))
    return {'Name': str(n), 'HealthMax': v[0], 'Attaque': v[1], 'Defense': v[2], 'Resistance': v[3],
            'Vitesse': 1, 'VitesseAttaque': 1, 'TenaciteEtat': v[4], 'EssenceDrop': round(v[5] * bonus_essence(nom, n))}


eal = unreal.EditorAssetLibrary
lib = unreal.DataTableFunctionLibrary
problemes, tables = [], {}
for nom in list(MOBS) + list(BOSS):
    chemin = DATA + 'DT_Prog_' + nom
    if not eal.does_asset_exist(chemin):
        eal.duplicate_asset(DATA + 'DT_Prog_Sporgnon', chemin)
    dt = unreal.load_asset(chemin)
    ok = lib.fill_data_table_from_json_string(dt, json.dumps([ligne(nom, n) for n in NIVEAUX]))
    if not ok or len(lib.get_data_table_row_names(dt)) != 25:
        problemes.append(('table', nom))
    eal.save_asset(chemin, only_if_is_dirty=False)
    tables[nom] = dt

# table et butin de chaque Blueprint (le Gardien n'a pas encore de BP)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sl = unreal.SubobjectDataBlueprintFunctionLibrary
branches = 0
for nom in list(MOBS) + list(BOSS):
    chemin = ('/Game/Characters/Enemies/Boss/BP_Enemy_Boss1' if nom == 'Boss1' else
              BPD + ('BP_Enemy_Base' if nom == 'EnemyBase' else 'BP_Enemy_' + nom))
    if not eal.does_asset_exist(chemin):
        continue
    bp = eal.load_asset(chemin)
    stats = None
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sl.get_object_for_blueprint(sl.get_data(h), bp)
        if o and 'EnemyStats' in o.get_name():
            stats = o
    if stats is None:
        problemes.append(('composant', nom))
        continue
    stats.set_editor_property('ProgressionTable', tables[nom])
    if nom in BUTIN:
        unreal.get_default_object(eal.load_blueprint_class(chemin)).set_editor_property('DropID', nom)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_asset(chemin, only_if_is_dirty=False)
    branches += 1

drops = unreal.load_asset('/Game/Systems/Items/DT_EnemyDrops')
rows = [r for r in json.loads(lib.export_data_table_to_json_string(drops)) if r['EnemyID'] not in BUTIN]
for mob, objets in BUTIN.items():
    for objet, chance, qte in objets:
        rows.append({'Name': '%s_%s' % (mob, objet), 'ItemID': objet, 'QtyMin': qte, 'QtyMax': qte,
                     'EnemyID': mob, 'Chance': chance})
if not lib.fill_data_table_from_json_string(drops, json.dumps(rows)):
    problemes.append(('butin', 'DT_EnemyDrops'))
eal.save_asset('/Game/Systems/Items/DT_EnemyDrops', only_if_is_dirty=False)

RESULT = {'tables': len(tables), 'blueprints': branches, 'lignes_butin': len(rows), 'problemes': problemes}

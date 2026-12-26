"""ENEMY-Acte1 -- prepare la forge : recettes 2 -> 3 et materiaux des nouveaux mobs. Relancable.

Deblocages (Nico 26/12) : Gardien -> niveau 2 epee et hache ; Jewel -> niveau 2 epee 2M (et javelot) ;
Artificier -> niveau 3 epee et hache ; Fauve -> niveau 2 fouet et arc. Fouet, arc et javelot ne sont pas
encore des armes : leurs recettes viendront avec leur jalon. Couts inchanges (150 puis 800 Essence).
Le niveau 3 demande les six materiaux du volcan (C3) et du desert (C4a / C4b).
Usage : execute_python avec exec(fichier).
"""
import json
import unreal

lib = unreal.DataTableFunctionLibrary
eal = unreal.EditorAssetLibrary
ITEMS = '/Game/Systems/Items/DT_Item'
DROPS = '/Game/Systems/Items/DT_EnemyDrops'
FORGE = '/Game/Systems/Forge/DT_ForgeRecipes'

# materiau : (nom affiche, mob qui le lache)
MATERIAUX = {
    'Mat_BraiseVive': ('Braise vive', 'Braisillon'),
    'Mat_CorneCendre': ('Corne cendr\u00e9e', 'GobelinCendre'),
    'Mat_EcorceCalcinee': ('\u00c9corce calcin\u00e9e', 'Calebrasille'),
    'Mat_CarapaceSable': ('Carapace de sable', 'Cuirasablon'),
    'Mat_LameFaucharde': ('Lame de faucharde', 'Faucharde'),
    'Mat_PlumePillard': ('Plume pillarde', 'PiafPillard'),
}


def lire(p):
    return json.loads(lib.export_data_table_to_json_string(unreal.load_asset(p)))


def ecrire(p, rows):
    ok = lib.fill_data_table_from_json_string(unreal.load_asset(p), json.dumps(rows))
    assert ok, p
    eal.save_asset(p, only_if_is_dirty=False)


items = lire(ITEMS)
modele = [r for r in items if r['Name'] == 'Mat_CrocLoup'][0]
autres = [r for r in items if r['Name'] not in MATERIAUX]
for ident, (nom, mob) in MATERIAUX.items():
    r = dict(modele, Name=ident, DisplayName=nom)
    if 'Description' in r:
        r['Description'] = 'Mat\u00e9riau de forge.'
    autres.append(r)
ecrire(ITEMS, autres)

drops = [r for r in lire(DROPS) if r['ItemID'] not in MATERIAUX]
for ident, (nom, mob) in MATERIAUX.items():
    drops.append({'Name': '%s_Mat' % mob, 'ItemID': ident, 'QtyMin': 1, 'QtyMax': 1, 'EnemyID': mob, 'Chance': 0.2})
ecrire(DROPS, drops)

forge = lire(FORGE)
base = {r['Name']: r for r in forge}
forge = [r for r in forge if not r['Name'].endswith('_3')]
for r in forge:
    r['RequiredBossID'] = 'Boss_Jewel' if r['Name'] == '2HSword_01_2' else 'Boss_Gardien'
for arme in ('Sword_01', 'Axe_01'):
    forge.append(dict(base[arme + '_2'], Name=arme + '_3', RequiredBossID='Boss_Artificier', EssenceCost=800,
                      MaterialIDs=list(MATERIAUX), MaterialQty=2,     # volcan et desert (Nico 26/12)
                      DamageMult=1.2))     # pas encore de modele de niveau 3 : garde le visuel du niveau 2
ecrire(FORGE, forge)

apres = {r['Name']: r for r in lire(ITEMS)}
RESULT = {
    'objets': len(apres),
    'champs_modele_conserves': {k: apres['Mat_CrocLoup'][k] == modele[k] for k in modele},
    'nouveau': apres['Mat_BraiseVive'],
    'recettes': [[r['Name'], r['RequiredBossID'], r['EssenceCost'], r['MaterialQty']] for r in lire(FORGE)],
}

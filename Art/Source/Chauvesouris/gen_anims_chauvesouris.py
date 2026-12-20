# Genere anims_chauvesouris.json (Chauvesouris v2, 20/12/2026) -- voir Docs/Architecture/Bestiaire_Fiches_Anim.md.
# Vol : l'altitude est tenue en jeu par BP_FlyingComponent -> HOVER = 0. Ailes en V vers le haut au repos (maillage TRELLIS) :
#   aile.ecart + = bat vers le bas / ecarte (stroke descendant), - = releve / replie vers le haut. membrane.ecart : meme sens, suit en retard (ressort).
# tete.pli + = nez vers le bas ; machoire.ouverture + = ouvre ; pattes.pli + = pieds vers l'arriere ; queue : pli + = bout vers le haut.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

def battement(n, amp, base, tours=1, retard=0.9, **extra):
    """Battement : l'aile (2 segments) descend/monte en sinus, la membrane suit avec retard de phase. Boucle parfaite."""
    return fusion(sinus("aile.ecart", n, amp, tours, phase=0.0, base=base, pas_par_tour=8),
                  sinus("membrane.ecart", n, amp * 0.8, tours, phase=-retard, base=base * 0.6, pas_par_tour=8))

clips = []
clips.append(clip("A_Chauvesouris_Idle", 60, fusion(
    battement(60, 30, 16, tours=2),
    sinus("haut", 60, 0.02, 2, phase=1.9),   # monte au battement descendant
    sinus("tangage", 60, 3, 1), sinus("roulis", 60, 3, 1, phase=1.0),
    sinus("tete.lacet", 60, 8, 1), onde(["queue1", "queue2"], "lacet", 60, 8, 1, 0.8, 1.5),
    [pose(0, **{"machoire.ouverture": 0}), pose(20, **{"machoire.ouverture": 5}), pose(60, **{"machoire.ouverture": 0})]), boucle=True))
clips.append(clip("A_Chauvesouris_Fly", 24, fusion(
    battement(24, 42, 22, tours=1, retard=1.0),
    sinus("haut", 24, 0.045, 1, phase=1.9), sinus("tangage", 24, 4, 1, base=8, phase=-0.5),
    sinus("pattes.pli", 24, 6, 1, base=14, phase=-1.0), onde(["queue1", "queue2"], "pli", 24, 8, 1, 0.9, 1.5, base=-6),
    [pose(0, **{"tete.pli": 6}), pose(24, **{"tete.pli": 6})]), boucle=True))
# --- Piquet : se cabre, ailes hautes, plonge ailes repliees, morsure a l'impact (f32), remonte en arc
clips.append(clip("A_Chauvesouris_Attack_Dive", 66, fusion(
    [pose(0, haut=0, avant=0, tangage=0, roulis=0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(12, haut=0.16, avant=-0.2, tangage=-26, interp="sortie", **{"tete.pli": -14, "machoire.ouverture": 30}),      # se cabre, gueule ouverte
     pose(16, haut=0.17, avant=-0.22, tangage=-28),                                                                      # tenue
     pose(32, haut=-0.2, avant=0.95, tangage=62, roulis=6, interp="entree", **{"tete.pli": 14, "machoire.ouverture": 0}),  # plongeon
     pose(36, haut=-0.2, avant=1.0, tangage=50, **{"machoire.ouverture": 22}),                                           # claque
     pose(48, haut=0.08, avant=0.9, tangage=-14, roulis=0, interp="sortie", **{"tete.pli": 0, "machoire.ouverture": 0}),  # remonte
     pose(66, haut=0, avant=0, tangage=0, roulis=0)],
    [pose(0, **{"aile.ecart": 16, "membrane.ecart": 10}), pose(12, interp="sortie", **{"aile.ecart": -24, "membrane.ecart": -10}), pose(16, **{"aile.ecart": -26}),
     pose(24, interp="entree", **{"aile.ecart": -30, "membrane.ecart": -26}), pose(36, **{"aile.ecart": -30, "membrane.ecart": -22}),
     pose(42, **{"aile.ecart": 50, "membrane.ecart": 30}), pose(50, **{"aile.ecart": -20, "membrane.ecart": -8}), pose(58, **{"aile.ecart": 44, "membrane.ecart": 26}), pose(66, **{"aile.ecart": 16, "membrane.ecart": 10})],
    [pose(0, **{"pattes.pli": 0}), pose(12, **{"pattes.pli": 12}), pose(32, **{"pattes.pli": -26}), pose(66, **{"pattes.pli": 0})]),
    evenements={"piquet_debut": 18, "morsure_impact": 33}))
# --- Cri : recule, ailes grandes ouvertes, gueule ouverte, onde (f20), vibre
clips.append(clip("A_Chauvesouris_Attack_Screech", 60, fusion(
    [pose(0, avant=0, haut=0, tangage=0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(10, avant=-0.06, haut=-0.03, tangage=4, interp="sortie", **{"tete.pli": 8}),                                # prend son souffle
     pose(18, avant=-0.2, haut=0.06, tangage=-18, interp="sortie", **{"tete.pli": -20, "machoire.ouverture": 44}),
     pose(44, avant=-0.2, haut=0.06, tangage=-18, **{"tete.pli": -20, "machoire.ouverture": 40}),
     pose(60, avant=0, haut=0, tangage=0, **{"tete.pli": 0, "machoire.ouverture": 0})],
    [pose(f, haut=0.06 + (0.012 if (f // 2) % 2 else -0.012)) for f in range(20, 43, 2)],                            # vibration
    [pose(0, **{"aile.ecart": 16, "membrane.ecart": 10}), pose(10, interp="sortie", **{"aile.ecart": -8, "membrane.ecart": -6}), pose(18, interp="sortie", **{"aile.ecart": 70, "membrane.ecart": 40}),
     pose(44, **{"aile.ecart": 72, "membrane.ecart": 42}), pose(60, **{"aile.ecart": 16, "membrane.ecart": 10})],
    sinus("tete.lacet", 60, 0, 1)),
    evenements={"cri_onde": 20}))
clips.append(clip("A_Chauvesouris_Hit", 24, fusion(
    [pose(0, avant=0, haut=0, tangage=0, roulis=0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(3, avant=-0.24, haut=0.05, tangage=-22, roulis=14, interp="sortie", **{"tete.pli": -16, "machoire.ouverture": 20}),
     pose(9, avant=-0.2, haut=-0.03, tangage=-10, roulis=-8),
     pose(15, avant=-0.1, haut=0.02, tangage=-2, roulis=3, **{"machoire.ouverture": 0}),
     pose(24, avant=0, haut=0, tangage=0, roulis=0, **{"tete.pli": 0})],
    [pose(0, **{"aile.ecart": 16}), pose(3, interp="sortie", **{"aile.ecart": -30}), pose(8, **{"aile.ecart": 50}), pose(13, **{"aile.ecart": -10}), pose(18, **{"aile.ecart": 30}), pose(24, **{"aile.ecart": 16})],
    [pose(0, **{"pattes.pli": 0}), pose(3, **{"pattes.pli": 24}), pose(24, **{"pattes.pli": 0})])))
# --- Mort : bat une derniere fois, replie les ailes, chute en vrille, choc, rebond, une aile qui tressaille
clips.append(clip("A_Chauvesouris_Death", 84, fusion(
    [pose(0, haut=0, avant=0, tangage=0, roulis=0, lacet=0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(5, haut=0.08, avant=-0.16, tangage=-20, roulis=10, interp="sortie", **{"tete.pli": -20, "machoire.ouverture": 28}),     # touchee
     pose(14, haut=0.02, avant=-0.2, tangage=-6, roulis=30, lacet=60, **{"machoire.ouverture": 10}),                              # cesse de battre
     pose(34, haut=-0.3, avant=-0.34, tangage=28, roulis=140, lacet=330, interp="entree", **{"tete.pli": 14}),                      # chute en vrille
     pose(42, haut=-0.38, avant=-0.36, tangage=34, roulis=170, lacet=380, interp="entree"),                                       # choc
     pose(48, haut=-0.3, roulis=190, lacet=390, interp="sortie"),                                                                  # rebond
     pose(55, haut=-0.38, roulis=176, lacet=395, interp="entree"),
     pose(84, haut=-0.38, avant=-0.36, tangage=34, roulis=176, lacet=395, **{"tete.pli": 18, "machoire.ouverture": 0})],
    [pose(0, **{"aile.ecart": 16, "membrane.ecart": 10}), pose(5, **{"aile.ecart": -30}), pose(10, **{"aile.ecart": 40}), pose(14, **{"aile.ecart": -28, "membrane.ecart": -16}),   # dernier battement puis ailes repliees
     pose(34, **{"aile.ecart": -34, "membrane.ecart": -20}), pose(44, **{"aile.ecart": 30, "membrane.ecart": 40}), pose(62, **{"aile.ecart": 34, "membrane.ecart": 44}),
     pose(66, **{"aile.ecart_l": 34}), pose(70, **{"aile.ecart_l": 52}), pose(74, **{"aile.ecart_l": 34}), pose(84, **{"aile.ecart": 34, "aile.ecart_l": 34})],                # tressaillement
    [pose(0, **{"pattes.pli": 0}), pose(14, **{"pattes.pli": 20}), pose(84, **{"pattes.pli": 10})]),
    sol=False, air=True, evenements={"chute_debut": 14, "impact_sol": 42}))

spec = {"_doc": "Clips de la chauve-souris (Chauvesouris v2, fiches Docs/Architecture/Bestiaire_Fiches_Anim.md) pour anim_build.py ; genere par gen_anims_chauvesouris.py. 30 i/s, sur place, altitude tenue en jeu (BP_FlyingComponent). Death : l'acteur doit tomber en jeu (gravite) ; le clip porte la vrille et le choc.",
        "_fichier": "anims_chauvesouris.json", "armature": "Armature_Chauvesouris", "mesh": "SK_Chauvesouris", "fps": 30, "sol": True,
        "corps": "body", "masse": "torso",
        "chaines": {
            "aile": {"os_l": ["wing1_l", "wing2_l"], "os_r": ["wing1_r", "wing2_r"], "repartition": [0.6, 0.7], "suivi": {"raideur": 90, "amorti": 5, "gain": 40, "gain_haut": 1.0}},
            "membrane": {"os_l": ["mem_l"], "os_r": ["mem_r"], "repartition": [1.0], "suivi": {"raideur": 80, "amorti": 4, "gain": 90, "gain_haut": 1.0}},
            "oreilles": {"os_l": ["ear_l"], "os_r": ["ear_r"], "repartition": [1.0], "suivi": {"raideur": 180, "amorti": 8, "gain": 90, "gain_haut": 1.0}},
            "pattes": {"os_l": ["leg_l"], "os_r": ["leg_r"], "repartition": [1.0], "suivi": {"raideur": 110, "amorti": 6, "gain": 80, "gain_haut": 1.0}}},
        "simples": {"tete": "head", "machoire": "jaw", "queue1": "tail1", "queue2": "tail2"},
        "suivis_simples": {"queue1": {"raideur": 150, "amorti": 7, "gain": 70}, "queue2": {"raideur": 100, "amorti": 5, "gain": 110}},
        "qa": {"mouvement_min_pct": 2.0},
        "clips": clips}
ecrire(spec, __file__)

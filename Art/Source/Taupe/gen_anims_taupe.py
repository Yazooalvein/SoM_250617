# Genere anims_taupe.json (Taupe v2, 20/12/2026) -- voir Docs/Architecture/Bestiaire_Fiches_Anim.md.
# Taupe regarde -Y, debout sur 2 pieds. bras (2 segments) : pli + = main vers l'arriere, - = vers l'avant ; pieds : pli + = vers l'arriere.
# tete.pli + = nez vers le bas ; machoire.ouverture + = ouvre ; crete (2 segments) pli + = vers l'avant.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

C = ["crete1", "crete2"]
def crete(f, pli, lac=0.0): return {"f": f, "crete1.pli": round(pli * 0.6, 2), "crete2.pli": round(pli, 2), "crete1.lacet": round(lac * 0.6, 2), "crete2.lacet": round(lac, 2)}

clips = []
clips.append(clip("A_Taupe_Idle", 96, fusion(
    [pose(0, ecrasement=1.0, **{"tete.pli": -4, "tete.lacet": 0, "machoire.ouverture": 0, "bras.pli": 4}),
     pose(20, ecrasement=1.02, **{"tete.pli": 10, "tete.lacet": 6, "machoire.ouverture": 5}),      # renifle vers le bas
     pose(34, ecrasement=1.0, **{"tete.pli": -8, "tete.lacet": -8, "machoire.ouverture": 0}),     # releve la tete
     pose(50, ecrasement=1.025, **{"tete.pli": -6, "tete.lacet": -8, "bras.pli": -4}),
     pose(74, ecrasement=1.0, **{"tete.pli": 4, "tete.lacet": 4, "bras.pli": 5}),
     pose(96, ecrasement=1.0, **{"tete.pli": -4, "tete.lacet": 0, "bras.pli": 4})],
    onde(C, "lacet", 96, 7, tours=3, retard=0.7, gain=1.3), sinus("bras.ecart", 96, 3, 1)), boucle=True))
clips.append(clip("A_Taupe_Walk", 36, fusion(
    sinus("pieds.pli_l", 36, 24, 1), sinus("pieds.pli_r", 36, -24, 1),
    sinus("bras.pli_l", 36, -20, 1), sinus("bras.pli_r", 36, 20, 1),                 # bras opposes aux pieds
    sinus("roulis", 36, 4, 1), sinus("cote", 36, 0.025, 1, phase=0.0),               # dandinement
    [pose(round(i * 36 / 4), haut=round(0.02 * (i % 2), 3)) for i in range(5)],
    sinus("tete.pli", 36, 3, 2), onde(C, "lacet", 36, 6, 1, 0.8, 1.3)), boucle=True))
clips.append(clip("A_Taupe_Run", 22, fusion(
    sinus("pieds.pli_l", 22, 38, 1), sinus("pieds.pli_r", 22, -38, 1),
    sinus("bras.pli_l", 22, 42, 1, base=25), sinus("bras.pli_r", 22, -42, 1, base=25),     # bras rejetes en arriere
    sinus("roulis", 22, 3, 1), [pose(round(i * 22 / 4), haut=round(0.05 * (i % 2), 3), tangage=14) for i in range(5)],
    sinus("tete.pli", 22, 3, 2, base=-8), [crete(0, -18), crete(22, -18)]), boucle=True))
clips.append(clip("A_Taupe_Attack_Claw", 52, fusion(
    [pose(0, avant=0, tangage=0, lacet=0, ecrasement=1.0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(12, avant=-0.1, tangage=-6, lacet=-18, ecrasement=1.03, interp="sortie", **{"tete.pli": -10, "machoire.ouverture": 20}),   # recul d'epaule
     pose(16, avant=-0.11, lacet=-20),                                                                                                  # tenue
     pose(21, avant=0.3, tangage=14, lacet=24, ecrasement=0.96, interp="entree", **{"tete.pli": 12, "machoire.ouverture": 4}),         # 1er coup
     pose(30, avant=0.18, tangage=4, lacet=14),
     pose(36, avant=0.34, tangage=12, lacet=-22, interp="entree", **{"tete.pli": 8}),                                                   # coup de retour
     pose(52, avant=0, tangage=0, lacet=0, ecrasement=1.0, **{"tete.pli": 0, "machoire.ouverture": 0})],
    [pose(0, **{"bras.pli_l": 0, "bras.pli_r": 0, "bras.ecart": 0}),
     pose(12, interp="sortie", **{"bras.pli_l": 60, "bras.pli_r": 20, "bras.ecart": -8}),
     pose(21, interp="entree", **{"bras.pli_l": -62, "bras.pli_r": 10, "bras.ecart": 12}),
     pose(30, **{"bras.pli_l": -20, "bras.pli_r": 50, "bras.ecart": 0}),
     pose(36, interp="entree", **{"bras.pli_l": 6, "bras.pli_r": -62, "bras.ecart": 12}),
     pose(52, **{"bras.pli_l": 0, "bras.pli_r": 0, "bras.ecart": 0})],
    [crete(0, 0), crete(12, 20), crete(21, -22), crete(52, 0)]),
    evenements={"griffe_impact": [21, 36]}))
clips.append(clip("A_Taupe_Attack_Dig", 84, fusion(
    [pose(0, tangage=0, avant=0, ecrasement=1.0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(12, tangage=34, avant=0.08, haut=-0.04, ecrasement=0.94, interp="sortie", **{"tete.pli": 16, "machoire.ouverture": 8}),
     pose(66, tangage=34, avant=0.08, haut=-0.04, ecrasement=0.94, **{"tete.pli": 16}),
     pose(84, tangage=0, avant=0, haut=0, ecrasement=1.0, **{"tete.pli": 0, "machoire.ouverture": 0})],
    [pose(0, **{"bras.pli": 0, "bras.ecart": 0}), pose(10, **{"bras.pli": -45, "bras.ecart": 6}),
     pose(18, interp="entree", **{"bras.pli": 70}), pose(24, interp="sortie", **{"bras.pli": -50}),       # coup de pelle 1
     pose(32, interp="entree", **{"bras.pli": 72}), pose(38, interp="sortie", **{"bras.pli": -50}),       # 2
     pose(46, interp="entree", **{"bras.pli": 74}), pose(52, interp="sortie", **{"bras.pli": -50}),       # 3
     pose(60, interp="entree", **{"bras.pli": 76}), pose(84, **{"bras.pli": 0, "bras.ecart": 0})],
    [crete(0, 0), crete(12, 30), crete(18, -18), crete(32, -18), crete(46, -18), crete(84, 0)]),
    evenements={"terre_projetee": [18, 32, 46, 60]}))
clips.append(clip("A_Taupe_Roll", 72, fusion(
    [pose(0, tangage=0, avant=0, haut=0, ecrasement=1.0, **{"tete.pli": 0}),
     pose(12, tangage=24, avant=-0.05, haut=-0.05, ecrasement=0.82, interp="sortie", **{"tete.pli": 44}),      # se met en boule
     pose(16, tangage=26, interp="lin"),
     pose(52, tangage=386, avant=1.4, haut=0.0, ecrasement=0.82, interp="lin"),                                # roule en avant (un tour complet)
     pose(64, tangage=360, avant=1.45, ecrasement=1.0, interp="sortie", **{"tete.pli": 0}),
     pose(72, tangage=360, avant=1.45)],
    [pose(0, **{"bras.pli": 0, "pieds.pli": 0}), pose(12, interp="sortie", **{"bras.pli": -48, "pieds.pli": -28}), pose(52, **{"bras.pli": -48, "pieds.pli": -28}),
     pose(72, **{"bras.pli": 0, "pieds.pli": 0})],
    [crete(0, 0), crete(12, 30), crete(52, 30), crete(72, 0)]),
    evenements={"roulade_debut": 16, "roulade_fin": 52}))
clips.append(clip("A_Taupe_Hit", 22, fusion(
    [pose(0, avant=0, tangage=0, roulis=0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(3, avant=-0.14, haut=0.03, tangage=-10, roulis=8, interp="sortie", **{"tete.pli": -16, "machoire.ouverture": 16}),
     pose(10, avant=-0.08, tangage=-4, roulis=2, **{"machoire.ouverture": 4}),
     pose(22, avant=0, haut=0, tangage=0, roulis=0, **{"tete.pli": 0, "machoire.ouverture": 0})],
    [pose(0, **{"bras.pli": 0}), pose(3, interp="sortie", **{"bras.pli": -50}), pose(22, **{"bras.pli": 0})],      # bras ramenes devant la tete
    [crete(0, 0), crete(3, -26), crete(14, 6), crete(22, 0)])))
clips.append(clip("A_Taupe_Death", 104, fusion(
    [pose(0, haut=0, avant=0, tangage=0, roulis=0, ecrasement=1.0, **{"tete.pli": 0, "machoire.ouverture": 0}),
     pose(5, haut=0.03, avant=-0.12, tangage=-12, roulis=6, interp="sortie", **{"tete.pli": -18, "machoire.ouverture": 22}),       # coup recu
     pose(16, haut=-0.1, avant=0.02, tangage=6, ecrasement=0.9, **{"tete.pli": 12, "machoire.ouverture": 8}),                         # genoux qui cedent
     pose(32, haut=-0.12, avant=0.16, tangage=52, ecrasement=0.92, interp="entree", **{"tete.pli": 26, "machoire.ouverture": 0}),     # s'ecroule vers l'avant
     pose(40, haut=-0.1, avant=0.2, tangage=70, ecrasement=0.95),
     pose(56, haut=-0.12, avant=0.2, tangage=72),
     pose(96, haut=-0.9, avant=0.2, tangage=72, interp="doux"),                                                                          # s'enfonce dans le sol
     pose(104, haut=-0.95, avant=0.2, tangage=72)],
    [pose(0, **{"bras.pli": 0, "bras.ecart": 0, "pieds.pli": 0}), pose(5, interp="sortie", **{"bras.pli": -46}), pose(16, **{"bras.pli": 10, "bras.ecart": -10, "pieds.pli": -14}),
     pose(32, **{"bras.pli": -30, "bras.ecart": 12, "pieds.pli": 10}), pose(56, **{"bras.pli": -20, "bras.ecart": 18, "pieds.pli": 16}), pose(104, **{"bras.pli": -20, "bras.ecart": 18})],
    [crete(0, 0), crete(5, -26), crete(30, 10), crete(60, 4), crete(78, 46), crete(104, 50)]),
    sol=False, air=True, evenements={"impact_sol": 36, "debut_enfoncement": 56}))

spec = {"_doc": "Clips de la taupe (Taupe v2, fiches Docs/Architecture/Bestiaire_Fiches_Anim.md) pour anim_build.py ; genere par gen_anims_taupe.py. 30 i/s, sur place.",
        "_fichier": "anims_taupe.json", "armature": "Armature_Taupe", "mesh": "SK_Taupe", "fps": 30, "sol": True,
        "corps": "body", "masse": "body_squash",
        "chaines": {
            "bras": {"os_l": ["arm_up_l", "arm_lo_l"], "os_r": ["arm_up_r", "arm_lo_r"], "repartition": [0.6, 0.6], "suivi": {"raideur": 150, "amorti": 7, "gain": 50, "gain_haut": 1.0}},
            "pieds": {"os_l": ["foot_l"], "os_r": ["foot_r"], "repartition": [1.0]}},
        "simples": {"tete": "head", "machoire": "jaw", "crete1": "crest1", "crete2": "crest2"},
        "suivis_simples": {"crete1": {"raideur": 140, "amorti": 7, "gain": 70}, "crete2": {"raideur": 100, "amorti": 5, "gain": 110}, "tete": {"raideur": 200, "amorti": 9, "gain": 30}},
        "qa": {"etirement_p999_max": 2.4},
        "clips": clips}
ecrire(spec, __file__)

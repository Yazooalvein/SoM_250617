# Genere anims_lullabud.json (Lullabud v1, 21/12/2026). Plante enracinee, regarde -Y : pas de marche.
# Os verticaux : pli + = vers l'AVANT (-Y, la tige/tete se penche vers le joueur), pli - = vers l'arriere. tete.gonfle = echelle uniforme de la fleur-tete.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

clips = []
# ---------------------------------------------------------------- Idle : balancement doux, respiration, la tete se tourne, feuilles qui bougent
clips.append(clip("A_Lullabud_Idle", 90, fusion(
    sinus("tige.pli", 90, 4, 1), sinus("tete.pli", 90, 3, 1, phase=0.8), sinus("tete.lacet", 90, 7, 1, phase=1.6),
    sinus("roulis", 90, 1.5, 1), sinus("ecrasement", 90, 0.015, 2, base=1.0), sinus("feuilles.ecart", 90, 7, 2), sinus("tete.gonfle", 90, 0.03, 2, base=1.0)), boucle=True))
# ---------------------------------------------------------------- Attaque : se recule en gonflant la tete, puis la projette en avant et mord
clips.append(clip("A_Lullabud_Attack_Bite", 60, fusion(
    [pose(0, haut=0, avant=0, ecrasement=1.0, **{"tige.pli": 0, "tete.pli": 0, "tete.gonfle": 1.0, "feuilles.ecart": 0}),
     pose(14, haut=0, avant=0.03, ecrasement=0.92, interp="sortie", **{"tige.pli": -14, "tete.pli": -14, "tete.gonfle": 1.3, "feuilles.ecart": 16}),   # recule et gonfle
     pose(21, ecrasement=0.9, **{"tige.pli": -16, "tete.pli": -16, "tete.gonfle": 1.55, "feuilles.ecart": 20}),                                      # tenue (anticipation lisible)
     pose(25, haut=0.0, avant=0.16, ecrasement=1.06, interp="entree", **{"tige.pli": 24, "tete.pli": -8, "tete.gonfle": 1.75, "feuilles.ecart": -8}),  # morsure
     pose(32, avant=0.14, ecrasement=1.02, **{"tige.pli": 22, "tete.pli": -6, "tete.gonfle": 1.7}),
     pose(46, avant=0.05, **{"tige.pli": 6, "tete.pli": 0, "tete.gonfle": 1.25, "feuilles.ecart": 4}),
     pose(60, avant=0, ecrasement=1.0, **{"tige.pli": 0, "tete.pli": 0, "tete.gonfle": 1.0, "feuilles.ecart": 0})]),
    evenements={"morsure_impact": [25]}))
# ---------------------------------------------------------------- Hit : recule, tete qui se tasse
clips.append(clip("A_Lullabud_Hit", 22, fusion(
    [pose(0, ecrasement=1.0, avant=0, **{"tige.pli": 0, "tete.pli": 0, "tete.gonfle": 1.0, "feuilles.ecart": 0}),
     pose(3, ecrasement=0.9, avant=-0.05, interp="sortie", **{"tige.pli": -20, "tete.pli": -16, "tete.gonfle": 0.88, "feuilles.ecart": 18}),
     pose(10, ecrasement=0.97, avant=-0.02, **{"tige.pli": -8, "tete.pli": -6, "tete.gonfle": 0.96, "feuilles.ecart": 6}),
     pose(22, ecrasement=1.0, avant=0, **{"tige.pli": 0, "tete.pli": 0, "tete.gonfle": 1.0, "feuilles.ecart": 0})])))
# ---------------------------------------------------------------- Mort : choc, puis la plante se fane : tige qui s'affaisse, tete qui retombe et se ratatine
clips.append(clip("A_Lullabud_Death", 84, fusion(
    [pose(0, ecrasement=1.0, avant=0, **{"tige.pli": 0, "tete.pli": 0, "tete.gonfle": 1.0, "feuilles.ecart": 0}),
     pose(5, ecrasement=0.9, avant=-0.05, interp="sortie", **{"tige.pli": -22, "tete.pli": -18, "tete.gonfle": 0.9, "feuilles.ecart": 20}),
     pose(30, ecrasement=0.8, avant=0.04, interp="entree", **{"tige.pli": 62, "tete.pli": 50, "tete.gonfle": 0.85, "feuilles.ecart": -22}),
     pose(44, ecrasement=0.7, avant=0.05, **{"tige.pli": 72, "tete.pli": 60, "tete.gonfle": 0.8, "feuilles.ecart": -34}),
     pose(60, ecrasement=0.55, **{"tige.pli": 76, "tete.pli": 64, "tete.gonfle": 0.7, "feuilles.ecart": -40}),
     pose(84, ecrasement=0.5, **{"tige.pli": 76, "tete.pli": 64, "tete.gonfle": 0.66, "feuilles.ecart": -42})]),
    evenements={"impact_sol": [34]}))

spec = {"_doc": "Clips de la Lullabud v1 (plante enracinee) pour anim_build.py ; genere par gen_anims_lullabud.py. 30 i/s, sur place.",
        "_fichier": "anims_lullabud.json", "armature": "Armature_Lullabud", "mesh": "SK_Lullabud", "fps": 30, "sol": True,
        "corps": "body", "masse": "body_squash",
        "chaines": {"feuilles": {"os_l": ["leaf_l"], "os_r": ["leaf_r"], "repartition": [1.0]}},
        "simples": {"tige": "stem2", "tete": "head"},
        "suivis_simples": {"tete": {"raideur": 160, "amorti": 8, "gain": 20}},
        "qa": {"etirement_p999_max": 3.0},
        "clips": clips}
ecrire(spec, __file__)

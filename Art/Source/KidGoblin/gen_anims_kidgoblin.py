# Genere anims_kidgoblin.json (Kid Goblin v1, 20/12/2026) -- voir Docs/Architecture/Bestiaire_Fiches_Anim.md (section Kid Goblin).
# Regarde -Y, +X = sa gauche, 2 pieds. Lance dans la MAIN DROITE (os *_r).
# Os qui POINTENT VERS LE BAS (bras, cuisses, tibias, pieds) : pli + = vers l'ARRIERE, pli - = vers l'AVANT ; ecart + = vers l'exterieur.
# Genou : tibias.pli + = flechi (mollet vers l'arriere) ; coude : avantbras.pli - = flechi (avant-bras vers l'avant).
# Oreilles (pointent vers le haut) : pli + = vers l'avant, - = couchees vers l'arriere. tete.pli + = nez vers le bas.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

def marche(n, cuisse, genou, bras, coude, bob, lacet, roulis, tangage=0.0, pas=12, avant_pied=0.5):
    """Cycle de marche / course en n frames : `pas` cles par cycle, jambe gauche d'abord."""
    out = []
    for i in range(pas + 1):
        th = 2 * math.pi * i / pas
        d = {"f": round(i * n / pas)}
        for sfx, ph in (("l", 0.0), ("r", math.pi)):
            t = th + ph
            cu = cuisse * math.sin(t)                              # + = jambe vers l'arriere
            ge = genou * (1 + math.sin(t - math.pi / 2)) / 2 * 1.0 + 4  # flechi surtout quand la jambe passe vers l'avant
            d[f"cuisses.pli_{sfx}"] = round(cu, 2)
            d[f"tibias.pli_{sfx}"] = round(ge, 2)
            d[f"pieds.pli_{sfx}"] = round(-avant_pied * (cu + ge), 2)
            d[f"bras.pli_{sfx}"] = round(-bras * math.sin(t), 2)       # bras oppose a la jambe du meme cote
            d[f"avantbras.pli_{sfx}"] = round(-coude, 2)
        d["haut"] = round(bob * (1 + math.cos(2 * th)) / 2, 4)
        d["lacet"] = round(lacet * math.sin(th), 2)
        d["roulis"] = round(roulis * math.sin(th + math.pi / 2), 2)
        d["tangage"] = tangage
        out.append(d)
    return out

clips = []
# ---------------------------------------------------------------- Idle : respiration, balancement, oreilles qui frétillent, lance qui oscille
clips.append(clip("A_KidGoblin_Idle", 96, fusion(
    [pose(0, ecrasement=1.0, cote=0.0, **{"tete.pli": -2, "tete.lacet": 0, "bras.pli_r": 6, "avantbras.pli_r": -26, "avantbras.pli_l": -12, "bras.ecart": 4, "oreilles.pli": 0}),
     pose(24, ecrasement=1.012, cote=0.012, **{"tete.pli": 3, "tete.lacet": 8, "bras.pli_r": 2, "avantbras.pli_r": -32, "oreilles.pli": 6}),
     pose(48, ecrasement=1.0, cote=0.0, **{"tete.pli": -2, "tete.lacet": 0, "oreilles.pli": 0}),
     pose(60, **{"oreilles.pli": -14}), pose(66, **{"oreilles.pli": 6}),                              # frétillement d'oreilles
     pose(72, ecrasement=1.012, cote=-0.012, **{"tete.pli": 4, "tete.lacet": -9, "bras.pli_r": 8, "avantbras.pli_r": -22, "oreilles.pli": 0}),
     pose(96, ecrasement=1.0, cote=0.0, **{"tete.pli": -2, "tete.lacet": 0, "bras.pli_r": 6, "avantbras.pli_r": -26, "avantbras.pli_l": -12, "oreilles.pli": 0})],
    sinus("cuisses.pli_l", 96, 2, 1), sinus("cuisses.pli_r", 96, -2, 1)), boucle=True))
# ---------------------------------------------------------------- Walk / Run
clips.append(clip("A_KidGoblin_Walk", 36, fusion(
    marche(36, cuisse=26, genou=28, bras=20, coude=18, bob=0.022, lacet=5, roulis=2.5),
    [pose(0, **{"tete.pli": 0})] + sinus("tete.pli", 36, 2, 2)), boucle=True))
clips.append(clip("A_KidGoblin_Run", 22, fusion(
    marche(22, cuisse=42, genou=62, bras=44, coude=70, bob=0.05, lacet=8, roulis=3, tangage=12, avant_pied=0.4),
    [pose(0, **{"oreilles.pli": -22})] + sinus("tete.pli", 22, 2, 2, base=-8)), boucle=True))
# ---------------------------------------------------------------- Attaque 1 : coup de lance (fente)
clips.append(clip("A_KidGoblin_Attack_Stab", 52, fusion(
    [pose(0, haut=0, avant=0, tangage=0, lacet=0, **{"tete.pli": 0}),
     pose(14, haut=-0.07, avant=-0.08, tangage=-6, lacet=-22, interp="sortie", **{"tete.pli": -8}),        # s'accroupit, epaule droite en arriere
     pose(17, haut=-0.075, avant=-0.09, tangage=-6, lacet=-24),                                             # tenue (anticipation lisible)
     pose(21, haut=-0.02, avant=0.34, tangage=12, lacet=16, interp="entree", **{"tete.pli": 10}),           # fente
     pose(30, haut=-0.03, avant=0.30, tangage=10, lacet=12),
     pose(52, haut=0, avant=0, tangage=0, lacet=0, **{"tete.pli": 0})],
    [pose(0, **{"bras.pli_r": 6, "avantbras.pli_r": -26, "bras.pli_l": 0, "avantbras.pli_l": -12, "bras.ecart": 4}),
     pose(14, interp="sortie", **{"bras.pli_r": 62, "avantbras.pli_r": -70, "bras.pli_l": -35, "avantbras.pli_l": -50}),     # lance ramenee derriere l'epaule, main gauche guide
     pose(17, **{"bras.pli_r": 64}),
     pose(21, interp="entree", **{"bras.pli_r": -78, "avantbras.pli_r": -4, "bras.pli_l": -60, "avantbras.pli_l": -20}),       # bras tendu vers l'avant
     pose(34, **{"bras.pli_r": -66, "avantbras.pli_r": -10}),
     pose(52, **{"bras.pli_r": 6, "avantbras.pli_r": -26, "bras.pli_l": 0, "avantbras.pli_l": -12})],
    [pose(0, **{"cuisses.pli_l": 0, "tibias.pli_l": 4, "pieds.pli_l": 0, "cuisses.pli_r": 0, "tibias.pli_r": 4, "pieds.pli_r": 0}),
     pose(14, interp="sortie", **{"cuisses.pli_l": -30, "tibias.pli_l": 52, "pieds.pli_l": -12, "cuisses.pli_r": 14, "tibias.pli_r": 40, "pieds.pli_r": -22}),
     pose(21, interp="entree", **{"cuisses.pli_l": -46, "tibias.pli_l": 30, "pieds.pli_l": 8, "cuisses.pli_r": 34, "tibias.pli_r": 14, "pieds.pli_r": -10}),     # jambe avant pliee, arriere tendue
     pose(34, **{"cuisses.pli_l": -40, "tibias.pli_l": 26, "cuisses.pli_r": 30, "tibias.pli_r": 12}),
     pose(52, **{"cuisses.pli_l": 0, "tibias.pli_l": 4, "pieds.pli_l": 0, "cuisses.pli_r": 0, "tibias.pli_r": 4, "pieds.pli_r": 0})],
    [pose(0, **{"oreilles.pli": 0}), pose(14, **{"oreilles.pli": 10}), pose(21, **{"oreilles.pli": -26}), pose(52, **{"oreilles.pli": 0})]),
    evenements={"lance_impact": [21]}))
# ---------------------------------------------------------------- Attaque 2 : balayage large
clips.append(clip("A_KidGoblin_Attack_Sweep", 64, fusion(
    [pose(0, haut=0, avant=0, tangage=0, lacet=0, roulis=0, **{"tete.lacet": 0}),
     pose(16, haut=-0.04, avant=-0.04, lacet=-52, roulis=4, interp="sortie", **{"tete.lacet": 25}),           # tourne tout le corps vers sa droite, lance en arriere
     pose(20, haut=-0.045, lacet=-56),
     pose(27, haut=-0.01, avant=0.1, lacet=48, roulis=-5, interp="entree", **{"tete.lacet": -20}),            # balayage de droite a gauche
     pose(36, haut=-0.02, avant=0.08, lacet=40),
     pose(64, haut=0, avant=0, lacet=0, roulis=0, **{"tete.lacet": 0})],
    [pose(0, **{"bras.pli_r": 6, "avantbras.pli_r": -26, "bras.ecart_r": 4, "bras.pli_l": 0, "avantbras.pli_l": -12}),
     pose(16, interp="sortie", **{"bras.pli_r": 20, "bras.ecart_r": 52, "avantbras.pli_r": -30, "bras.pli_l": -20, "avantbras.pli_l": -40}),
     pose(27, interp="entree", **{"bras.pli_r": -46, "bras.ecart_r": 8, "avantbras.pli_r": -6, "bras.pli_l": -30, "avantbras.pli_l": -24}),
     pose(38, **{"bras.pli_r": -34, "bras.ecart_r": -6}),
     pose(64, **{"bras.pli_r": 6, "avantbras.pli_r": -26, "bras.ecart_r": 4, "bras.pli_l": 0, "avantbras.pli_l": -12})],
    [pose(0, **{"cuisses.pli_l": 0, "tibias.pli_l": 4, "cuisses.pli_r": 0, "tibias.pli_r": 4}),
     pose(16, interp="sortie", **{"cuisses.pli_l": -18, "tibias.pli_l": 34, "cuisses.pli_r": 18, "tibias.pli_r": 34}),
     pose(27, interp="entree", **{"cuisses.pli_l": -26, "tibias.pli_l": 26, "cuisses.pli_r": 20, "tibias.pli_r": 14}),
     pose(64, **{"cuisses.pli_l": 0, "tibias.pli_l": 4, "cuisses.pli_r": 0, "tibias.pli_r": 4})],
    [pose(0, **{"oreilles.pli": 0}), pose(16, **{"oreilles.pli": 12}), pose(27, **{"oreilles.pli": -28}), pose(64, **{"oreilles.pli": 0})]),
    evenements={"lance_impact": [27]}))
# ---------------------------------------------------------------- Provocation : deux sauts bras leves
clips.append(clip("A_KidGoblin_Taunt", 72, fusion(
    [pose(0, haut=0, ecrasement=1.0, **{"tete.lacet": 0, "tete.pli": 0}),
     pose(6, haut=-0.05, ecrasement=0.94, interp="sortie"), pose(14, haut=0.14, ecrasement=1.04, interp="sortie"), pose(22, haut=0.0, ecrasement=0.95, interp="entree"),
     pose(28, haut=-0.05, ecrasement=0.94), pose(36, haut=0.16, ecrasement=1.04, interp="sortie"), pose(44, haut=0.0, ecrasement=0.95, interp="entree"),
     pose(50, haut=0, ecrasement=1.0), pose(72, haut=0, ecrasement=1.0, **{"tete.lacet": 0, "tete.pli": 0})] + [pose(i, **{"tete.lacet": (14 if (i // 8) % 2 else -14), "tete.pli": -6}) for i in (10, 18, 26, 34, 42, 50)],
    [pose(0, **{"bras.pli": 0, "bras.ecart": 4, "avantbras.pli": -12}),
     pose(6, **{"bras.pli": 10, "bras.ecart": 8}),
     pose(14, interp="sortie", **{"bras.pli": -150, "bras.ecart": 24, "avantbras.pli": -10}),
     pose(22, **{"bras.pli": -20, "bras.ecart": 10, "avantbras.pli": -30}),
     pose(36, interp="sortie", **{"bras.pli": -150, "bras.ecart": 24, "avantbras.pli": -10}),
     pose(50, **{"bras.pli": 0, "bras.ecart": 4, "avantbras.pli": -12}), pose(72, **{"bras.pli": 0, "bras.ecart": 4, "avantbras.pli": -12})],
    [pose(0, **{"cuisses.pli": 0, "tibias.pli": 4}), pose(6, **{"cuisses.pli": -26, "tibias.pli": 46}), pose(14, **{"cuisses.pli": 6, "tibias.pli": 6}),
     pose(22, **{"cuisses.pli": -22, "tibias.pli": 40}), pose(28, **{"cuisses.pli": -26, "tibias.pli": 46}), pose(36, **{"cuisses.pli": 6, "tibias.pli": 6}),
     pose(44, **{"cuisses.pli": -22, "tibias.pli": 40}), pose(56, **{"cuisses.pli": 0, "tibias.pli": 4}), pose(72, **{"cuisses.pli": 0, "tibias.pli": 4})],
    [pose(0, **{"oreilles.pli": 0}), pose(14, **{"oreilles.pli": 22}), pose(22, **{"oreilles.pli": -14}), pose(36, **{"oreilles.pli": 22}), pose(50, **{"oreilles.pli": 0}), pose(72, **{"oreilles.pli": 0})])))
# ---------------------------------------------------------------- Hit : recul, oreilles couchees
clips.append(clip("A_KidGoblin_Hit", 22, fusion(
    [pose(0, avant=0, haut=0, tangage=0, roulis=0, **{"tete.pli": 0}),
     pose(3, avant=-0.13, haut=0.02, tangage=-12, roulis=7, interp="sortie", **{"tete.pli": -16}),
     pose(10, avant=-0.07, tangage=-5, roulis=2),
     pose(22, avant=0, haut=0, tangage=0, roulis=0, **{"tete.pli": 0})],
    [pose(0, **{"bras.ecart": 4, "bras.pli_r": 6, "avantbras.pli_r": -26, "bras.pli_l": 0, "avantbras.pli_l": -12}),
     pose(3, interp="sortie", **{"bras.ecart": 30, "bras.pli_r": 24, "avantbras.pli_r": -14, "bras.pli_l": 14, "avantbras.pli_l": -8}),
     pose(22, **{"bras.ecart": 4, "bras.pli_r": 6, "avantbras.pli_r": -26, "bras.pli_l": 0, "avantbras.pli_l": -12})],
    [pose(0, **{"cuisses.pli": 0, "tibias.pli": 4}), pose(3, interp="sortie", **{"cuisses.pli": 10, "tibias.pli": 24}), pose(22, **{"cuisses.pli": 0, "tibias.pli": 4})],
    [pose(0, **{"oreilles.pli": 0}), pose(3, **{"oreilles.pli": -32}), pose(14, **{"oreilles.pli": 6}), pose(22, **{"oreilles.pli": 0})])))
# ---------------------------------------------------------------- Mort : coup, genoux qui cedent, chute sur le dos, bras ecartes, lance qui lache
clips.append(clip("A_KidGoblin_Death", 96, fusion(
    [pose(0, haut=0, avant=0, tangage=0, roulis=0, **{"tete.pli": 0}),
     pose(5, haut=0.02, avant=-0.12, tangage=-12, roulis=6, interp="sortie", **{"tete.pli": -18}),
     pose(18, haut=-0.1, avant=-0.1, tangage=-8, roulis=4, **{"tete.pli": 4}),                                # genoux qui cedent
     pose(40, haut=-0.2, avant=-0.34, tangage=-84, roulis=0, interp="entree", **{"tete.pli": -10}),          # bascule en arriere
     pose(48, haut=-0.19, avant=-0.37, tangage=-80, **{"tete.pli": 6}),                                       # rebond
     pose(58, haut=-0.2, avant=-0.37, tangage=-83, **{"tete.pli": -4}),
     pose(96, haut=-0.2, avant=-0.37, tangage=-83)],
    [pose(0, **{"bras.ecart": 4, "bras.pli_r": 6, "avantbras.pli_r": -26, "bras.pli_l": 0, "avantbras.pli_l": -12}),
     pose(5, interp="sortie", **{"bras.ecart": 34, "bras.pli_r": 24, "bras.pli_l": 18}),
     pose(18, **{"bras.ecart": 18, "bras.pli_r": 10, "bras.pli_l": 8}),
     pose(40, interp="entree", **{"bras.ecart": 62, "bras.pli_r": 40, "avantbras.pli_r": -8, "bras.pli_l": 30, "avantbras.pli_l": -6}),
     pose(58, **{"bras.ecart": 56, "bras.pli_r": 34, "avantbras.pli_r": -10, "bras.pli_l": 26}),
     pose(96, **{"bras.ecart": 56, "bras.pli_r": 34, "avantbras.pli_r": -10, "bras.pli_l": 26})],
    [pose(0, **{"cuisses.pli": 0, "tibias.pli": 4, "pieds.pli": 0}),
     pose(5, interp="sortie", **{"cuisses.pli": 10, "tibias.pli": 24}),
     pose(18, **{"cuisses.pli": -40, "tibias.pli": 78, "pieds.pli": -20}),
     pose(40, **{"cuisses.pli": -64, "tibias.pli": 70, "pieds.pli": 8}),
     pose(58, **{"cuisses.pli": -50, "tibias.pli": 58, "pieds.pli": 10}),
     pose(96, **{"cuisses.pli": -50, "tibias.pli": 58, "pieds.pli": 10})],
    [pose(0, **{"oreilles.pli": 0}), pose(5, **{"oreilles.pli": -32}), pose(40, **{"oreilles.pli": 10}), pose(60, **{"oreilles.pli": -24}), pose(96, **{"oreilles.pli": -24})]),
    evenements={"impact_sol": 38})) 

spec = {"_doc": "Clips du Kid Goblin v1 (fiches Docs/Architecture/Bestiaire_Fiches_Anim.md) pour anim_build.py ; genere par gen_anims_kidgoblin.py. 30 i/s, sur place.",
        "_fichier": "anims_kidgoblin.json", "armature": "Armature_KidGoblin", "mesh": "SK_KidGoblin", "fps": 30, "sol": True,
        "corps": "body", "masse": "body_squash",
        "chaines": {
            "cuisses": {"os_l": ["leg_up_l"], "os_r": ["leg_up_r"], "repartition": [1.0]},
            "tibias": {"os_l": ["leg_lo_l"], "os_r": ["leg_lo_r"], "repartition": [1.0]},
            "pieds": {"os_l": ["foot_l"], "os_r": ["foot_r"], "repartition": [1.0]},
            "bras": {"os_l": ["arm_up_l"], "os_r": ["arm_up_r"], "repartition": [1.0], "suivi": {"raideur": 150, "amorti": 7, "gain": 30, "gain_haut": 1.0}},
            "avantbras": {"os_l": ["arm_lo_l"], "os_r": ["arm_lo_r"], "repartition": [1.0]},
            "oreilles": {"os_l": ["ear_l"], "os_r": ["ear_r"], "repartition": [1.0], "suivi": {"raideur": 140, "amorti": 6, "gain": 90, "gain_haut": 1.0}}},
        "simples": {"tete": "head", "machoire": "jaw"},
        "suivis_simples": {"tete": {"raideur": 200, "amorti": 9, "gain": 25}},
        "qa": {"etirement_p999_max": 2.6},
        "clips": clips}
ecrire(spec, __file__)

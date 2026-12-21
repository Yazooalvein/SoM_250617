# Fabrique gen_anims_jeweleater.py a partir de celui du Loup (quadrupede) : Idle / Walk / Run / Hit / Death repris et mis a l'echelle du boss (x2,2 en metres, Walk ralenti),
# morsures / bond / hurlement remplaces par un coup de griffe ecrasant.
import os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
L = open(os.path.join(ROOT, "..", "Loup", "gen_anims_loup.py"), encoding="utf-8").read().split("\n")
K = 2.2
def lines(a, b): return "\n".join(L[a - 1:b])
head = lines(1, 22); idle_run = lines(23, 42); hit_death = lines(82, 107)
body = idle_run + "\n" + hit_death
body = body.replace("A_Loup_", "A_JewelEater_")
body = re.sub(r"\b(haut|avant|cote)=(-?\d+\.?\d*)", lambda m: f"{m.group(1)}={round(float(m.group(2)) * K, 3)}", body)
body = body.replace("trot(40, 24, 0.015, 1)", "trot(56, 20, 0.03, 1)").replace('clip("A_JewelEater_Walk", 40,', 'clip("A_JewelEater_Walk", 56,')
body = body.replace('onde(Q, "lacet", 40, 10, 1, 0.9, 1.4)', 'onde(Q, "lacet", 56, 8, 1, 0.9, 1.4)').replace('sinus("cou.pli", 40, 4, 2), sinus("tete.lacet", 40, 6, 1, 1.0)', 'sinus("cou.pli", 56, 3, 2), sinus("tete.lacet", 56, 5, 1, 1.0)')
body = body.replace('[pose(0, **{"queue1.pli": 6}), pose(40, **{"queue1.pli": 6})]', '[pose(0, **{"queue1.pli": 6}), pose(56, **{"queue1.pli": 6})]')
body = body.replace('sinus("haut", 24, 0.04, 1, base=0.05, phase=-1.0)', 'sinus("haut", 24, 0.09, 1, base=0.11, phase=-1.0)')
claw = '''
# --- Coup de griffe : se dresse, patte avant droite levee, ecrase le sol
clips.append(clip("A_JewelEater_Attack_Claw", 72, fusion(
    [pose(0, haut=0, avant=0, tangage=0, roulis=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "tete.lacet": 0}),
     pose(16, haut=0.26, avant=-0.22, tangage=-14, roulis=-4, ecrasement=1.0, interp="sortie", **{"cou.pli": -8, "tete.pli": -12, "tete.lacet": 8}),      # se dresse sur l'arriere
     pose(22, haut=0.28, avant=-0.24, tangage=-15, roulis=-4, **{"cou.pli": -9, "tete.pli": -14, "tete.lacet": 10}),                                      # tenue (anticipation lisible)
     pose(27, haut=-0.1, avant=0.7, tangage=10, roulis=3, ecrasement=0.96, interp="entree", **{"cou.pli": 8, "tete.pli": 12, "tete.lacet": -6}),         # ecrase
     pose(36, haut=-0.06, avant=0.6, tangage=8, roulis=2, ecrasement=0.97),
     pose(54, haut=0.0, avant=0.2, tangage=2, roulis=0, ecrasement=1.0),
     pose(72, haut=0, avant=0, tangage=0, roulis=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "tete.lacet": 0})],
    [pose(0, **{"pattes_av.pli": 0, "pattes_av.ecart": 0, "pattes_ar.pli": 0}),
     pose(16, interp="sortie", **{"pattes_av.pli_r": -72, "pattes_av.ecart_r": 22, "pattes_av.pli_l": 14, "pattes_ar.pli": 14}),
     pose(22, **{"pattes_av.pli_r": -78, "pattes_av.ecart_r": 26}),
     pose(27, interp="entree", **{"pattes_av.pli_r": 26, "pattes_av.ecart_r": -8, "pattes_av.pli_l": 6, "pattes_ar.pli": -8}),
     pose(36, **{"pattes_av.pli_r": 16, "pattes_av.ecart_r": -4}),
     pose(54, **{"pattes_av.pli_r": 4, "pattes_av.ecart_r": 0, "pattes_av.pli_l": 0, "pattes_ar.pli": 0}),
     pose(72, **{"pattes_av.pli": 0, "pattes_av.ecart": 0, "pattes_ar.pli": 0})],
    [queue_pose(0, 0), queue_pose(16, 18), queue_pose(27, -10), queue_pose(72, 0)]),
    evenements={"griffe_impact": [27]}))
'''
spec = '''
spec = {"_doc": "Clips du Jewel Eater v1 (boss taupe) pour anim_build.py ; genere par gen_anims_jeweleater.py. 30 i/s, sur place.",
        "_fichier": "anims_jeweleater.json", "armature": "Armature_JewelEater", "mesh": "SK_JewelEater", "fps": 30, "sol": True,
        "corps": "body", "masse": "body_squash",
        "chaines": {
            "pattes_av": {"os_l": ["leg_fl_up", "leg_fl_lo"], "os_r": ["leg_fr_up", "leg_fr_lo"], "repartition": [1.0, -0.5]},
            "pattes_ar": {"os_l": ["leg_bl_up", "leg_bl_lo"], "os_r": ["leg_br_up", "leg_br_lo"], "repartition": [1.0, -0.6]}},
        "simples": {"cou": "neck", "tete": "head", "queue1": "tail1"},
        "suivis_simples": {"queue1": {"raideur": 140, "amorti": 7, "gain": 60}, "cou": {"raideur": 220, "amorti": 10, "gain": 25}, "tete": {"raideur": 180, "amorti": 9, "gain": 35}},
        "qa": {"etirement_p999_max": 3.0},
        "clips": clips}
ecrire(spec, __file__)
'''
out = head.replace("Loup v2, 20/12/2026", "Jewel Eater v1, 21/12/2026").replace("anims_loup.json", "anims_jeweleater.json") + "\n" + body + "\n" + claw + spec
open(os.path.join(ROOT, "gen_anims_jeweleater.py"), "w", encoding="utf-8").write(out)
print("ok", len(out))

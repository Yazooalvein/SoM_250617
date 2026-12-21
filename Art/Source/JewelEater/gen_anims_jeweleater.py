# Genere anims_jeweleater.json (Jewel Eater v1, 21/12/2026) -- voir Docs/Architecture/Bestiaire_Fiches_Anim.md. Ne pas editer le JSON a la main.
# Convention (anim_build.py) : creature vers -Y ; haut/avant en m ; tangage + = nez vers le bas ; roulis + = tombe sur sa droite.
# Pattes (chaines 2 segments) : pli + = pied vers l'arriere. cou/tete : pli + = nez vers le bas. Queue (3 segments) : pli + = bout vers le haut, lacet = balayage.
# machoire.ouverture + = ouvre. Oreilles : pli + = vers l'avant.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

Q = ["queue1", "queue2", "queue3"]
def queue_pose(f, pli, lacet=0.0):  # attitude statique de la queue (repartie sur les 3 segments)
    d = {"f": f}
    for k, q in enumerate(Q): d[q + ".pli"] = round(pli * (0.5 + 0.25 * k), 2); d[q + ".lacet"] = round(lacet * (0.5 + 0.25 * k), 2)
    return d

def trot(n, amp, bob, tours=1, tang=0.0):
    """Trot diagonal : patte avant gauche + arriere droite en phase."""
    return fusion(
        sinus("pattes_av.pli_l", n, amp, tours), sinus("pattes_av.pli_r", n, -amp, tours),
        sinus("pattes_ar.pli_l", n, -amp, tours), sinus("pattes_ar.pli_r", n, amp, tours),
        [{"f": round(i * n / (4 * tours)), "haut": round(bob * (1 if i % 2 else 0), 3), "tangage": tang} for i in range(4 * tours + 1)])

clips = []
# --- Idle : nerveux, ne reste jamais fige
clips.append(clip("A_JewelEater_Idle", 96, fusion(
    [pose(0, ecrasement=1.0, **{"tete.pli": -2, "tete.lacet": -10, "cou.pli": 0, "machoire.ouverture": 0, "oreilles.pli_l": 0, "oreilles.pli_r": 0, "cote": -0.008}),
     pose(32, ecrasement=1.03, **{"tete.pli": 3, "tete.lacet": 12, "cou.pli": -3, "machoire.ouverture": 5, "oreilles.pli_l": 10, "cote": 0.008}),
     pose(44, ecrasement=1.03, **{"oreilles.pli_l": -4, "oreilles.pli_r": 12}),
     pose(64, ecrasement=1.0, **{"tete.pli": -3, "tete.lacet": -14, "cou.pli": 2, "machoire.ouverture": 0, "oreilles.pli_l": 0, "oreilles.pli_r": 0, "cote": -0.008}),
     pose(96, ecrasement=1.0, **{"tete.pli": -2, "tete.lacet": -10, "cou.pli": 0, "oreilles.pli_l": 0, "cote": -0.008})],
    onde(Q, "lacet", 96, 9, tours=2, retard=0.8, gain=1.35)), boucle=True))
# --- Walk : trot diagonal, tete qui balance
clips.append(clip("A_JewelEater_Walk", 56, fusion(
    trot(56, 20, 0.03, 1), onde(Q, "lacet", 56, 8, 1, 0.9, 1.4),
    sinus("cou.pli", 56, 3, 2), sinus("tete.lacet", 56, 5, 1, 1.0),
    [pose(0, **{"queue1.pli": 6}), pose(56, **{"queue1.pli": 6})]), boucle=True))
# --- Run : galop groupe (avants ensemble, arrieres ensemble en opposition), corps allonge
clips.append(clip("A_JewelEater_Run", 24, fusion(
    sinus("pattes_av.pli", 24, 40, 1), sinus("pattes_ar.pli", 24, -42, 1),
    sinus("tangage", 24, 5, 1, phase=1.2), sinus("haut", 24, 0.09, 1, base=0.11, phase=-1.0),
    sinus("cou.pli", 24, 6, 1, phase=1.2, base=10), sinus("machoire.ouverture", 24, 5, 1, base=6),
    onde(Q, "lacet", 24, 5, 1, 1.0, 1.4),
    [pose(0, **{"queue1.pli": 14, "oreilles.pli": -14, "tete.pli": 8}), pose(24, **{"queue1.pli": 14, "oreilles.pli": -14, "tete.pli": 8})]), boucle=True))
# --- Hit : couine, projete en arriere, oreilles plaquees, queue entre les pattes
clips.append(clip("A_JewelEater_Hit", 24, fusion(
    [pose(0, avant=0.0, haut=0.0, tangage=0, roulis=0, **{"cou.pli": 0, "tete.pli": 0, "machoire.ouverture": 0, "oreilles.pli": 0}),
     pose(3, avant=-0.484, haut=0.066, tangage=-13, roulis=9, interp="sortie", **{"cou.pli": -12, "tete.pli": -20, "machoire.ouverture": 16, "oreilles.pli": -26}),
     pose(9, avant=-0.396, haut=0.0, tangage=-6, roulis=4, **{"machoire.ouverture": 6}),
     pose(15, avant=-0.088, tangage=2, roulis=-1, **{"cou.pli": 2, "tete.pli": 3, "machoire.ouverture": 0}),
     pose(24, avant=0.0, haut=0.0, tangage=0, roulis=0, **{"cou.pli": 0, "tete.pli": 0, "oreilles.pli": 0})],
    [pose(0, **{"pattes_av.pli": 0}), pose(3, **{"pattes_av.pli": 18}), pose(24, **{"pattes_av.pli": 0})],
    [queue_pose(0, 0), queue_pose(3, -26), queue_pose(24, 0)])))
# --- Mort : couine, projete en arriere, retombe sur le flanc, pattes qui tressaillent, queue qui s'affaisse, dernier soupir
clips.append(clip("A_JewelEater_Death", 90, fusion(
    [pose(0, haut=0.0, avant=0.0, roulis=0, tangage=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "tete.lacet": 0, "machoire.ouverture": 0, "oreilles.pli": 0}),
     pose(4, haut=0.11, avant=-0.44, tangage=-15, roulis=8, interp="sortie", **{"cou.pli": -16, "tete.pli": -24, "machoire.ouverture": 32, "oreilles.pli": -28}),    # couinement
     pose(11, haut=0.308, avant=-1.1, tangage=-6, roulis=24, **{"machoire.ouverture": 20}),                                       # projete en arriere
     pose(19, haut=0.0, avant=-1.364, tangage=2, roulis=62, interp="entree", **{"cou.pli": 4, "tete.pli": 8, "machoire.ouverture": 6}),  # retombe
     pose(23, haut=0.11, avant=-1.408, roulis=80, interp="sortie"),                                                              # rebond
     pose(28, haut=0.0, avant=-1.452, roulis=86, interp="entree", **{"tete.pli": 14, "tete.lacet": 8}),
     pose(90, haut=0.0, avant=-1.452, roulis=86, ecrasement=0.97, **{"cou.pli": 8, "tete.pli": 16, "tete.lacet": 10, "machoire.ouverture": 0})],
    [pose(0, **{"pattes_av.ecart": 0, "pattes_ar.ecart": 0, "pattes_av.pli": 0, "pattes_ar.pli": 0}),
     pose(19, **{"pattes_av.ecart": -30, "pattes_ar.ecart": -26, "pattes_av.pli": -12, "pattes_ar.pli": 10}),
     pose(40, **{"pattes_av.pli_l": 0}), pose(44, **{"pattes_av.pli_l": 24, "pattes_ar.pli_r": -22}), pose(48, **{"pattes_av.pli_l": 4, "pattes_ar.pli_r": -2}),   # tressaillement 1
     pose(58, **{"pattes_av.pli_l": 4}), pose(61, **{"pattes_av.pli_l": 14, "pattes_ar.pli_r": -12}), pose(65, **{"pattes_av.pli_l": 2, "pattes_ar.pli_r": 0}),     # tressaillement 2
     pose(90, **{"pattes_av.ecart": -38, "pattes_ar.ecart": -32, "pattes_av.pli": -12, "pattes_ar.pli": 10})],
    [pose(66, **{"machoire.ouverture": 0}), pose(74, **{"machoire.ouverture": 12}), pose(90, **{"machoire.ouverture": 0})],     # dernier soupir
    [queue_pose(0, 0), queue_pose(6, 24), queue_pose(19, -6, 20), queue_pose(35, -34, 10), queue_pose(90, -40, 8)])))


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

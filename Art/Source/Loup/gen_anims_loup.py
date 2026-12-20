# Genere anims_loup.json (Loup v2, 20/12/2026) -- voir Docs/Architecture/Bestiaire_Fiches_Anim.md. Ne pas editer le JSON a la main.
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
clips.append(clip("A_Loup_Idle", 96, fusion(
    [pose(0, ecrasement=1.0, **{"tete.pli": -2, "tete.lacet": -10, "cou.pli": 0, "machoire.ouverture": 0, "oreilles.pli_l": 0, "oreilles.pli_r": 0, "cote": -0.008}),
     pose(32, ecrasement=1.03, **{"tete.pli": 3, "tete.lacet": 12, "cou.pli": -3, "machoire.ouverture": 5, "oreilles.pli_l": 10, "cote": 0.008}),
     pose(44, ecrasement=1.03, **{"oreilles.pli_l": -4, "oreilles.pli_r": 12}),
     pose(64, ecrasement=1.0, **{"tete.pli": -3, "tete.lacet": -14, "cou.pli": 2, "machoire.ouverture": 0, "oreilles.pli_l": 0, "oreilles.pli_r": 0, "cote": -0.008}),
     pose(96, ecrasement=1.0, **{"tete.pli": -2, "tete.lacet": -10, "cou.pli": 0, "oreilles.pli_l": 0, "cote": -0.008})],
    onde(Q, "lacet", 96, 9, tours=2, retard=0.8, gain=1.35)), boucle=True))
# --- Walk : trot diagonal, tete qui balance
clips.append(clip("A_Loup_Walk", 40, fusion(
    trot(40, 24, 0.015, 1), onde(Q, "lacet", 40, 10, 1, 0.9, 1.4),
    sinus("cou.pli", 40, 4, 2), sinus("tete.lacet", 40, 6, 1, 1.0),
    [pose(0, **{"queue1.pli": 6}), pose(40, **{"queue1.pli": 6})]), boucle=True))
# --- Run : galop groupe (avants ensemble, arrieres ensemble en opposition), corps allonge
clips.append(clip("A_Loup_Run", 24, fusion(
    sinus("pattes_av.pli", 24, 40, 1), sinus("pattes_ar.pli", 24, -42, 1),
    sinus("tangage", 24, 5, 1, phase=1.2), sinus("haut", 24, 0.04, 1, base=0.05, phase=-1.0),
    sinus("cou.pli", 24, 6, 1, phase=1.2, base=10), sinus("machoire.ouverture", 24, 5, 1, base=6),
    onde(Q, "lacet", 24, 5, 1, 1.0, 1.4),
    [pose(0, **{"queue1.pli": 14, "oreilles.pli": -14, "tete.pli": 8}), pose(24, **{"queue1.pli": 14, "oreilles.pli": -14, "tete.pli": 8})]), boucle=True))
# --- Morsure : recul, gueule grande ouverte, coup de museau + claque, secoue la tete deux fois
clips.append(clip("A_Loup_Attack_Bite", 52, fusion(
    [pose(0, haut=0, avant=0, tangage=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "tete.lacet": 0, "machoire.ouverture": 0}),
     pose(12, haut=-0.05, avant=-0.16, tangage=-8, ecrasement=0.94, interp="sortie", **{"cou.pli": -14, "tete.pli": -24, "machoire.ouverture": 38, "oreilles.pli": -20}),
     pose(15, avant=-0.17, **{"machoire.ouverture": 40}),   # tenue de l'anticipation
     pose(18, haut=0.03, avant=0.5, tangage=12, ecrasement=1.05, interp="entree", **{"cou.pli": 14, "tete.pli": 22, "machoire.ouverture": 0}),
     pose(22, avant=0.46, tangage=8, **{"tete.lacet": 26, "machoire.ouverture": 0}),
     pose(26, avant=0.44, **{"tete.lacet": -26}), pose(30, avant=0.4, **{"tete.lacet": 18}),
     pose(34, avant=0.34, **{"tete.lacet": 0, "cou.pli": 4, "tete.pli": 6}),
     pose(52, haut=0, avant=0, tangage=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "oreilles.pli": 0, "queue1.pli": 0})],
    [pose(0, **{"pattes_av.pli": 0, "pattes_ar.pli": 0}), pose(12, **{"pattes_av.pli": -10, "pattes_ar.pli": 16}),
     pose(18, interp="entree", **{"pattes_av.pli": -34, "pattes_ar.pli": 36}), pose(34, **{"pattes_av.pli": -8, "pattes_ar.pli": 8}), pose(52, **{"pattes_av.pli": 0, "pattes_ar.pli": 0})],
    [queue_pose(0, 0), queue_pose(12, 16), queue_pose(18, 26), queue_pose(52, 0)]),
    evenements={"morsure_impact": 18, "secousse": [22, 26, 30]}))
# --- Bond : s'accroupit, bondit en arc, griffes en avant, retombe ecrase, rebondit
clips.append(clip("A_Loup_Attack_Pounce", 64, fusion(
    [pose(0, haut=0, avant=0, tangage=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "machoire.ouverture": 0}),
     pose(14, haut=-0.1, avant=-0.2, tangage=-12, ecrasement=0.84, interp="sortie", **{"cou.pli": -10, "tete.pli": -14, "machoire.ouverture": 6}),
     pose(18, haut=-0.11, avant=-0.21, ecrasement=0.82),    # tenue : ramasse son elan
     pose(25, haut=0.45, avant=0.65, tangage=-6, ecrasement=1.1, interp="entree", **{"cou.pli": 4, "tete.pli": 10, "machoire.ouverture": 28}),
     pose(31, haut=0.52, avant=1.0, tangage=16, ecrasement=1.0, **{"tete.pli": 20}),
     pose(38, haut=0.0, avant=1.3, tangage=8, ecrasement=0.82, interp="entree", **{"machoire.ouverture": 0}),
     pose(43, haut=0.04, avant=1.28, ecrasement=1.04),   # rebond
     pose(64, haut=0, avant=0, tangage=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0})],
    [pose(0, **{"pattes_av.pli": 0, "pattes_ar.pli": 0}), pose(14, **{"pattes_av.pli": 10, "pattes_ar.pli": 16}),
     pose(25, interp="entree", **{"pattes_av.pli": -52, "pattes_ar.pli": 55}), pose(38, **{"pattes_av.pli": -12, "pattes_ar.pli": 14}), pose(64, **{"pattes_av.pli": 0, "pattes_ar.pli": 0})],
    [queue_pose(0, 0), queue_pose(14, 24), queue_pose(31, -12), queue_pose(64, 0)]),
    evenements={"bond_decollage": 24, "bond_impact": 38}))
# --- Hurlement : tete au ciel, gueule ouverte, poitrail qui gonfle, queue raide, oreilles en arriere
clips.append(clip("A_Loup_Howl", 88, fusion(
    [pose(0, tangage=0, haut=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "machoire.ouverture": 0, "oreilles.pli": 0}),
     pose(14, tangage=-4, haut=-0.02, ecrasement=0.97, interp="sortie", **{"cou.pli": 6, "tete.pli": 8}),            # prend son souffle
     pose(30, tangage=-16, haut=0.02, ecrasement=1.06, interp="sortie", **{"cou.pli": -26, "tete.pli": -48, "machoire.ouverture": 34, "oreilles.pli": -22}),
     pose(70, tangage=-16, ecrasement=1.04, **{"cou.pli": -26, "tete.pli": -50, "machoire.ouverture": 30}),
     pose(88, tangage=0, haut=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "machoire.ouverture": 0, "oreilles.pli": 0})],
    [pose(f, **{"tete.pli": -48 + 3 * ((f // 4) % 2) * (1 if 36 < f < 68 else 0)}) for f in range(36, 69, 4)],      # tremblement de la voix
    [pose(0, **{"pattes_av.pli": 0}), pose(30, **{"pattes_av.pli": 10}), pose(70, **{"pattes_av.pli": 10}), pose(88, **{"pattes_av.pli": 0})],
    [queue_pose(0, 0), queue_pose(30, 22), queue_pose(70, 22), queue_pose(88, 0)]),
    evenements={"hurlement_pic": 38}))
# --- Hit : couine, projete en arriere, oreilles plaquees, queue entre les pattes
clips.append(clip("A_Loup_Hit", 24, fusion(
    [pose(0, avant=0, haut=0, tangage=0, roulis=0, **{"cou.pli": 0, "tete.pli": 0, "machoire.ouverture": 0, "oreilles.pli": 0}),
     pose(3, avant=-0.22, haut=0.03, tangage=-13, roulis=9, interp="sortie", **{"cou.pli": -12, "tete.pli": -20, "machoire.ouverture": 16, "oreilles.pli": -26}),
     pose(9, avant=-0.18, haut=0, tangage=-6, roulis=4, **{"machoire.ouverture": 6}),
     pose(15, avant=-0.04, tangage=2, roulis=-1, **{"cou.pli": 2, "tete.pli": 3, "machoire.ouverture": 0}),
     pose(24, avant=0, haut=0, tangage=0, roulis=0, **{"cou.pli": 0, "tete.pli": 0, "oreilles.pli": 0})],
    [pose(0, **{"pattes_av.pli": 0}), pose(3, **{"pattes_av.pli": 18}), pose(24, **{"pattes_av.pli": 0})],
    [queue_pose(0, 0), queue_pose(3, -26), queue_pose(24, 0)])))
# --- Mort : couine, projete en arriere, retombe sur le flanc, pattes qui tressaillent, queue qui s'affaisse, dernier soupir
clips.append(clip("A_Loup_Death", 90, fusion(
    [pose(0, haut=0, avant=0, roulis=0, tangage=0, ecrasement=1.0, **{"cou.pli": 0, "tete.pli": 0, "tete.lacet": 0, "machoire.ouverture": 0, "oreilles.pli": 0}),
     pose(4, haut=0.05, avant=-0.2, tangage=-15, roulis=8, interp="sortie", **{"cou.pli": -16, "tete.pli": -24, "machoire.ouverture": 32, "oreilles.pli": -28}),    # couinement
     pose(11, haut=0.14, avant=-0.5, tangage=-6, roulis=24, **{"machoire.ouverture": 20}),                                       # projete en arriere
     pose(19, haut=0.0, avant=-0.62, tangage=2, roulis=62, interp="entree", **{"cou.pli": 4, "tete.pli": 8, "machoire.ouverture": 6}),  # retombe
     pose(23, haut=0.05, avant=-0.64, roulis=80, interp="sortie"),                                                              # rebond
     pose(28, haut=0.0, avant=-0.66, roulis=86, interp="entree", **{"tete.pli": 14, "tete.lacet": 8}),
     pose(90, haut=0.0, avant=-0.66, roulis=86, ecrasement=0.97, **{"cou.pli": 8, "tete.pli": 16, "tete.lacet": 10, "machoire.ouverture": 0})],
    [pose(0, **{"pattes_av.ecart": 0, "pattes_ar.ecart": 0, "pattes_av.pli": 0, "pattes_ar.pli": 0}),
     pose(19, **{"pattes_av.ecart": -30, "pattes_ar.ecart": -26, "pattes_av.pli": -12, "pattes_ar.pli": 10}),
     pose(40, **{"pattes_av.pli_l": 0}), pose(44, **{"pattes_av.pli_l": 24, "pattes_ar.pli_r": -22}), pose(48, **{"pattes_av.pli_l": 4, "pattes_ar.pli_r": -2}),   # tressaillement 1
     pose(58, **{"pattes_av.pli_l": 4}), pose(61, **{"pattes_av.pli_l": 14, "pattes_ar.pli_r": -12}), pose(65, **{"pattes_av.pli_l": 2, "pattes_ar.pli_r": 0}),     # tressaillement 2
     pose(90, **{"pattes_av.ecart": -38, "pattes_ar.ecart": -32, "pattes_av.pli": -12, "pattes_ar.pli": 10})],
    [pose(66, **{"machoire.ouverture": 0}), pose(74, **{"machoire.ouverture": 12}), pose(90, **{"machoire.ouverture": 0})],     # dernier soupir
    [queue_pose(0, 0), queue_pose(6, 24), queue_pose(19, -6, 20), queue_pose(35, -34, 10), queue_pose(90, -40, 8)])))

spec = {"_doc": "Clips du loup (Loup v2, fiches Docs/Architecture/Bestiaire_Fiches_Anim.md) pour anim_build.py ; genere par gen_anims_loup.py. 30 i/s, sur place. evenements = frames pour AnimNotify dans UE.",
        "_fichier": "anims_loup.json", "armature": "Armature_Loup", "mesh": "SK_Loup", "fps": 30, "sol": True,
        "corps": "body", "masse": "body_squash",
        "chaines": {
            "pattes_av": {"os_l": ["leg_fl_up", "leg_fl_lo"], "os_r": ["leg_fr_up", "leg_fr_lo"], "repartition": [1.0, -0.5]},
            "pattes_ar": {"os_l": ["leg_bl_up", "leg_bl_lo"], "os_r": ["leg_br_up", "leg_br_lo"], "repartition": [1.0, -0.6]},
            "oreilles": {"os_l": ["ear_l"], "os_r": ["ear_r"], "repartition": [1.0], "suivi": {"raideur": 200, "amorti": 9, "gain": 90, "gain_haut": 1.0}}},
        "simples": {"cou": "neck", "tete": "head", "machoire": "jaw", "queue1": "tail1", "queue2": "tail2", "queue3": "tail3"},
        "suivis_simples": {"queue1": {"raideur": 170, "amorti": 8, "gain": 60}, "queue2": {"raideur": 120, "amorti": 6, "gain": 90}, "queue3": {"raideur": 90, "amorti": 5, "gain": 130},
                           "cou": {"raideur": 220, "amorti": 10, "gain": 25}, "tete": {"raideur": 180, "amorti": 9, "gain": 35}},
        "clips": clips}
ecrire(spec, __file__)

# Genere anims_boss2.json (Gardien de la montagne, Boss2 v2, 20/12/2026) -- voir Docs/Architecture/Bestiaire_Fiches_Anim.md.
# Crabe-araignee vers -Y. Pattes (2 segments, diagonale vers l'exterieur et le bas) : pli + = pied vers l'arriere ; ecart + = pied vers l'interieur (- = pied leve vers l'exterieur).
# Faux (3 segments) : "faux.ecart" + = lame vers le bas, - = vers le haut (suffixes _l/_r pour un seul cote) ; epaule_l/r.lacet : balayage horizontal (gauche : + = arriere ; droite : + = avant).
# face.pli + = vers le bas. Pas d'ecrasement (corps rigide).
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

def pas(n, amp, lift, tours=1):
    """Marche en tripodes : (avant G, milieu D, arriere G) en phase, l'autre tripode en opposition. 8 cles par cycle."""
    K = []
    for i in range(8 * tours + 1):
        f = round(i * n / (8 * tours)); a = 2 * math.pi * i / 8
        d = {"f": f}
        for ch, sgn in (("av", 1), ("mi", -1), ("ar", 1)):
            d[f"pattes_{ch}.pli_l"] = round(sgn * amp * math.sin(a), 2)
            d[f"pattes_{ch}.pli_r"] = round(-sgn * amp * math.sin(a), 2)
            d[f"pattes_{ch}.ecart_l"] = round(-lift * max(0.0, sgn * math.cos(a)), 2)
            d[f"pattes_{ch}.ecart_r"] = round(-lift * max(0.0, -sgn * math.cos(a)), 2)
        K.append(d)
    return K

clips = []
# --- Idle : respire, la face oscille, les lames se croisent lentement, une patte se repositionne
clips.append(clip("A_Boss2_Idle", 96, fusion(
    [pose(0, haut=0, tangage=0, **{"face.lacet": -6, "face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(32, haut=0.03, tangage=-1.5, **{"face.lacet": 8, "face.pli": -3, "faux.ecart_l": -6, "faux.ecart_r": 2, "epaule_l.lacet": 4, "epaule_r.lacet": -4}),
     pose(64, haut=-0.012, tangage=1, **{"face.lacet": -4, "face.pli": 2, "faux.ecart_l": 3, "faux.ecart_r": -5, "epaule_l.lacet": -2, "epaule_r.lacet": 2}),
     pose(96, haut=0, tangage=0, **{"face.lacet": -6, "face.pli": 0, "faux.ecart": 0, "faux.ecart_l": 0, "faux.ecart_r": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0})],
    [pose(36, **{"pattes_mi.ecart_l": 0}), pose(46, **{"pattes_mi.ecart_l": -16, "pattes_mi.pli_l": 6}), pose(58, **{"pattes_mi.ecart_l": 0, "pattes_mi.pli_l": 0})]), boucle=True))
clips.append(clip("A_Boss2_Walk", 48, fusion(
    pas(48, 14, 16), sinus("face.lacet", 48, 4, 1), sinus("faux.ecart", 48, 4, 2, base=-6), sinus("epaule_l.lacet", 48, 3, 1), sinus("epaule_r.lacet", 48, -3, 1),
    [pose(0, haut=0, tangage=2), pose(12, haut=0.03), pose(24, haut=0), pose(36, haut=0.03), pose(48, haut=0, tangage=2)]), boucle=True))
clips.append(clip("A_Boss2_Charge", 28, fusion(
    pas(28, 24, 24, 1), sinus("face.lacet", 28, 3, 1), [pose(0, haut=0, tangage=10, **{"face.pli": 10, "faux.ecart": -34, "epaule_l.lacet": -26, "epaule_r.lacet": 26}),
     pose(14, haut=0.07), pose(28, haut=0, tangage=10, **{"face.pli": 10, "faux.ecart": -34, "epaule_l.lacet": -26, "epaule_r.lacet": 26})]), boucle=True))
# --- Fauchage : lame droite haute, balayage large, lame gauche en suivi (impact f26 puis f31)
clips.append(clip("A_Boss2_Attack_Slash", 60, fusion(
    [pose(0, avant=0, tangage=0, haut=0, **{"face.pli": 0, "face.lacet": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(14, avant=-0.14, tangage=-6, haut=0.07, interp="sortie", **{"face.lacet": 10, "faux.ecart_r": -70, "faux.ecart_l": -30, "epaule_r.lacet": -38, "epaule_l.lacet": 22}),
     pose(18, avant=-0.15, **{"face.lacet": 12}),                       # tenue en haut
     pose(26, avant=0.42, tangage=9, haut=-0.04, interp="entree", **{"face.lacet": -14, "face.pli": 6, "faux.ecart_r": 24, "epaule_r.lacet": 46}),
     pose(31, avant=0.4, **{"faux.ecart_l": 22, "epaule_l.lacet": -40, "faux.ecart_r": 14, "epaule_r.lacet": 36}),
     pose(60, avant=0, tangage=0, haut=0, **{"face.lacet": 0, "face.pli": 0, "faux.ecart": 0, "faux.ecart_l": 0, "faux.ecart_r": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0})],
    [pose(0, **{"pattes_av.pli": 0}), pose(14, **{"pattes_av.pli": 12}), pose(26, **{"pattes_av.pli": -10}), pose(60, **{"pattes_av.pli": 0})]),
    evenements={"faux_impact": [26, 31]}))
# --- Ecrasement : se cabre, lames dressees, s'abat (onde de choc f30), reste plante puis se degage
clips.append(clip("A_Boss2_Attack_Slam", 72, fusion(
    [pose(0, avant=0, tangage=0, haut=0, **{"face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(20, avant=-0.1, tangage=-16, haut=0.12, interp="sortie", **{"face.pli": -12, "faux.ecart": -78, "epaule_l.lacet": 10, "epaule_r.lacet": -10}),
     pose(24, tangage=-17, haut=0.13),
     pose(30, avant=0.3, tangage=9, haut=-0.06, interp="entree", **{"face.pli": 12, "faux.ecart": 48, "epaule_l.lacet": -18, "epaule_r.lacet": 18}),
     pose(36, avant=0.28, haut=-0.07), pose(46, avant=0.28, haut=-0.07, **{"faux.ecart": 44}),
     pose(72, avant=0, tangage=0, haut=0, **{"face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0})],
    [pose(0, **{"pattes_ar.pli": 0, "pattes_av.ecart": 0}), pose(20, **{"pattes_ar.pli": -14, "pattes_av.ecart": -18}), pose(30, **{"pattes_ar.pli": 8, "pattes_av.ecart": 6}), pose(72, **{"pattes_ar.pli": 0, "pattes_av.ecart": 0})]),
    evenements={"onde_de_choc": 30}))
# --- Tourbillon : se cabre, 360 deg faux ecartees, freine avec depassement
clips.append(clip("A_Boss2_Attack_Spin", 78, fusion(
    [pose(0, lacet=0, haut=0, tangage=0, roulis=0, **{"faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(14, lacet=-14, haut=0.06, tangage=-6, interp="sortie", **{"faux.ecart": -22, "epaule_l.lacet": 34, "epaule_r.lacet": -34}),    # ramasse son elan
     pose(56, lacet=372, haut=0.04, roulis=6, interp="lin", **{"epaule_l.lacet": 38, "epaule_r.lacet": -38}),
     pose(66, lacet=358, haut=0.0, roulis=0, interp="sortie"),
     pose(72, lacet=360, tangage=0, **{"faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(78, lacet=360)],
    sinus("pattes_av.pli_l", 78, 18, 3), sinus("pattes_av.pli_r", 78, -18, 3), sinus("pattes_ar.pli_l", 78, -18, 3), sinus("pattes_ar.pli_r", 78, 18, 3)),
    evenements={"tourbillon_debut": 14, "tourbillon_fin": 56}))
# --- Rugissement : se cabre, face au ciel, lames ecartees, vibre
clips.append(clip("A_Boss2_Roar", 80, fusion(
    [pose(0, tangage=0, haut=0, **{"face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(14, tangage=3, haut=-0.03, interp="sortie", **{"face.pli": 6}),                                       # inspire
     pose(26, tangage=-15, haut=0.1, interp="sortie", **{"face.pli": -34, "faux.ecart": -48, "epaule_l.lacet": 32, "epaule_r.lacet": -32}),
     pose(66, tangage=-15, haut=0.1, **{"face.pli": -34, "faux.ecart": -48}),
     pose(80, tangage=0, haut=0, **{"face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0})],
    [pose(f, haut=0.1 + (0.012 if (f // 3) % 2 else -0.012), **{"face.lacet": 4 * (1 if (f // 3) % 2 else -1)}) for f in range(30, 63, 3)],
    [pose(0, **{"pattes_ar.pli": 0}), pose(26, **{"pattes_ar.pli": -16}), pose(66, **{"pattes_ar.pli": -16}), pose(80, **{"pattes_ar.pli": 0})]),
    evenements={"rugissement_pic": 30}))
clips.append(clip("A_Boss2_Hit", 26, fusion(
    [pose(0, avant=0, tangage=0, roulis=0, haut=0, **{"face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(4, avant=-0.26, tangage=-9, roulis=3, haut=0.02, interp="sortie", **{"face.pli": -14, "faux.ecart": -36, "epaule_l.lacet": -26, "epaule_r.lacet": 26}),   # lames ramenees devant
     pose(10, avant=-0.22, roulis=-3), pose(14, avant=-0.16, roulis=2), pose(18, avant=-0.08, roulis=0),
     pose(26, avant=0, tangage=0, roulis=0, haut=0, **{"face.pli": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0})],
    [pose(0, **{"pattes_av.pli": 0}), pose(4, **{"pattes_av.pli": 14}), pose(26, **{"pattes_av.pli": 0})])))
# --- Mort : cri, la lame gauche se brise et tombe, les pattes cedent (arriere, milieu, avant), le corps s'ecrase, derniere secousse, lames qui retombent
clips.append(clip("A_Boss2_Death", 120, fusion(
    [pose(0, haut=0, avant=0, tangage=0, roulis=0, **{"face.pli": 0, "face.lacet": 0, "faux.ecart": 0, "epaule_l.lacet": 0, "epaule_r.lacet": 0}),
     pose(8, haut=0.06, tangage=-12, roulis=3, interp="sortie", **{"face.pli": -30, "faux.ecart": -42, "epaule_l.lacet": 20, "epaule_r.lacet": -20}),    # cri
     pose(16, haut=0.04, tangage=-9, **{"faux.ecart_l": 62, "epaule_l.lacet": 44}),                                                                             # lame gauche brisee, pend
     pose(26, haut=-0.04, tangage=-5, roulis=-4, **{"face.pli": -14, "faux.ecart_r": -30}),
     pose(40, haut=-0.1, tangage=-2, roulis=3, **{"face.pli": -4, "face.lacet": 8}),
     pose(54, haut=-0.17, tangage=5, roulis=-3, interp="entree", **{"face.pli": 10, "faux.ecart_r": 10}),
     pose(64, haut=-0.2, tangage=6, roulis=0, **{"face.pli": 14, "face.lacet": 0}),                                                                            # ecrase
     pose(70, haut=-0.17, interp="sortie"), pose(76, haut=-0.2, interp="entree"),                                                                              # rebond
     pose(120, haut=-0.2, tangage=6, **{"face.pli": 16})],
    [pose(0, **{"pattes_ar.ecart": 0, "pattes_mi.ecart": 0, "pattes_av.ecart": 0, "pattes_ar.pli": 0, "pattes_mi.pli": 0, "pattes_av.pli": 0}),
     pose(22, **{"pattes_ar.ecart": 0}), pose(32, **{"pattes_ar.ecart": -26, "pattes_ar.pli": 10}),      # arrieres cedent
     pose(40, **{"pattes_mi.ecart": 0}), pose(50, **{"pattes_mi.ecart": -30, "pattes_mi.pli": 6}),       # milieux
     pose(56, **{"pattes_av.ecart": 0}), pose(66, **{"pattes_av.ecart": -28, "pattes_av.pli": -8}),      # avants
     pose(120, **{"pattes_ar.ecart": -32, "pattes_mi.ecart": -34, "pattes_av.ecart": -30, "pattes_ar.pli": 10, "pattes_mi.pli": 6, "pattes_av.pli": -8})],
    [pose(82, **{"faux.ecart_r": 10, "epaule_r.lacet": 0}), pose(90, **{"faux.ecart_r": -26, "epaule_r.lacet": -12}), pose(96, **{"faux.ecart_r": 8}),       # derniere secousse
     pose(104, **{"faux.ecart_r": -10}), pose(120, **{"faux.ecart_r": 56, "epaule_r.lacet": -22, "faux.ecart_l": 62, "epaule_l.lacet": 44})]),            # lames qui retombent
    evenements={"lame_brisee": 16, "ecrasement": 64, "derniere_secousse": 90}))

spec = {"_doc": "Clips du Gardien de la montagne (Boss2 v2, fiches Docs/Architecture/Bestiaire_Fiches_Anim.md) pour anim_build.py ; genere par gen_anims_boss2.py. 30 i/s, sur place.",
        "_fichier": "anims_boss2.json", "armature": "Armature_Boss2", "mesh": "SK_Boss2", "fps": 30, "sol": True,
        "corps": "body", "masse": "body",
        "chaines": {"pattes_av": {"os_l": ["leg_fl_up", "leg_fl_lo"], "os_r": ["leg_fr_up", "leg_fr_lo"], "repartition": [1.0, -0.5]},
                    "pattes_mi": {"os_l": ["leg_ml_up", "leg_ml_lo"], "os_r": ["leg_mr_up", "leg_mr_lo"], "repartition": [1.0, -0.5]},
                    "pattes_ar": {"os_l": ["leg_bl_up", "leg_bl_lo"], "os_r": ["leg_br_up", "leg_br_lo"], "repartition": [1.0, -0.5]},
                    "faux": {"os_l": ["scythe1_l", "scythe2_l", "scythe3_l"], "os_r": ["scythe1_r", "scythe2_r", "scythe3_r"], "repartition": [0.35, 0.4, 0.45],
                             "suivi": {"raideur": 110, "amorti": 6, "gain": 60, "gain_haut": 1.0}}},
        "simples": {"epaule_l": "shoulder_l", "epaule_r": "shoulder_r", "face": "face"},
        "suivis_simples": {"face": {"raideur": 160, "amorti": 8, "gain": 30}},
        "clips": clips}
ecrire(spec, __file__)

# Genere anims_dardelle.json (clips de Dardelle pour Art/Pipeline/Blender/anim_build.py).
# Le battement d'ailes (cycle de 4 frames) est trop repetitif pour etre ecrit a la main : on genere les cles.
# Vol : l'altitude est tenue en jeu par BP_FlyingComponent (ENEMY-Types) -> HOVER = 0, les clips restent autour de l'origine.
# ailes.ecart : + = ailes vers l'exterieur et le bas, - = vers le haut.
# abdomen.pli : + = dard ramene sous le corps vers l'avant ; tete.pli : + = nez vers le haut.
# Usage : python gen_anims_dardelle.py   (ecrit anims_dardelle.json a cote)
import json, math, os

HOVER = 0.0
HAUT, BAS = -28, 34          # ecart des ailes en haut / en bas de battement


def battement(f0, f1, periode=4, amp=1.0, decal=0.0):
    """Cles d'ailes de f0 a f1 (inclus), alternance haut/bas toutes les periode/2 frames."""
    cles, f, haut = [], f0, True
    while f <= f1:
        cles.append({"f": f, "ailes.ecart": round((HAUT if haut else BAS) * amp + decal, 1)})
        haut = not haut
        f += periode // 2
    return cles


def fusion(*listes):
    """Fusionne des listes de cles par frame (les canaux d'une meme frame sont regroupes)."""
    par_f = {}
    for l in listes:
        for k in l:
            d = par_f.setdefault(k["f"], {"f": k["f"]})
            for c, v in k.items():
                if c != "f":
                    d[c] = v
    return [par_f[f] for f in sorted(par_f)]


def bob(n, amp, tours=1, tangage=0.0, base=HOVER):
    pas = n // (4 * tours)
    return [{"f": i * pas, "haut": round(base + amp * math.sin(i * math.pi / 2), 3), "tangage": tangage} for i in range(4 * tours + 1)]


clips = []
# Idle : vol stationnaire, leger balancement
clips.append({"nom": "A_Dardelle_Idle", "frames": 60, "boucle": True, "cles": fusion(
    bob(60, 0.04, 1, 4),
    [{"f": 0, "roulis": -2, "tete.pli": 0, "abdomen.pli": 0}, {"f": 30, "roulis": 2, "tete.pli": 4, "abdomen.pli": 6},
     {"f": 60, "roulis": -2, "tete.pli": 0, "abdomen.pli": 0}],
    battement(0, 60))})
# Fly : deplacement, penche vers l'avant
clips.append({"nom": "A_Dardelle_Fly", "frames": 40, "boucle": True, "cles": fusion(
    bob(40, 0.05, 2, 14),
    [{"f": 0, "abdomen.pli": -6, "tete.pli": 6, "roulis": -4}, {"f": 20, "abdomen.pli": -2, "roulis": 4}, {"f": 40, "abdomen.pli": -6, "tete.pli": 6, "roulis": -4}],
    battement(0, 40))})
# Attack_Sting : recul vers le haut, puis pique vers l'avant, dard ramene sous le corps ; impact f22
clips.append({"nom": "A_Dardelle_Attack_Sting", "frames": 46, "evenements": {"piqure_impact": 22}, "cles": fusion(
    [{"f": 0, "haut": HOVER, "avant": 0, "tangage": 4, "abdomen.pli": 0, "tete.pli": 0},
     {"f": 15, "haut": HOVER + 0.2, "avant": -0.15, "tangage": -12, "abdomen.pli": 25, "tete.pli": 8, "interp": "sortie"},
     {"f": 22, "haut": HOVER - 0.12, "avant": 0.5, "tangage": 22, "abdomen.pli": 70, "tete.pli": -6, "interp": "entree"},
     {"f": 28, "haut": HOVER - 0.08, "avant": 0.42, "tangage": 14, "abdomen.pli": 50},
     {"f": 46, "haut": HOVER, "avant": 0, "tangage": 4, "abdomen.pli": 0, "tete.pli": 0}],
    battement(0, 12), battement(14, 24, 2, 1.1), battement(26, 46))})
# Attack_Shoot : abdomen ramene sous le corps, dard pointe vers l'avant, tir f20 (le dard part en projectile)
clips.append({"nom": "A_Dardelle_Attack_Shoot", "frames": 40, "evenements": {"tir": 20}, "cles": fusion(
    [{"f": 0, "haut": HOVER, "avant": 0, "tangage": 4, "abdomen.pli": 0, "tete.pli": 0},
     {"f": 12, "haut": HOVER + 0.1, "avant": -0.05, "tangage": -8, "abdomen.pli": 85, "tete.pli": 10, "interp": "sortie"},
     {"f": 20, "haut": HOVER + 0.12, "avant": -0.14, "tangage": -14, "abdomen.pli": 100, "tete.pli": 4, "interp": "entree"},
     {"f": 25, "haut": HOVER + 0.06, "avant": -0.08, "tangage": -4, "abdomen.pli": 55},
     {"f": 40, "haut": HOVER, "avant": 0, "tangage": 4, "abdomen.pli": 0, "tete.pli": 0}],
    battement(0, 40))})
# Hit : projete en arriere, ailes desordonnees
clips.append({"nom": "A_Dardelle_Hit", "frames": 18, "cles": fusion(
    [{"f": 0, "haut": HOVER, "avant": 0, "tangage": 4, "roulis": 0, "tete.pli": 0, "abdomen.pli": 0},
     {"f": 3, "haut": HOVER - 0.08, "avant": -0.14, "tangage": -16, "roulis": 14, "tete.pli": 14, "abdomen.pli": -15, "interp": "sortie"},
     {"f": 18, "haut": HOVER, "avant": 0, "tangage": 4, "roulis": 0, "tete.pli": 0, "abdomen.pli": 0}],
    battement(0, 18))})
# Death : sursaut, ailes qui lachent, chute au sol sur le flanc, ailes etalees
clips.append({"nom": "A_Dardelle_Death", "frames": 50, "suivi": False, "cles": fusion(
    [{"f": 0, "haut": HOVER, "avant": 0, "tangage": 4, "roulis": 0, "tete.pli": 0, "abdomen.pli": 0},
     {"f": 4, "haut": HOVER + 0.06, "avant": -0.12, "tangage": -14, "roulis": 10, "tete.pli": 16, "abdomen.pli": -12, "interp": "sortie"},
     {"f": 26, "haut": 0.0, "avant": -0.18, "tangage": 6, "roulis": 70, "tete.pli": -10, "abdomen.pli": 25, "interp": "entree"},
     {"f": 31, "haut": 0.04, "roulis": 64, "interp": "sortie"},
     {"f": 36, "haut": 0.0, "roulis": 70, "interp": "entree"},
     {"f": 50, "haut": 0.0, "avant": -0.18, "tangage": 6, "roulis": 70, "tete.pli": -12, "abdomen.pli": 28}],
    battement(0, 10),
    [{"f": 18, "ailes.ecart": 10}, {"f": 30, "ailes.ecart": 55, "interp": "entree"}, {"f": 34, "ailes.ecart": 48}, {"f": 50, "ailes.ecart": 52}])})

spec = {
    "_doc": "Clips de Dardelle (mob guepe volante) pour Art/Pipeline/Blender/anim_build.py ; genere par gen_anims_dardelle.py (ne pas editer a la main). 30 i/s, sur place, altitude tenue en jeu (BP_FlyingComponent). evenements = frames a reporter en AnimNotify dans UE (impact = AN_EnemyContactHit).",
    "armature": "Armature_Dardelle", "mesh": "SK_Dardelle", "fps": 30, "sol": True,
    "corps": "body", "masse": "body",
    "chaines": {"ailes": {"os_l": ["wing_l"], "os_r": ["wing_r"], "repartition": [1.0]}},
    "simples": {"tete": "head", "abdomen": "abdomen"},
    "suivis_simples": {"abdomen": {"raideur": 240, "amorti": 10, "gain": 120, "gain_haut": 1.0}},
    "clips": clips,
}
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "anims_dardelle.json"), "w", encoding="utf-8"), indent=1)
print("ok", [(c["nom"], len(c["cles"])) for c in clips])

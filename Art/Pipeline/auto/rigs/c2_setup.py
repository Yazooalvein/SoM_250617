# Ecrit pour chaque creature : t11_02_rig.py (inclut c2_rig.py) et anims_<nom>.json (Idle, Walk, Attack, Hit, Death).
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Art", "Pipeline", "Blender"))
from anim_lib import clip, pose, sinus, fusion

ARCH = {"FauveObsidienne": "quad", "Cuirasablon": "quad",
        "Artificier": "adult", "GobelinCendre": "biped", "PiafPillard": "biped", "Braisillon": "biped",
        "Dardecendre": "multi", "Faucharde": "spider4", "Calebrasille": "blob", "DroneBraise": "blob", "Grondver": "worm"}


def clips(N, a, H):
    A = lambda s: f"A_{N}_{s}"
    zero = dict(haut=0, avant=0, tangage=0, roulis=0, ecrasement=1.0)
    idle = [sinus("ecrasement", 60, .025, base=1.0)]
    walk = [sinus("haut", 32, .02 * H, 2, base=.02 * H), sinus("roulis", 32, 3)]
    att = [[pose(0, **zero), pose(14, haut=0, avant=-.12 * H, tangage=-10, ecrasement=.9, interp="sortie"),
            pose(20, haut=.08 * H, avant=.4 * H, tangage=14, ecrasement=1.07, interp="entree"),
            pose(30, avant=.34 * H, tangage=8, ecrasement=.95), pose(46, **zero)]]
    hit = [[pose(0, **zero), pose(3, avant=-.12 * H, tangage=-9, roulis=6, ecrasement=.93, interp="sortie"), pose(20, **zero)]]
    mort = [[pose(0, **zero), pose(8, haut=.12 * H, avant=-.2 * H, tangage=-14, ecrasement=1.08, interp="sortie"),
             pose(22, haut=0, avant=-.3 * H, roulis=82, tangage=0, ecrasement=.9, interp="entree"),
             pose(27, haut=.04 * H, roulis=76), pose(32, haut=0, roulis=84, interp="entree"), pose(60, haut=0, avant=-.3 * H, roulis=84, ecrasement=.92)]]
    chaines, simples, suivis = {}, {}, {}
    if a == "quad":
        chaines = {"av": {"os_l": ["leg_fl_up", "leg_fl_lo"], "os_r": ["leg_fr_up", "leg_fr_lo"], "repartition": [1.0, -.4]},
                   "ar": {"os_l": ["leg_bl_up", "leg_bl_lo"], "os_r": ["leg_br_up", "leg_br_lo"], "repartition": [1.0, -.5]}}
        simples = {"tete": "head", "queue1": "tail1", "queue2": "tail2"}
        idle += [sinus("tete.lacet", 60, 7), sinus("queue1.lacet", 60, 12), sinus("queue2.lacet", 60, 16, phase=-1)]
        walk += [sinus("av.pli_l", 32, 22), sinus("av.pli_r", 32, -22), sinus("ar.pli_l", 32, -22), sinus("ar.pli_r", 32, 22), sinus("tete.pli", 32, 4, 2), sinus("queue1.lacet", 32, 12)]
        att += [[pose(0, **{"av.pli": 0, "ar.pli": 0, "tete.pli": 0}), pose(14, **{"av.pli": 6, "ar.pli": 14, "tete.pli": -18}),
                 pose(20, interp="entree", **{"av.pli": -38, "ar.pli": 30, "tete.pli": 16}), pose(46, **{"av.pli": 0, "ar.pli": 0, "tete.pli": 0})]]
        mort += [[pose(0, **{"av.pli": 0}), pose(22, **{"av.pli": -16, "tete.pli": 10}), pose(60, **{"av.pli": -16, "tete.pli": 14})]]
    elif a in ("biped", "adult"):
        chaines = {"bras": {"os_l": ["arm_up_l", "arm_lo_l"], "os_r": ["arm_up_r", "arm_lo_r"], "repartition": [.7, .3]},
                   "jambes": {"os_l": ["leg_up_l", "leg_lo_l"], "os_r": ["leg_up_r", "leg_lo_r"], "repartition": [1.0, -.3]}}
        simples = {"tete": "head", "queue": "tail1"}
        idle += [sinus("bras.pli", 60, 5), sinus("tete.pli", 60, 3, phase=-.8), sinus("queue.lacet", 60, 10)]
        walk += [sinus("jambes.pli_l", 32, 28), sinus("jambes.pli_r", 32, -28), sinus("bras.pli_l", 32, -20), sinus("bras.pli_r", 32, 20), sinus("tete.pli", 32, 3, 2), sinus("queue.lacet", 32, 14)]
        # coup du bras droit : arme en arriere et en l'air puis abattu vers l'avant
        att += [[pose(0, lacet=0, **{"bras.pli_r": 0, "bras.ecart_r": 0, "bras.pli_l": 0, "tete.pli": 0}),
                 pose(14, lacet=-22, **{"bras.pli_r": 55, "bras.ecart_r": -40, "bras.pli_l": -20, "tete.pli": -10}),
                 pose(20, lacet=20, interp="entree", **{"bras.pli_r": -85, "bras.ecart_r": -8, "bras.pli_l": 22, "tete.pli": 12}),
                 pose(30, lacet=16, **{"bras.pli_r": -70}), pose(46, lacet=0, **{"bras.pli_r": 0, "bras.ecart_r": 0, "bras.pli_l": 0, "tete.pli": 0})]]
        hit += [[pose(0, **{"bras.ecart": 0}), pose(3, **{"bras.ecart": -28}), pose(20, **{"bras.ecart": 0})]]
        # chute en arriere plutot que sur le flanc
        mort = [[pose(0, **zero), pose(8, haut=.14 * H, avant=-.18 * H, tangage=-18, interp="sortie"),
                 pose(24, haut=0, avant=-.4 * H, tangage=-84, interp="entree"), pose(30, haut=.04 * H, tangage=-78),
                 pose(36, haut=0, tangage=-86, interp="entree"), pose(60, haut=0, avant=-.4 * H, tangage=-86)],
                [pose(0, **{"bras.ecart": 0, "jambes.pli": 0}), pose(24, **{"bras.ecart": -45, "jambes.pli": -22}), pose(60, **{"bras.ecart": -55, "jambes.pli": -12})]]
    elif a in ("multi", "spider4"):
        noms = ["leg1", "leg2", "leg3"] if a == "multi" else ["leg1", "leg2"]
        chaines = {n: {"os_l": [n + "_l"], "os_r": [n + "_r"], "repartition": [1.0]} for n in noms}
        if a == "multi":
            simples = {"queue1": "tail1", "queue2": "tail2"}
            idle += [sinus("queue1.pli", 60, 6), sinus("queue2.pli", 60, 9, phase=-1)]
        for k, n in enumerate(noms):
            p = 1 if k % 2 == 0 else -1
            walk += [sinus(n + ".pli_l", 24, 17 * p), sinus(n + ".pli_r", 24, -17 * p), sinus(n + ".ecart_l", 24, 7 * p, phase=1.57), sinus(n + ".ecart_r", 24, -7 * p, phase=1.57)]
        walk[1] = sinus("roulis", 24, 2); walk[0] = sinus("haut", 24, .015 * H, 2, base=.015 * H)
        att += [[pose(0, **{"queue1.pli": 0, "queue2.pli": 0, "leg1.pli": 0, "leg1.ecart": 0}),
                 pose(14, **{"queue1.pli": -18, "queue2.pli": -24, "leg1.pli": 16, "leg1.ecart": -20}),
                 pose(20, interp="entree", **{"queue1.pli": 28, "queue2.pli": 42, "leg1.pli": -30, "leg1.ecart": 6}),
                 pose(46, **{"queue1.pli": 0, "queue2.pli": 0, "leg1.pli": 0, "leg1.ecart": 0})]]
        mort += [[pose(0, **{f"{n}.ecart": 0 for n in noms}), pose(22, **{f"{n}.ecart": -20 for n in noms}), pose(60, **{f"{n}.ecart": 24 for n in noms})]]
    elif a == "blob":
        simples = {"haut_": "top"}
        vol = .35 * H if N == "DroneBraise" else 0.0
        if vol:
            idle = [sinus("haut", 60, .08 * H, base=vol), sinus("roulis", 60, 5)]
            walk = [sinus("haut", 32, .06 * H, base=vol), pose(0, tangage=14), pose(32, tangage=14)]
            walk = [walk[0], [pose(0, tangage=14), pose(32, tangage=14)]]
            for l in att + hit:
                for k in l: k["haut"] = k.get("haut", 0) + vol
            mort = [[pose(0, haut=vol, roulis=0, tangage=0), pose(10, haut=vol + .2 * H, roulis=-25, interp="sortie"),
                     pose(26, haut=0, roulis=150, tangage=40, interp="entree"), pose(32, haut=.12 * H, roulis=170), pose(40, haut=0, roulis=180, interp="entree"), pose(60, haut=0, roulis=180, tangage=40)]]
        else:
            idle = [sinus("ecrasement", 60, .06, 2, base=1.0), sinus("haut_.lacet", 60, 8)]
            walk = [[pose(0, haut=0, ecrasement=.82), pose(6, haut=.12 * H, ecrasement=1.14, interp="sortie"), pose(14, haut=.3 * H, ecrasement=1.04),
                     pose(22, haut=0, ecrasement=1.1, interp="entree"), pose(26, ecrasement=.78), pose(32, haut=0, ecrasement=.82)]]
            att += [[pose(0, **{"haut_.pli": 0}), pose(14, **{"haut_.pli": -20}), pose(20, **{"haut_.pli": 30}), pose(46, **{"haut_.pli": 0})]]
            # explosion : gonfle puis s'affaisse
            mort = [[pose(0, **zero), pose(6, ecrasement=.8), pose(18, haut=.15 * H, ecrasement=1.35, interp="sortie"),
                     pose(24, haut=0, ecrasement=.3, interp="entree"), pose(60, haut=0, ecrasement=.25)]]
    elif a == "worm":
        S = ["seg1", "seg2", "seg3", "head"]
        simples = {s: s for s in S}
        idle += [sinus("head.pli", 60, 7), sinus("seg3.lacet", 60, 8), sinus("seg2.lacet", 60, 9, phase=1.5)]
        walk = [sinus("ecrasement", 32, .06, 2, base=1.0), sinus("seg1.lacet", 32, 12), sinus("seg2.lacet", 32, 16, phase=-1.2), sinus("seg3.lacet", 32, -10), sinus("head.lacet", 32, -7, phase=1)]
        att += [[pose(0, **{"seg3.pli": 0, "head.pli": 0}), pose(14, **{"seg3.pli": -24, "head.pli": -20}),
                 pose(20, interp="entree", **{"seg3.pli": 36, "head.pli": 30}), pose(46, **{"seg3.pli": 0, "head.pli": 0})]]
        mort += [[pose(0, **{"seg3.pli": 0, "head.pli": 0}), pose(22, **{"seg3.pli": 30, "head.pli": 20}), pose(60, **{"seg3.pli": 46, "head.pli": 24})]]
    L = [clip(A("Idle"), 60, fusion(*idle), boucle=True),
         clip(A("Walk"), 24 if a in ("multi", "spider4") else 32, fusion(*walk), boucle=True),
         clip(A("Attack"), 46, fusion(*att), evenements={"impact": 20}),
         clip(A("Hit"), 20, fusion(*hit)),
         clip(A("Death"), 60, fusion(*mort))]
    # amplitude des membres reduite la ou le controle signalait un etirement
    f = {"Braisillon": .4, "Faucharde": .4, "Dardecendre": .55, "PiafPillard": .55, "Grondver": .55, "Artificier": .7}.get(N, 1.0)
    for c in L:
        for k in c["cles"]:
            for ch in k:
                if "." in ch and f < 1: k[ch] = round(k[ch] * f, 3)
    if N == "DroneBraise":
        for c in L[:4]: c["sol"] = False
    return {"armature": "Armature_" + N, "mesh": "SK_" + N, "fps": 30, "sol": True, "corps": "body", "masse": "body_squash",
            "chaines": chaines, "simples": simples, "suivis_simples": suivis, "clips": L}


specs = os.path.join(HERE, "..", "specs")
for N, a in ARCH.items():
    S = os.path.join(ROOT, "Art", "Source", N); os.makedirs(S, exist_ok=True)
    H = json.load(open(os.path.join(specs, f"c2_{N}.json")))["height_m"]
    open(os.path.join(S, "t11_02_rig.py"), "w").write(
        f'NAME, ARCH = "{N}", "{a}"\nexec(open(r"{os.path.join(HERE, "c2_rig.py")}", encoding="utf-8").read())\n')
    json.dump(clips(N, a, H), open(os.path.join(S, f"anims_{N.lower()}.json"), "w"), indent=1)
print(len(ARCH), "creatures")

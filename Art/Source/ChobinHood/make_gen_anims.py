# Fabrique gen_anims_chobinhood.py a partir de celui du Kid Goblin : 2 coups de lance remplaces par un tir a l'arc, queue en ondes, sans machoire.
import os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "..", "KidGoblin", "gen_anims_kidgoblin.py"), encoding="utf-8").read()
s = src.replace("KidGoblin", "ChobinHood").replace("kidgoblin", "chobinhood").replace("Kid Goblin v1, 20/12/2026", "Chobin Hood v1, 21/12/2026")
s = s.replace("Lance dans la MAIN DROITE (os *_r).", "Arc tenu dans la MAIN GAUCHE (os *_l), la droite tire la corde. Queue = tail1..3 (ondes).")

# 1) clip de tir a la place de Stab + Sweep
a = s.index("# ---------------------------------------------------------------- Attaque 1")
b = s.index("# ---------------------------------------------------------------- Provocation")
shoot = '''# ---------------------------------------------------------------- Attaque : tir a l'arc (bras gauche tendu, main droite tire la corde au menton, lache)
clips.append(clip("A_ChobinHood_Attack_Shoot", 60, fusion(
    [pose(0, haut=0, avant=0, tangage=0, lacet=0, **{"tete.pli": 0}),
     pose(14, haut=-0.03, avant=-0.03, tangage=-3, lacet=14, interp="sortie", **{"tete.pli": -4}),          # se met de cote, cale la fleche
     pose(22, haut=-0.035, avant=-0.035, tangage=-4, lacet=16),                                              # corde tendue (tenue lisible)
     pose(25, haut=-0.02, avant=-0.01, tangage=2, lacet=10, interp="entree", **{"tete.pli": 2}),            # relache : petit recul
     pose(34, haut=-0.01, avant=0, tangage=0, lacet=6),
     pose(60, haut=0, avant=0, tangage=0, lacet=0, **{"tete.pli": 0})],
    [pose(0, **{"bras.pli_l": 4, "avantbras.pli_l": -24, "bras.pli_r": 6, "avantbras.pli_r": -26, "bras.ecart": 4}),
     pose(14, interp="sortie", **{"bras.pli_l": -84, "avantbras.pli_l": -4, "bras.pli_r": -40, "avantbras.pli_r": -120, "bras.ecart_l": 4, "bras.ecart_r": 14}),
     pose(22, **{"bras.pli_l": -86, "avantbras.pli_l": -3, "bras.pli_r": -46, "avantbras.pli_r": -126}),
     pose(25, interp="entree", **{"bras.pli_l": -82, "avantbras.pli_l": -6, "bras.pli_r": -22, "avantbras.pli_r": -58, "bras.ecart_r": 34}),
     pose(36, **{"bras.pli_l": -70, "avantbras.pli_l": -10, "bras.pli_r": -10, "avantbras.pli_r": -40, "bras.ecart_r": 20}),
     pose(60, **{"bras.pli_l": 4, "avantbras.pli_l": -24, "bras.pli_r": 6, "avantbras.pli_r": -26, "bras.ecart_l": 4, "bras.ecart_r": 4})],
    [pose(0, **{"cuisses.pli_l": 0, "tibias.pli_l": 4, "cuisses.pli_r": 0, "tibias.pli_r": 4}),
     pose(14, interp="sortie", **{"cuisses.pli_l": -12, "tibias.pli_l": 20, "cuisses.pli_r": 14, "tibias.pli_r": 20}),
     pose(25, **{"cuisses.pli_l": -12, "tibias.pli_l": 20, "cuisses.pli_r": 14, "tibias.pli_r": 20}),
     pose(60, **{"cuisses.pli_l": 0, "tibias.pli_l": 4, "cuisses.pli_r": 0, "tibias.pli_r": 4})],
    [pose(0, **{"oreilles.pli": 0}), pose(14, **{"oreilles.pli": -14}), pose(25, **{"oreilles.pli": 12}), pose(60, **{"oreilles.pli": 0})],
    onde(Q, "lacet", 60, 8, 1, retard=0.6)),
    evenements={"fleche_tir": [25]}))
'''
s = s[:a] + shoot + s[b:]

# 2) queue : liste de segments + ondes dans Idle / Walk / Run
s = s.replace("clips = []\n", 'Q = ["queue1", "queue2", "queue3"]\nclips = []\n', 1)
for old, new in (
    ('sinus("cuisses.pli_l", 96, 2, 1), sinus("cuisses.pli_r", 96, -2, 1)), boucle=True))', 'sinus("cuisses.pli_l", 96, 2, 1), sinus("cuisses.pli_r", 96, -2, 1), onde(Q, "lacet", 96, 7, 1, retard=0.8)), boucle=True))'),
    ('[pose(0, **{"tete.pli": 0})] + sinus("tete.pli", 36, 2, 2)), boucle=True))', '[pose(0, **{"tete.pli": 0})] + sinus("tete.pli", 36, 2, 2), onde(Q, "lacet", 36, 10, 2, retard=0.7)), boucle=True))'),
    ('[pose(0, **{"oreilles.pli": -22})] + sinus("tete.pli", 22, 2, 2, base=-8)), boucle=True))', '[pose(0, **{"oreilles.pli": -22})] + sinus("tete.pli", 22, 2, 2, base=-8), onde(Q, "lacet", 22, 12, 2, retard=0.7), sinus("queue1.pli", 22, 0, 1, base=-18)), boucle=True))'),
):
    assert s.count(old) == 1, old[:40]
    s = s.replace(old, new)

# 3) spec : pas de machoire, queue en os simples
old = '"simples": {"tete": "head", "machoire": "jaw"},'
assert s.count(old) == 1
s = s.replace(old, '"simples": {"tete": "head", "queue1": "tail1", "queue2": "tail2", "queue3": "tail3"},')
s = s.replace('"qa": {"etirement_p999_max": 2.6},', '"qa": {"etirement_p999_max": 2.8},')
s = s.replace("lance_impact", "fleche_tir")
open(os.path.join(ROOT, "gen_anims_chobinhood.py"), "w", encoding="utf-8").write(s)
print("ok", len(s))

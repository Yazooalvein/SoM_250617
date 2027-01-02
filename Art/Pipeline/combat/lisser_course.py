"""Regularise les images cles de la course : ne garde que la moyenne et les premieres oscillations d'une foulee.
Lit retouches_course_epee_v1.json (les poses de Nico, jamais modifiees) et ecrit retouches_course_epee.json."""
import json
import math
import pathlib
import shutil

ici = pathlib.Path(__file__).parent
brut, sortie = ici / "retouches_course_epee_v1.json", ici / "retouches_course_epee.json"
if not brut.exists():
    shutil.copy(sortie, brut)
data = json.loads(brut.read_text(encoding="utf-8"))
cles = data["course"]
N = len(cles)
# bras de l'epee : un aller-retour par foulee ; bras libre : un detail de plus
HARMONIQUES = {"rh": 1, "re": 1, "lame": 1, "lh": 2, "le": 2}


def lisse(v, h):
    out = [sum(v) / N] * N
    for k in range(1, h + 1):
        a = 2 / N * sum(x * math.cos(2 * math.pi * k * i / N) for i, x in enumerate(v))
        b = 2 / N * sum(x * math.sin(2 * math.pi * k * i / N) for i, x in enumerate(v))
        out = [o + a * math.cos(2 * math.pi * k * i / N) + b * math.sin(2 * math.pi * k * i / N)
               for i, o in enumerate(out)]
    return out


for canal, h in HARMONIQUES.items():
    for j in range(3):
        for i, x in enumerate(lisse([c[canal][j] for c in cles], h)):
            cles[i][canal][j] = x
for c in cles:
    n = math.sqrt(sum(x * x for x in c["lame"]))
    c["lame"] = [x / n for x in c["lame"]]
sortie.write_text(json.dumps(data), encoding="utf-8")

avant = json.loads(brut.read_text(encoding="utf-8"))["course"]
for nom, j in (("avant-arriere", 1), ("droite-gauche", 0), ("haut-bas", 2)):
    for titre, k in (("avant", avant), ("apres", cles)):
        v = [c["rh"][j] for c in k]
        pas = [v[(i + 1) % N] - v[i] for i in range(N)]
        demi_tours = sum(1 for i in range(N) if pas[i] * pas[i - 1] < 0)
        print("main %-14s %s : amplitude %4.1f cm, changements de sens %d" % (nom, titre, max(v) - min(v), demi_tours))

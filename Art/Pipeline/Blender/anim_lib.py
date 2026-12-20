# Pipeline art SoM -- aides pour ecrire un gen_anims_<mob>.py (clips au format anim_build.py)
# Usage dans un generateur : sys.path.insert(0, <Art/Pipeline/Blender>) ; from anim_lib import *
import json, math, os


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


def sinus(canal, n, amp, tours=1, phase=0.0, base=0.0, pas_par_tour=4):
    """Cles d'un canal en sinus sur n frames (boucle : derniere cle = premiere)."""
    N = pas_par_tour * tours
    return [{"f": round(i * n / N), canal: round(base + amp * math.sin(2 * math.pi * i / pas_par_tour + phase), 3)} for i in range(N + 1)]


def clip(nom, frames, cles, boucle=False, evenements=None, **kw):
    c = {"nom": nom, "frames": frames, "cles": cles}
    if boucle: c["boucle"] = True
    if evenements: c["evenements"] = evenements
    c.update(kw)
    return c


def ecrire(spec, fichier):
    json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(fichier)), spec["_fichier"]), "w", encoding="utf-8"), indent=1)
    print("ok", [(c["nom"], len(c["cles"])) for c in spec["clips"]])


def onde(noms, canal, n, amp, tours=1, retard=0.7, gain=1.4, base=0.0, pas_par_tour=8):
    """Onde le long d'une chaine d'os simples (queue, crete) : chaque segment suit le precedent avec un retard de phase (rad) et plus d'amplitude.
    noms = ['queue1','queue2','queue3'] -> canaux 'queue1.lacet' ... Boucle parfaite si n est la periode de `tours` tours."""
    out = []
    for k, nm in enumerate(noms):
        out.append(sinus(f"{nm}.{canal}", n, amp * (gain ** k), tours, phase=-retard * k, base=base, pas_par_tour=pas_par_tour))
    return fusion(*out)


def pose(f, **canaux):
    """Une cle : pose(12, haut=0.1, **{'tete.pli': -20})."""
    d = {"f": f}; d.update(canaux); return d


def tenir(cles, f0, f1, *canaux):
    """Repete les valeurs des canaux de la cle f0 a la frame f1 (tenue de pose)."""
    k0 = next(k for k in cles if k["f"] == f0)
    return cles + [dict({"f": f1}, **{c: k0[c] for c in canaux if c in k0})]

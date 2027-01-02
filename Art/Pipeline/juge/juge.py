"""Juge de fidelite : planches contre rendus, vue par vue, zone par zone.

python juge.py zones.json dossier_sortie nom=prefixe_rendu [nom=prefixe_rendu ...]
Mesures : recouvrement de silhouette, repartition des couleurs, densite de details.
"""
import json, os, sys

import cv2
import numpy as np

HAUT = 1000  # hauteur commune du personnage, en pixels
TOILE = (1160, 1160)  # h, l
COULEURS = ('blanc', 'gris', 'noir', 'rouge', 'brun', 'dore', 'autre')


def plus_grands(m, part=0.02):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return m
    gros = st[1:, cv2.CC_STAT_AREA].max()
    return np.isin(lab, [i for i in range(1, n) if st[i, 4] >= part * gros]).astype(np.uint8)


def masque_planche(bgr, marge_x):
    """Detourage GrabCut, amorce par l'ecart au fond (estime ligne par ligne sur les marges)."""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    h, w = bgr.shape[:2]
    a_, b_ = int(w * marge_x[0]), int(w * marge_x[1])
    marge = np.concatenate([lab[:, a_:b_], lab[:, w - b_:w - a_]], 1)
    fond = np.median(marge, axis=1)[:, None, :]
    ecart = np.linalg.norm(lab - fond, axis=2)
    gc = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    gc[ecart > 14] = cv2.GC_PR_FGD
    gc[ecart > 45] = cv2.GC_FGD
    gc[ecart < 5] = cv2.GC_BGD
    bord = int(w * .06) if marge_x[0] > .05 else int(w * marge_x[0])
    gc[:, :bord] = gc[:, -bord:] = cv2.GC_BGD
    gc[:int(h * .03)] = gc[-int(h * .045):] = cv2.GC_BGD
    cv2.grabCut(bgr, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = np.isin(gc, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    return plus_grands(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))


def cadrer(bgr, m):
    """Meme hauteur de personnage et meme axe pour la planche et les rendus."""
    ys, xs = np.nonzero(m)
    s = HAUT / (ys.max() - ys.min() + 1)
    cx = np.median(xs[ys > ys.min() + .55 * (ys.max() - ys.min())])  # axe des jambes, pas des mains
    M = np.float32([[s, 0, TOILE[1] / 2 - cx * s], [0, s, 80 - ys.min() * s]])
    im = cv2.warpAffine(bgr, M, TOILE[::-1], flags=cv2.INTER_AREA, borderValue=(190, 190, 190))
    mm = cv2.warpAffine(m, M, TOILE[::-1], flags=cv2.INTER_NEAREST)
    return im, mm, M


def palette(bgr, m):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[m > 0].astype(np.float32)
    if not len(hsv):
        return np.zeros(len(COULEURS))
    h, s, v = hsv[:, 0], hsv[:, 1] / 255, hsv[:, 2] / 255
    noir = v < .22
    blanc = ~noir & (s < .22) & (v >= .62)
    gris = ~noir & (s < .22) & (v < .62)
    reste = ~(noir | blanc | gris)
    rouge = reste & ((h <= 6) | (h >= 168)) & (s > .45)
    dore = reste & ~rouge & (h >= 13) & (h <= 35) & (v > .55) & (s > .3)
    brun = reste & ~rouge & ~dore & (h <= 30)
    autre = reste & ~(rouge | dore | brun)
    return np.array([x.mean() for x in (blanc, gris, noir, rouge, brun, dore, autre)])


def teintes(bgr, m):
    """Histogramme Lab lisse : un brun tres sombre reste voisin d'un noir, sans seuil net."""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[m > 0].astype(np.float32)
    if not len(lab):
        return np.zeros((6, 12, 12))
    h, _ = np.histogramdd(lab, bins=(6, 12, 12), range=((0, 256), (98, 170), (98, 170)))
    for axe in range(3):
        h = (2 * h + np.roll(h, 1, axe) + np.roll(h, -1, axe)) / 4
    return h / h.sum()


def traits(bgr):
    """Carte des contours apres egalisation locale, pour que les pieces sombres comptent."""
    g = cv2.createCLAHE(2.5, (24, 24)).apply(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)).astype(np.float32)
    mag = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    return cv2.GaussianBlur(np.minimum(mag, 300), (0, 0), 3)


def formes(tr, tm, boites_, jeu=16):
    """Les traits de la planche se retrouvent-ils dans le rendu, a un petit decalage pres ?"""
    total, poids = 0.0, 0
    for (x0, y0), (x1, y1) in boites_:
        x0, y0 = max(x0, jeu), max(y0, jeu)
        x1, y1 = min(x1, TOILE[1] - jeu), min(y1, TOILE[0] - jeu)
        c = cv2.matchTemplate(tm[y0 - jeu:y1 + jeu, x0 - jeu:x1 + jeu], tr[y0:y1, x0:x1], cv2.TM_CCOEFF_NORMED)
        n = (x1 - x0) * (y1 - y0)
        total += max(float(c.max()), 0) * n
        poids += n
    return round(total / poids * 100)


def juger(vue, cfg, racine, rendus, sortie):
    src = cv2.imread(os.path.join(racine, cfg['planche']))
    ref, mref, M = cadrer(src, masque_planche(src, cfg['marge']))
    boites = {n: [(cv2.transform(np.float32([[[x0, y0], [x1, y1]]]), M)[0]).astype(int) for x0, y0, x1, y1 in bs]
              for n, bs in cfg['zones'].items()}
    tr = traits(ref)
    res_vue, colonnes = {}, [ref.copy()]
    for nom, prefixe in rendus:
        rgba = cv2.imread('%s_%s.png' % (prefixe, vue), cv2.IMREAD_UNCHANGED)
        a = (rgba[:, :, 3] > 127).astype(np.uint8)
        bgr = rgba[:, :, :3].copy()
        bgr[a == 0] = 190
        im, m, _ = cadrer(bgr, a)
        tm = traits(im)
        res = {}
        for z, bs in boites.items():
            zone = np.zeros(TOILE, np.uint8)
            for (x0, y0), (x1, y1) in bs:
                zone[y0:y1, x0:x1] = 1
            r, t = mref & zone, m & zone
            res[z] = dict(silhouette=round(float((r & t).sum() / max((r | t).sum(), 1)) * 100),
                          couleurs=round(float(np.minimum(teintes(ref, r), teintes(im, t)).sum()) * 100),
                          formes=formes(tr, tm, bs))
        res_vue[nom] = res
        v = im.copy()
        for z, bs in boites.items():
            for (x0, y0), (x1, y1) in bs:
                cv2.rectangle(v, (x0, y0), (x1, y1), (60, 170, 60), 2)
            (x0, y0), _ = bs[0]
            s = res[z]
            cv2.putText(v, '%s S%d C%d F%d' % (z, s['silhouette'], s['couleurs'], s['formes']),
                        (max(x0 - 60, 2), max(y0 - 5, 14)), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(v, nom, (20, 40), 0, 1.1, (0, 0, 0), 2)
        colonnes.append(v)
    cv2.putText(colonnes[0], 'planche ' + vue, (20, 40), 0, 1.1, (0, 0, 0), 2)
    cv2.imwrite(os.path.join(sortie, 'juge_%s.png' % vue), np.hstack(colonnes))
    return res_vue


def main():
    cfg_f, sortie = sys.argv[1:3]
    os.makedirs(sortie, exist_ok=True)
    cfg = json.load(open(cfg_f, encoding='utf-8'))
    racine = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(cfg_f)), cfg['racine']))
    rendus = [a.split('=', 1) for a in sys.argv[3:]]
    tout = {vue: juger(vue, v, racine, rendus, sortie) for vue, v in cfg['vues'].items()}
    json.dump(tout, open(os.path.join(sortie, 'juge.json'), 'w', encoding='utf-8'), indent=1)
    noms = [n for n, _ in rendus]
    print('vue / zone'.ljust(20) + ''.join(n.ljust(22) for n in noms) + '(S silhouette, C couleurs, F formes)')
    total = {n: [] for n in noms}
    for vue, r in tout.items():
        for z in r[noms[0]]:
            for n in noms:
                total[n].append([r[n][z][k] for k in ('silhouette', 'couleurs', 'formes')])
            print((vue + ' ' + z).ljust(20) + ''.join(('S%(silhouette)3d C%(couleurs)3d F%(formes)3d' % r[n][z]).ljust(22) for n in noms))
    print('MOYENNE'.ljust(20) + ''.join(('S%3d C%3d F%3d' % tuple(np.mean(total[n], 0))).ljust(22) for n in noms))


if __name__ == '__main__':
    main()

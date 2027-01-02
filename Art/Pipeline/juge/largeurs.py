# Juge des largeurs : planche / rendu, hauteur par hauteur (z en metres). python largeurs.py prefixe_rendu [sortie.json]
import cv2, json, numpy as np, os, sys
import juge as J

H = 1.815                                     # hauteur du heros en metres = 1000 px de toile
ICI = os.path.dirname(os.path.abspath(__file__))
ZS = [round(float(z), 2) for z in np.arange(0.30, 1.43, 0.04)]


def segments(mask, y, vue, jambes):
    xs = np.nonzero(mask[y])[0]
    if not len(xs):
        return 0.0
    runs = [r for r in np.split(xs, np.nonzero(np.diff(xs) > 3)[0] + 1) if len(r) > 12]
    if not runs:
        return 0.0
    cx = mask.shape[1] // 2
    if vue in ('face', 'dos'):
        runs = sorted(runs, key=lambda r: abs(r.mean() - cx))
        return float(np.mean([len(r) for r in runs[:2]])) if jambes else float(len(runs[0]))
    return float(max(len(r) for r in runs))


def rapports(prefixe):
    cfg = json.load(open(os.path.join(ICI, 'zones_hero.json'), encoding='utf-8'))
    brut = {}
    for vue in ('face', 'dos', 'p090', 'p270'):
        c = cfg['vues'][vue]
        src = cv2.imread(os.path.join(ICI, '../../Source/Hero/fiche', c['planche']))
        _, mr, _ = J.cadrer(src, J.masque_planche(src, c['marge']))
        rgba = cv2.imread('%s_%s.png' % (prefixe, vue), cv2.IMREAD_UNCHANGED)
        _, m, _ = J.cadrer(rgba[:, :, :3].copy(), (rgba[:, :, 3] > 127).astype(np.uint8))
        bas = np.nonzero(mr.any(1))[0].max()
        for z in ZS:
            y = int(bas - z / H * 1000)
            p, q = (np.median([segments(k, y + d, vue, z < 0.88) for d in range(-7, 8)]) for k in (mr, m))
            if p > 0 and q > 0 and 0.6 < p / q < 1.6:
                brut[(vue, z)] = p / q
    res = {}
    for nom, vues in (('x', ('face', 'dos')), ('y', ('p090', 'p270'))):
        vals = [np.mean([brut[(v, z)] for v in vues if (v, z) in brut] or [1.0]) for z in ZS]
        if nom == 'x':                        # au-dessus des aisselles les bras faussent la face
            lim = vals[ZS.index(1.26)]
            vals = [lim + (0.93 - lim) * min((z - 1.26) / 0.1, 1) if z > 1.26 else v for z, v in zip(ZS, vals)]
        res[nom] = [float(v) for v in np.convolve(np.pad(vals, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid')]
    return res


def ecart(r):
    return round(float(np.mean([abs(1 / v - 1) for a in 'xy' for v in r[a]])) * 100, 1)


if __name__ == '__main__':
    r = rapports(sys.argv[1])
    print('ECART LARGEUR moyen %s %%' % ecart(r))
    for z, x, y in zip(ZS, r['x'], r['y']):
        print('z %.2f  largeur a appliquer x%.2f  profondeur x%.2f' % (z, x, y))
    if len(sys.argv) > 2:
        json.dump(dict(z=ZS, **r), open(sys.argv[2], 'w'))

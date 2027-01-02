# Boucle : ajuster -> rendre -> mesurer -> corriger (repart toujours de l'original).
import json, os, subprocess, sys, shutil
import largeurs as L

B = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
ORIG = 'C:/AI/Blender/Hero_corps/v2/Hero_tenue.blend'
V3 = 'C:/AI/Blender/Hero_corps/v3'
ICI = os.path.dirname(os.path.abspath(__file__))

cumul = L.rapports(V3 + '/r_avant')
print('tour 0 ecart', L.ecart(cumul))
meilleur = (L.ecart(cumul), 0)
for tour in range(1, 5):
    d = '%s/tour%d' % (V3, tour); os.makedirs(d, exist_ok=True)
    json.dump(dict(z=L.ZS, **cumul), open(d + '/rapports.json', 'w'))
    p = subprocess.run([B, '-b', ORIG, '-P', ICI + '/../Blender/fiche_ajuste.py', '--', d + '/rapports.json', d], capture_output=True, text=True, errors='replace')
    if 'AJUSTE' not in p.stdout:
        print(p.stdout[-2000:], p.stderr[-2000:]); sys.exit(1)
    reste = L.rapports(d + '/r')
    e = L.ecart(reste)
    print('tour', tour, 'ecart', e)
    if e < meilleur[0]:
        meilleur = (e, tour)
    cumul = {a: [c * (1 + 0.7 * (v - 1)) for c, v in zip(cumul[a], reste[a])] for a in 'xy'}
print('MEILLEUR tour %d ecart %s' % (meilleur[1], meilleur[0]))
shutil.copy('%s/tour%d/Hero_ajuste.blend' % (V3, meilleur[1]), V3 + '/Hero_ajuste.blend')

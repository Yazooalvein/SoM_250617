# Juge des deformations : aretes dont l'etirement s'ecarte de celui du voisinage (piece tordue ou ecrasee).
# blender -b original.blend -P juge_deformation.py -- modifie.blend
import bpy, sys
import numpy as np
autre = sys.argv[sys.argv.index('--') + 1]
ZONES = (('ceinture_accessoires', 'Tenue', 0.76, 1.12), ('cuisses', 'Tenue', 0.55, 0.76), ('bottes', 'Tenue', 0.0, 0.55), ('veste', 'Veste', 1.0, 1.7))


def lire(n):
    me = bpy.data.objects[n].data
    co = np.array([v.co[:] for v in me.vertices]); e = np.array([x.vertices[:] for x in me.edges])
    return co, e


ref = {n: lire(n) for n in ('Tenue', 'Veste')}
bpy.ops.wm.open_mainfile(filepath=autre)
for nom, n, z0, z1 in ZONES:
    (a, e), (b, e2) = ref[n], lire(n)
    if len(a) != len(b):
        print('DEF %-22s topologie changee' % nom); continue
    la = np.linalg.norm(a[e[:, 0]] - a[e[:, 1]], axis=1); lb = np.linalg.norm(b[e[:, 0]] - b[e[:, 1]], axis=1)
    m = (a[e[:, 0], 2] > z0) & (a[e[:, 0], 2] < z1) & (np.abs(a[e[:, 0], 0]) < 0.30) & (la > 1e-4)
    r = lb[m] / la[m]
    print('DEF %-22s aretes tordues (>6%%) %5.1f %%' % (nom, (np.abs(r / np.median(r) - 1) > 0.06).mean() * 100))

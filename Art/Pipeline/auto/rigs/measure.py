# Mesure les tranches en Z du low (pour placer les os d'un rig). Usage : run_in_blender.py --blend X.blend measure.py -- <nom_objet> [pas_m]
import bpy, json, sys
a = sys.argv[sys.argv.index("--") + 1:]; ob = bpy.data.objects[a[0]]; step = float(a[1]) if len(a) > 1 else 0.05
mw = ob.matrix_world; vs = [mw @ v.co for v in ob.data.vertices]
zmax = max(v.z for v in vs); rows = []
z = 0.0
while z < zmax:
    s = [v for v in vs if z <= v.z < z + step]
    if s:
        xs = sorted(v.x for v in s); ys = sorted(v.y for v in s)
        rows.append("z%.2f n%d x[%.2f %.2f] y[%.2f %.2f] cx%.2f" % (z, len(s), xs[0], xs[-1], ys[0], ys[-1], (xs[0] + xs[-1]) / 2))
    z += step
print("@@JSON@@" + json.dumps({"rows": rows}))

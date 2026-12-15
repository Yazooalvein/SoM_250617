# T10 etape 8 -- mise a l'echelle finale de Lapyn (low + high ensemble, origine au sol au centre conservee)
#   Hauteur visee choisie par Nico (fourchette 1,5x a 2x de 0,6 m : 0,9 a 1,2 m, oreilles comprises).
#   Le high est mis a l'echelle aussi pour pouvoir rebaker sans decalage.
# Usage : run_in_blender.py --blend SK_Lapyn_T10_10_final.blend t10_08_echelle.py -- <blend_sortie> <hauteur_m>
import bpy, json, sys
from mathutils import Matrix

out, hauteur = sys.argv[sys.argv.index("--") + 1:][:2]
hauteur = float(hauteur)
lo = bpy.data.objects["SK_Lapyn"]
zs = [v.co.z for v in lo.data.vertices]
k = hauteur / (max(zs) - min(zs))
for nom in ("SK_Lapyn", "SK_Lapyn_high"):
    ob = bpy.data.objects[nom]
    ob.data.transform(Matrix.Scale(k, 4))      # origine (0,0,0) = sol au centre : rien d'autre ne bouge
    ob.data.update()
co = [v.co for v in lo.data.vertices]
dims = [round(max(c[i] for c in co) - min(c[i] for c in co), 3) for i in range(3)]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "facteur": round(k, 4), "dimensions_m": dims,
                               "min_z": round(min(c.z for c in co), 4)}))

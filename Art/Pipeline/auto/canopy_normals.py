# Feuillage en eclats (TRELLIS) : normales radiales depuis le centre de la couronne, pour un eclairage doux et sans dessous noir.
# Les sommets sous `z_min` (tronc, base) gardent leur normale. Usage : run_in_blender.py --blend X_T05_final.blend canopy_normals.py -- <objet> <blend_sortie> [z_min_rel=0.42] [melange_haut=0.25]
import bpy, json, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
ob = bpy.data.objects[a[0]]; out = a[1]
zrel = float(a[2]) if len(a) > 2 else 0.42; up = float(a[3]) if len(a) > 3 else 0.25
me = ob.data
zs = [v.co.z for v in me.vertices]; zmin, zmax = min(zs), max(zs); zlim = zmin + zrel * (zmax - zmin)
canopy = [v for v in me.vertices if v.co.z >= zlim]
c = sum((v.co for v in canopy), Vector()) / max(1, len(canopy))
normals = []
for v in me.vertices:
    if v.co.z >= zlim:
        d = v.co - c
        n = (d.normalized() * (1 - up) + Vector((0, 0, 1)) * up).normalized() if d.length > 1e-6 else Vector((0, 0, 1))
    else:
        n = v.normal.copy()
    normals.append(n)
me.normals_split_custom_set_from_vertices(normals)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "canopy_verts": len(canopy), "centre": [round(x, 3) for x in c], "z_lim": round(zlim, 3)}))

# Retire la dalle plate parasite sous CaisseBrisee_V2 puis reexporte (le blend T12 est garde en .blend1)
import bpy, bmesh
import numpy as np
n = "Prop_CaisseBrisee_V2"
bpy.ops.wm.open_mainfile(filepath=f"C:/AI/Blender/{n}/SK_{n}_T12_export.blend")
o = bpy.data.objects["SM_" + n]
P = np.array([v.co[:] for v in o.data.vertices]); z0, H = P[:, 2].min(), np.ptp(P[:, 2])
haut = P[P[:, 2] > z0 + 0.25 * H]
lo, hi = haut[:, :2].min(axis=0) - 0.01 * H, haut[:, :2].max(axis=0) + 0.01 * H
bm = bmesh.new(); bm.from_mesh(o.data)
dead = [f for f in bm.faces if (lambda c: c.z < z0 + 0.06 * H and (abs(f.normal.z) > 0.7 or c.x < lo[0] or c.x > hi[0] or c.y < lo[1] or c.y > hi[1]))(f.calc_center_median())]
bmesh.ops.delete(bm, geom=dead, context='FACES')
bm.to_mesh(o.data); bm.free(); o.data.update()
P2 = np.array([v.co[:] for v in o.data.vertices])
print("@@", len(dead), "faces retirees", np.ptp(P, axis=0).round(3), "->", np.ptp(P2, axis=0).round(3))
bpy.ops.wm.save_mainfile()

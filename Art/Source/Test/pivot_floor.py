import bpy, sys
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index("--")+1:]
name, out = args[0], args[1]
ob = bpy.data.objects[name]
me = ob.data
xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
off = Vector(((min(xs)+max(xs))/2, (min(ys)+max(ys))/2, min(zs)))
me.transform(Matrix.Translation(-off)); me.update()
ob.location = (0,0,0); ob.rotation_euler = (0,0,0); ob.scale = (1,1,1)
zs=[v.co.z for v in me.vertices]
print("BOUNDS_Z", min(zs), max(zs), "DIMS", tuple(ob.dimensions), "LOC", tuple(ob.location))
bpy.ops.wm.save_as_mainfile(filepath=out)

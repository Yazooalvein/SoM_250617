import bpy, sys
out = sys.argv[sys.argv.index("--")+1]
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0,0,0))
ob = bpy.context.active_object
ob.name = ob.data.name = "SM_TestCube"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print("DIMS", tuple(ob.dimensions), "LOC", tuple(ob.location), "SCALE", tuple(ob.scale))
bpy.ops.wm.save_as_mainfile(filepath=out)

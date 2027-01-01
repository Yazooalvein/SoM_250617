import bpy, sys, math
from mathutils import Vector
glb, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb)
ms = [o for o in sc.objects if o.type == 'MESH']
o = ms[0]; bpy.context.view_layer.objects.active = o; o.select_set(True)
print('POLYS', len(o.data.polygons))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 600
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sc.view_settings.view_transform = 'Standard'
pts = [o.matrix_world @ v.co for v in o.data.vertices]
c = sum(pts, Vector()) / len(pts); cam.ortho_scale = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)) * 1.1
def rendre(nom):
    for i, az in enumerate((0, 90, 180)):
        a = math.radians(az); d = Vector((math.sin(a), -math.cos(a), 0)); co.location = c + d * 5
        co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{out}_{nom}{i}.png'; bpy.ops.render.render(write_still=True)
rendre('a')

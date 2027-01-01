import bpy, math, sys
from mathutils import Vector
W = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects['GarconLoup_V2']; sc = bpy.context.scene
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1.6
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 800
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'TEXTURE'; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
for nom, az in (('face', 0), ('profil', 90), ('dos', 180), ('quart', 320)):
    a = math.radians(az); d = Vector((math.sin(a), -math.cos(a), 0)); co.location = Vector((0, 0, 0.725)) + d * 5
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{W}/m_{nom}.png'; bpy.ops.render.render(write_still=True)

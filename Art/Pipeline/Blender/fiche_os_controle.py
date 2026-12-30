# Images de controle : maillage transparent + os dessines (face, profil, dessus). blender -b x.blend -P ... -- dossier
import bpy, sys, math, mathutils
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; arm = bpy.data.objects['Armature']; me = bpy.data.objects['SK_Hero']
rouge = bpy.data.materials.new('os'); rouge.diffuse_color = (1, 0.1, 0.05, 1)
for b in arm.data.bones:
    if b.name == 'root': continue
    h, t = arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local
    d = t - h
    if d.length < 1e-4: continue
    r = 0.004 if any(k in b.name for k in ('thumb', 'index', 'middle', 'ring', 'pinky')) else 0.011
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r * 1.6, radius2=r * 0.4, depth=d.length, location=(h + t) / 2)
    c = bpy.context.object; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = d.to_track_quat('Z', 'Y'); c.data.materials.append(rouge); c.name = 'viz_' + b.name
gris = bpy.data.materials.new('g'); gris.diffuse_color = (0.6, 0.6, 0.6, 0.22)
me.data.materials.clear(); me.data.materials.append(gris)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 1000
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'MATERIAL'; sh.show_xray = True; sh.xray_alpha = 0.6
for nom, d, ech in (('face', (0, -1, 0), 2.0), ('profil', (1, 0, 0), 2.0), ('dessus', (0, 0, 1), 2.0)):
    d = mathutils.Vector(d); cam.ortho_scale = ech; co.location = mathutils.Vector((0, 0, 0.92)) + d * 5
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/os_{nom}.png'; bpy.ops.render.render(write_still=True)

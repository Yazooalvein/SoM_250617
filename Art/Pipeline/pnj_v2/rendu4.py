# blender -b -P rendu4.py -- modele(.glb|.blend) sortie.png [gris]
import bpy, sys, math, mathutils, os
a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]; gris = 'gris' in a[2:]; zoom = 'tete' in a[2:]
if src.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
ms = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in ms:
    e = o.evaluated_get(dg); m = e.to_mesh()
    pts += [o.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear()
lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
c = (lo + hi) / 2; t = max(hi.x - lo.x, hi.z - lo.z) * 1.08
if zoom: t = (hi.z - lo.z) * 0.3; c.z = hi.z - t * 0.55
print('BORNES', [round(x, 3) for x in lo], [round(x, 3) for x in hi], 'tris', sum(len(o.data.polygons) for o in ms))
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'FLAT' if 'plat' in a else 'STUDIO'; sh.color_type = 'SINGLE' if gris else ('VERTEX' if 'sommets' in a else 'TEXTURE'); sh.single_color = (0.6, 0.6, 0.6)
if 'sommets' in a:
    for o in ms: o.data.color_attributes.active_color = o.data.color_attributes['peint']
sh.show_cavity = gris
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.18, 0.18, 0.2)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = t
sc.render.resolution_x = sc.render.resolution_y = 700
tmp = []
for i, ang in enumerate((0, 90, 180, 35)):
    r = math.radians(ang)
    cam.location = c + mathutils.Vector((math.sin(r), -math.cos(r), 0)) * 10
    cam.rotation_euler = (math.pi / 2, 0, r)
    sc.render.filepath = f'{out}.{i}.png'; bpy.ops.render.render(write_still=True); tmp.append(sc.render.filepath)
import numpy as np
ims = []
for p in tmp:
    im = bpy.data.images.load(p); w_, h_ = im.size
    x = np.empty(w_ * h_ * 4, dtype=np.float32); im.pixels.foreach_get(x); ims.append(x.reshape(h_, w_, 4)); os.remove(p)
cat = np.concatenate(ims, axis=1)
res = bpy.data.images.new('p', cat.shape[1], cat.shape[0], alpha=True); res.pixels.foreach_set(cat.ravel())
res.filepath_raw = out; res.file_format = 'PNG'; res.save()

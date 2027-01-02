# Rendu de controle : face, sans perspective, sans eclairage, fond transparent. Ne sauve rien d'autre que l'image.
# blender -b --factory-startup -P juge_rendu.py -- modele.fbx texture_BC.png prefixe_sortie
import bpy, math, sys, mathutils

fbx, bc, sortie = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == 'MESH']
mat = bpy.data.materials.new('juge'); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(bc)
emi = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tex.outputs['Color'], emi.inputs['Color']); nt.links.new(emi.outputs['Emission'], out.inputs['Surface'])
pts = []
for o in meshes:
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.material_index = 0
    # l'atlas est la couche UV active a l'export
    if 'atlas' in o.data.uv_layers: o.data.uv_layers['atlas'].active_render = True
    pts += [o.matrix_world @ v.co for v in o.data.vertices]
lo = mathutils.Vector(map(min, zip(*pts))); hi = mathutils.Vector(map(max, zip(*pts)))
c = (lo + hi) / 2
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(hi.x - lo.x, hi.z - lo.z) * 1.06
cam.clip_end = 100000
o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); sc.camera = o
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = sc.render.resolution_y = 1400
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
# camera tournante : face, profil gauche du heros (090), dos, profil droit (270)
d = (hi.z - lo.z) * 3
for nom, ang in (('face', 0), ('p090', 90), ('dos', 180), ('p270', 270)):
    t = math.radians(ang)
    o.location = (c.x + d * math.sin(t), c.y - d * math.cos(t), c.z); o.rotation_euler = (math.pi / 2, 0, t)
    sc.render.filepath = sortie + '_' + nom + '.png'
    bpy.ops.render.render(write_still=True)
    print('JUGE rendu', sc.render.filepath)

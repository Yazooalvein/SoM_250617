# Prepare le heros "fiche" pour la chaine de squelette (t07_02) : objet SK_Hero seul, reperes exacts.
# blender -b Hero_fiche.blend -P fiche_rig_prep.py -- sortie.blend
import bpy, sys, os, json
out = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects['SK_Hero_fiche']
for x in [x for x in bpy.data.objects if x != o]: bpy.data.objects.remove(x, do_unlink=True)
o.name = 'SK_Hero'; o.data.name = 'SK_Hero'
o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
zs = [v.co.z for v in o.data.vertices]; lo, hi = min(zs), max(zs)
for v in o.data.vertices: v.co.z -= lo
menton = 1.80 * (1 - float(os.environ.get('MENTON', 0.135))) + 0.003 - lo   # cote de fiche_greffe + reglage de hauteur valide
json.dump({'menton_ratio': menton / (hi - lo), 'epaule_x': float(os.environ.get('EPAULE_X', 0.18)), 'axe_centre': True,
           **({'poignet_x': float(os.environ['POIGNET_X'])} if os.environ.get('POIGNET_X') else {}),
           **({'bras_zs': [float(v) for v in os.environ['BRAS_Z'].split(',')]} if os.environ.get('BRAS_Z') else {})},
          open(os.path.join(os.path.dirname(out), 'SK_Hero_reperes.json'), 'w'))
tex = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE')
img = bpy.data.images.load(sys.argv[sys.argv.index('--') + 2]); img.name = 'T_Hero_fiche'; _ = img.pixels[0]; img.pack(); tex.image = img
print('TEXTURE', list(img.size))
print('PREP H', round(hi - lo, 3), 'menton', round(menton, 3))
bpy.ops.wm.save_as_mainfile(filepath=out)

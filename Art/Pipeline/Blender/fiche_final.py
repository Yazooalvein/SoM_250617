# Hero_tenue.blend -> un seul maillage SK_Hero, atlas BC / ORM, allege. blender -b Hero_tenue.blend -P fiche_final.py -- sortie_dir cible_tris
import bpy, bmesh, sys, math
import numpy as np
out = sys.argv[sys.argv.index('--') + 1]; cible = int(sys.argv[sys.argv.index('--') + 2])
sc = bpy.context.scene; arm = bpy.data.objects['Armature']
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in meshes:
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': o.modifiers.remove(m)
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    if o.data.uv_layers: o.data.uv_layers[0].name = 'UVMap'
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
perso = bpy.data.objects['SK_Hero']; bpy.context.view_layer.objects.active = perso
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join(); perso.name = 'SK_Hero'; perso.data.name = 'SK_Hero'
me = perso.data
ancien = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
atlas = me.uv_layers.new(name='atlas'); me.uv_layers.active = me.uv_layers['atlas']; me.uv_layers['UVMap'].active_render = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0015); bpy.ops.object.mode_set(mode='OBJECT')
me.uv_layers.active = me.uv_layers['atlas']
sc.render.engine = 'CYCLES'
w = bpy.data.worlds.new('ao'); sc.world = w; w.light_settings.distance = 0.10
mats = [m for m in me.materials]
def noeud(nt, t): return next((n for n in nt.nodes if n.type == t), None)
def cuire(nom, mode, samples):
    im = bpy.data.images.new(nom, 2048, 2048); im.colorspace_settings.name = 'sRGB' if mode == 'BC' else 'Non-Color'
    for m in mats:
        nt = m.node_tree; bsdf = noeud(nt, 'BSDF_PRINCIPLED'); sortie = noeud(nt, 'OUTPUT_MATERIAL')
        cible_ = nt.nodes.get('cible') or nt.nodes.new('ShaderNodeTexImage'); cible_.name = 'cible'; cible_.image = im; nt.nodes.active = cible_
        e = nt.nodes.get('emi') or nt.nodes.new('ShaderNodeEmission'); e.name = 'emi'
        for l in list(e.inputs['Color'].links): nt.links.remove(l)
        if mode == 'BC':
            lien = bsdf.inputs['Base Color'].links
            if lien: nt.links.new(lien[0].from_socket, e.inputs['Color'])
            else: e.inputs['Color'].default_value = bsdf.inputs['Base Color'].default_value
        else:
            e.inputs['Color'].default_value = (1, bsdf.inputs['Roughness'].default_value if not bsdf.inputs['Roughness'].links else 0.75,
                                               bsdf.inputs['Metallic'].default_value if not bsdf.inputs['Metallic'].links else 0.0, 1)
        nt.links.new(e.outputs[0], sortie.inputs['Surface'])
    sc.cycles.samples = samples
    bpy.ops.object.bake(type='AO' if mode == 'AO' else 'EMIT', margin=6, use_clear=True)
    px = np.empty(2048 * 2048 * 4, dtype=np.float32); im.pixels.foreach_get(px); print('CUIT', mode); return px.reshape(2048, 2048, 4)
bc = cuire('c_bc', 'BC', 4); rm = cuire('c_rm', 'RM', 1); ao = cuire('c_ao', 'AO', 48)[..., 0]
def ecrire(nom, rgb, espace):
    im = bpy.data.images.new(nom, 2048, 2048); im.colorspace_settings.name = espace
    p = np.ones((2048, 2048, 4), dtype=np.float32); p[..., :3] = np.clip(rgb, 0, 1)
    im.pixels.foreach_set(p.ravel()); im.filepath_raw = out + '/' + nom + '.png'; im.file_format = 'PNG'; im.save(); return im
# tout un peu plus satine que le premier essai (juge trop mat)
img_bc = ecrire('T_Hero_Tenue_BC', bc[..., :3] * (0.72 + 0.28 * ao)[..., None], 'sRGB')
ecrire('T_Hero_Tenue_ORM', np.stack([0.35 + 0.65 * ao, rm[..., 1] * 0.93, rm[..., 2]], -1), 'Non-Color')
ecrire('T_Hero_Tenue_N', np.stack([np.full_like(ao, 0.5), np.full_like(ao, 0.5), np.ones_like(ao)], -1), 'Non-Color')
me.uv_layers.remove(me.uv_layers['UVMap']); me.uv_layers[0].name = 'UVMap'
final = bpy.data.materials.new('M_Hero'); final.use_nodes = True
t = final.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img_bc; final.node_tree.nodes.active = t
final.node_tree.links.new(t.outputs['Color'], noeud(final.node_tree, 'BSDF_PRINCIPLED').inputs['Base Color'])
me.materials.clear(); me.materials.append(final)
for p in me.polygons: p.material_index = 0
n = sum(len(p.vertices) - 2 for p in me.polygons)
md = perso.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, cible / n); bpy.ops.object.modifier_apply(modifier=md.name)
# poids : 4 influences max, normalises ; aucun sommet orphelin
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
orphelins = [v.index for v in me.vertices if not v.groups]
if orphelins: perso.vertex_groups['spine_03'].add(orphelins, 1.0, 'REPLACE')
perso.parent = arm; mo = perso.modifiers.new('Armature', 'ARMATURE'); mo.object = arm
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'orphelins', len(orphelins))
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_final.blend')

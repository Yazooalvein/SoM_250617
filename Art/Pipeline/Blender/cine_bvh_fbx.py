# BVH de Kimodo (converti avec --bvh_standard_tpose) -> FBX pour Unreal, aux axes d'os de SK_KimodoSoma.
# blender -b --factory-startup -P cine_bvh_fbx.py -- entree.bvh sortie.fbx
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:]
src, dst = args[0], args[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 30
bpy.ops.import_anim.bvh(filepath=src, axis_forward='-Z', axis_up='Y', rotate_mode='QUATERNION',
                        use_fps_scale=False, update_scene_fps=True, update_scene_duration=True)
a = bpy.context.active_object
debut, fin = (int(round(v)) for v in a.animation_data.action.frame_range)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = debut, fin
# Sur les poses couchees, Kimodo fait tourner Spine2 sur elle-meme (jusqu'a 180 degres) et Chest compense :
# la peau s'essore a la taille. On repartit la rotation entre le bassin et la poitrine, qui sont justes.
W = a.matrix_world


def repos(nom):
    return (W @ a.pose.bones[nom].bone.matrix_local).to_quaternion()


def ecart(nom):
    return (W @ a.pose.bones[nom].matrix).to_quaternion() @ repos(nom).inverted()


def orienter(nom, q):
    pb = a.pose.bones[nom]
    bpy.context.view_layer.update()
    neuf = q.to_matrix().to_4x4()
    neuf.translation = (W @ pb.matrix).translation
    pb.matrix = W.inverted() @ neuf
    bpy.context.view_layer.update()


prec = {}
for f in range(debut, fin + 1):
    sc.frame_set(f)
    bassin, poitrine = ecart('Hips'), ecart('Chest')
    q_poitrine = (W @ a.pose.bones['Chest'].matrix).to_quaternion()
    for nom, t in (('Spine1', 1 / 3), ('Spine2', 2 / 3)):
        orienter(nom, bassin.slerp(poitrine, t) @ repos(nom))
    orienter('Chest', q_poitrine)
    for nom in ('Spine1', 'Spine2', 'Chest'):
        pb = a.pose.bones[nom]
        q = pb.rotation_quaternion.copy()
        if nom in prec and q.dot(prec[nom]) < 0:        # q et -q : meme rotation, on garde le signe continu
            q.negate(); pb.rotation_quaternion = q
        prec[nom] = q
        pb.keyframe_insert('rotation_quaternion', frame=f)
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.01
bpy.ops.export_scene.fbx(filepath=dst, use_selection=False, object_types={'ARMATURE'}, add_leaf_bones=False,
                         bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False,
                         bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True,
                         bake_anim_step=1.0, bake_anim_simplify_factor=0.0, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_ALL', global_scale=1.0)
print('FBX', dst, debut, fin)

# 1) blender -b loup_m2m.blend -P vers_export.py -- lire cles.json
# 2) blender -b C:/AI/Blender/Loup/SK_Loup_T12_export.blend -P vers_export.py -- ecrire cles.json sortie.blend
import bpy, sys, json
from mathutils import Quaternion, Euler
a = sys.argv[sys.argv.index('--') + 1:]
W = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene
paires = {'A_Loup_Run': 'M2M_Run', 'A_Loup_Death': 'M2M_Death'}
def poser(act):
    W.animation_data_create(); W.animation_data.action = act
    if act.slots: W.animation_data.action_slot = act.slots[0]
if a[0] == 'lire':
    K = {}
    for nom, src in paires.items():
        for pb in W.pose.bones: pb.matrix_basis.identity(); pb.rotation_mode = 'QUATERNION'
        act = bpy.data.actions[src]; poser(act); f1 = int(act.frame_range[1]); im = []
        for f in range(0, f1 + 1):
            sc.frame_set(f)
            im.append({pb.name: [list(pb.rotation_quaternion), list(pb.location)] for pb in W.pose.bones})
        K[nom] = im
        print('LU', nom, len(im), 'body debut', [round(v, 3) for v in im[0]['body'][1]], 'fin', [round(v, 3) for v in im[-1]['body'][1]],
              'os_z', round(W.data.bones['body'].head_local.z, 3), 'echelle', list(W.scale))
    json.dump(K, open(a[1], 'w'))
else:
    K = json.load(open(a[1]))
    print('CIBLE os_z', round(W.data.bones['body'].head_local.z, 3), 'echelle', list(W.scale), 'fps', sc.render.fps)
    for nom, im in K.items():
        old = bpy.data.actions[nom]; fin = int(old.frame_range[1]); old.name = '_ancien_' + nom
        act = bpy.data.actions.new(nom); act.use_fake_user = True
        for pb in W.pose.bones: pb.matrix_basis.identity()
        poser(act)
        if nom == 'A_Loup_Death': im = im + [im[-1]] * max(0, fin + 1 - len(im))
        prec = {}
        for f, img in enumerate(im):
            for pb in W.pose.bones:
                q, loc = img[pb.name]
                e = Quaternion(q).to_euler('XYZ', prec.get(pb.name, Euler((0, 0, 0), 'XYZ'))); prec[pb.name] = e
                pb.rotation_euler = e; pb.keyframe_insert('rotation_euler', frame=f)
                if pb.name == 'body': pb.location = loc; pb.keyframe_insert('location', frame=f)
        bpy.data.actions.remove(old)
        print('ECRIT', nom, len(im), 'images')
    W.animation_data.action = None
    for pb in W.pose.bones: pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=a[2])

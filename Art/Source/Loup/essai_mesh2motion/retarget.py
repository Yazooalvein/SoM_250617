import bpy, sys, math, os, json
from mathutils import Vector, Matrix, Quaternion
S = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath='C:/AI/Blender/Loup/SK_Loup_T11_04_anims.blend')
sc = bpy.context.scene; W = bpy.data.objects['Armature_Loup']; mesh = bpy.data.objects['SK_Loup']
for o in list(sc.objects):
    if o.name == 'SK_Loup_high': bpy.data.objects.remove(o)
sc.render.fps = 30
# segments du loup -> segment (chaine) du renard : (os, tete|queue) debut, fin
def seg(a, b): return ((a, 'head'), (b, 'tail'))
MAP = {'neck': (('spine_3', 'head'), ('head', 'head')), 'tail1': seg('tail_1', 'tail_1'), 'tail2': seg('tail_2', 'tail_2'), 'tail3': seg('tail_3', 'tail_4')}
for s in 'lr':
    MAP[f'leg_b{s}_up'] = ((f'back_leg_upper_{s}', 'head'), (f'back_leg_lower_{s}', 'tail'))
    MAP[f'leg_b{s}_lo'] = ((f'back_leg_ankle_{s}', 'head'), (f'back_leg_foot_{s}', 'tail'))
    MAP[f'leg_f{s}_up'] = seg(f'front_leg_upper_{s}', f'front_leg_upper_{s}')
    MAP[f'leg_f{s}_lo'] = ((f'front_leg_lower_{s}', 'head'), (f'front_leg_foot_{s}', 'tail'))
ROT = {'body': 'hips', 'head': 'head', 'jaw': 'mouth', 'ear_l': 'ear_1_l', 'ear_r': 'ear_1_r'}
def posture_debout():
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{S}/dl/bite.glb')
    nv = [o for o in bpy.data.objects if o not in avant]; F = next(o for o in nv if o.type == 'ARMATURE')
    sc.frame_set(0); bpy.context.view_layer.update()
    v = (F.matrix_world @ F.pose.bones['head'].head) - (F.matrix_world @ F.pose.bones['spine_3'].head)
    q = {k: (F.matrix_world @ F.pose.bones[k].matrix).to_quaternion() for k in ('head', 'mouth', 'ear_1_l', 'ear_1_r')}
    for o in nv: bpy.data.objects.remove(o)
    return v, q
REF_COU, REF_Q = posture_debout()
ORDRE = ['body', 'neck', 'head', 'jaw', 'ear_l', 'ear_r', 'tail1', 'tail2', 'tail3'] + [f'leg_{n}{s}_{p}' for s in 'lr' for n in 'fb' for p in ('up', 'lo')]
rep = {}
MODES = {pb.name: pb.rotation_mode for pb in W.pose.bones}
print('MODES', sorted(set(MODES.values())))
for clip, nom in (('run', 'M2M_Run'), ('bite', 'M2M_Bite'), ('death', 'M2M_Death')):
    avant = set(bpy.data.objects); acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=f'{S}/dl/{clip}.glb')
    nv = [o for o in bpy.data.objects if o not in avant]
    F = next(o for o in nv if o.type == 'ARMATURE')
    src = [a for a in bpy.data.actions if a not in acts][0]
    # durees : le glb est importe au fps courant (30), la plage de l'action est donc deja en images a 30 i/s
    f0, f1 = (int(round(v)) for v in src.frame_range)
    F.animation_data.action = src
    rest = lambda n, w: F.matrix_world @ getattr(F.data.bones[n], w + '_local')
    posed = lambda n, w: F.matrix_world @ getattr(F.pose.bones[n], w)
    k = W.data.bones['body'].head_local.z / rest('hips', 'head').z
    act = bpy.data.actions.new(nom); W.animation_data_create()
    frames = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        q = {}
        for os_, (a, b) in MAP.items():
            ref = REF_COU if os_ == 'neck' else rest(*b) - rest(*a)
            q[os_] = ref.rotation_difference(posed(*b) - posed(*a))
        for os_, fb in ROT.items():
            q[os_] = ((F.matrix_world @ F.pose.bones[fb].matrix).to_quaternion() @ (REF_Q[fb] if fb in REF_Q else (F.matrix_world @ F.data.bones[fb].matrix_local).to_quaternion()).inverted())
        d = (posed('hips', 'head') - rest('hips', 'head')) * k
        frames.append((q, d))
    for o in nv: bpy.data.objects.remove(o)
    W.animation_data.action = act
    for i, (q, d) in enumerate(frames):
        for pb in W.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.matrix_basis.identity()
        bpy.context.view_layer.update()
        for os_ in ORDRE:
            pb = W.pose.bones[os_]; b = W.data.bones[os_]
            tete = pb.head.copy()
            if os_ == 'body': tete = b.head_local + d
            R = (q[os_] @ b.matrix_local.to_quaternion()).to_matrix().to_4x4()
            pb.matrix = Matrix.Translation(tete) @ R
            bpy.context.view_layer.update()
        for os_ in ORDRE:
            pb = W.pose.bones[os_]; pb.keyframe_insert('rotation_quaternion', frame=i)
            if os_ == 'body': pb.keyframe_insert('location', frame=i)
    act.use_fake_user = True
    rep[nom] = len(frames)
# ---- recalage au sol (proportions differentes)
for nom in ('M2M_Run', 'M2M_Bite', 'M2M_Death'):
    a = bpy.data.actions[nom]; W.animation_data.action = a
    if a.slots: W.animation_data.action_slot = a.slots[0]
    pb = W.pose.bones['body']
    for f in range(0, rep[nom]):
        sc.frame_set(f)
        ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); z = min(v.co.z for v in m.vertices); ev.to_mesh_clear()
        if z < 0:
            M = pb.matrix.copy(); M.translation.z -= z; pb.matrix = M; bpy.context.view_layer.update()
            pb.keyframe_insert('location', frame=f)
# ---- rendu : memes camera et cadence pour l'ancien et le nouveau
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2.7
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
d = Vector((1, -0.45, 0.12)).normalized(); co.location = Vector((0, 0, 0.45)) + d * 6
co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = 480; sc.render.resolution_y = 360; sc.render.film_transparent = True
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sc.view_settings.view_transform = 'Standard'
W.hide_render = True
for ancien, nouveau in (('A_Loup_Run', 'M2M_Run'), ('A_Loup_Attack_Bite', 'M2M_Bite'), ('A_Loup_Death', 'M2M_Death')):
    for nom in (ancien, nouveau):
        a = bpy.data.actions[nom]
        for pb in W.pose.bones:
            pb.matrix_basis.identity(); pb.rotation_mode = 'QUATERNION' if nom.startswith('M2M') else MODES[pb.name]
        W.animation_data.action = a
        if a.slots: W.animation_data.action_slot = a.slots[0]
        f0, f1 = (int(v) for v in a.frame_range)
        zmin = []
        for i, f in enumerate(range(f0, f1 + 1, 2)):
            sc.frame_set(f)
            ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh()
            zmin.append(min(v.co.z for v in m.vertices)); ev.to_mesh_clear()
            sc.render.filepath = f'{S}/work/r/{nom}_{i:03d}.png'; bpy.ops.render.render(write_still=True)
        rep.setdefault('zmin', {})[nom] = [round(min(zmin), 3), round(max(zmin), 3)]
        rep.setdefault('images', {})[nom] = f1 - f0 + 1
bpy.ops.wm.save_as_mainfile(filepath=S + '/work/loup_m2m.blend')
print('REP', json.dumps(rep))

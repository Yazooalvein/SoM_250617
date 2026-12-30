# Poses posees a la main sur le squelette SOMA de Kimodo : dash frontal et boucle de chute. Sortie en BVH.
# blender -b -P cine_poses.py -- base.bvh dossier_sortie
import bpy, sys, math
from mathutils import Vector as V, Matrix
base, out = sys.argv[sys.argv.index('--') + 1:][:2]
FPS = 30
# repere : avant = -Y, gauche = +X, haut = Z
ENF = {'Hips': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Chest', 'Chest': 'Neck1', 'Neck1': 'Neck2', 'Neck2': 'Head'}
for c in ('Left', 'Right'):
    ENF.update({c + 'Shoulder': c + 'Arm', c + 'Arm': c + 'ForeArm', c + 'ForeArm': c + 'Hand',
                c + 'Leg': c + 'Shin', c + 'Shin': c + 'Foot', c + 'Foot': c + 'ToeBase'})


def charger():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_anim.bvh(filepath=base, axis_forward='-Z', axis_up='Y', global_scale=0.01)
    a = bpy.context.active_object
    bpy.context.scene.frame_set(int(a.animation_data.action.frame_range[1]))     # fin du releve : debout
    bases = {b.name: b.matrix_basis.copy() for b in a.pose.bones}
    a.animation_data_clear()
    for b in a.pose.bones: b.matrix_basis = bases[b.name]
    bpy.context.view_layer.update()
    return a, bases


def viser(a, nom, direction):
    b = a.pose.bones.get(nom); c = a.pose.bones.get(ENF.get(nom, ''))
    if not b or not c: return
    bpy.context.view_layer.update()
    W = a.matrix_world
    h = W @ b.head; d = (W @ c.head) - h
    q = d.rotation_difference(V(direction).normalized())
    M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ W @ b.matrix
    b.matrix = W.inverted() @ M
    bpy.context.view_layer.update()


def poser(a, bases, P):
    for b in a.pose.bones: b.matrix_basis = bases[b.name]
    bpy.context.view_layer.update()
    W = a.matrix_world
    hips = a.pose.bones['Hips']
    M = W @ hips.matrix
    M.translation = V((0, P.get('avance', 0.0), P.get('hauteur', 0.95)))   # sur place : la capsule deplace le heros
    hips.matrix = W.inverted() @ M
    for n in ('Hips', 'Spine1', 'Spine2', 'Chest', 'Neck1', 'Neck2',
              'LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm',
              'LeftLeg', 'RightLeg', 'LeftShin', 'RightShin', 'LeftFoot', 'RightFoot'):
        if n in P: viser(a, n, P[n])


def cles(a, f):
    for b in a.pose.bones:
        b.rotation_mode = 'QUATERNION'
        b.keyframe_insert('rotation_quaternion', frame=f)
        if b.name in ('Hips', 'Root'): b.keyframe_insert('location', frame=f)


def torse(pitch, tete=0.0):
    """pitch : degres de bascule vers l'avant ; tete : redressement du regard"""
    a = math.radians(pitch); t = math.radians(pitch - tete)
    d = (0, -math.sin(a), math.cos(a)); n = (0, -math.sin(t), math.cos(t))
    return {'Hips': d, 'Spine1': d, 'Spine2': d, 'Chest': d, 'Neck1': n, 'Neck2': n}


def sortir(a, nom, fin):
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = fin
    bpy.context.view_layer.objects.active = a; a.select_set(True)
    a.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))          # le BVH de Kimodo est en Y vers le haut
    bpy.ops.export_anim.bvh(filepath=f'{out}/{nom}.bvh', global_scale=100, frame_start=1, frame_end=fin,
                            root_transform_only=False)
    print('SORTI', nom, fin)


# ---------------- dash frontal : accroupi, bond ramasse, glissade en fente (jambe et bras gauches devant), releve
accroupi = dict(torse(32, 20), hauteur=0.66,
                LeftArm=(0.3, -0.35, -0.9), LeftForeArm=(0.1, -0.8, -0.6), RightArm=(-0.3, -0.35, -0.9), RightForeArm=(-0.1, -0.8, -0.6),
                LeftLeg=(0.15, -0.85, -0.5), LeftShin=(0, 0.6, -0.8), LeftFoot=(0, -1, -0.2),
                RightLeg=(-0.15, -0.7, -0.7), RightShin=(0, 0.75, -0.66), RightFoot=(0, -0.8, -0.6))
bond = dict(torse(70, 50), hauteur=0.68,
            LeftArm=(0.45, 0.8, -0.4), LeftForeArm=(0.3, 0.95, -0.1), RightArm=(-0.45, 0.8, -0.4), RightForeArm=(-0.3, 0.95, -0.1),
            LeftLeg=(0.12, -0.75, -0.66), LeftShin=(0, 0.93, -0.36), LeftFoot=(0, 0.2, -1),
            RightLeg=(-0.12, -0.5, -0.87), RightShin=(0, 0.97, -0.24), RightFoot=(0, 0.4, -0.9))
detente = dict(torse(52, 38), hauteur=0.66,
               LeftArm=(0.45, -0.7, -0.55), LeftForeArm=(0.2, -0.95, -0.25), RightArm=(-0.55, 0.75, -0.35), RightForeArm=(-0.45, 0.85, -0.25),
               LeftLeg=(0.15, -0.93, -0.33), LeftShin=(0.03, -0.3, -0.95), LeftFoot=(0, -1, -0.25),
               RightLeg=(-0.15, 0.6, -0.8), RightShin=(0, 0.9, -0.44), RightFoot=(0, 0.35, -0.94))
glissade = dict(torse(30, 16), hauteur=0.52,
                LeftArm=(0.35, -0.92, -0.18), LeftForeArm=(0.15, -0.98, -0.08), RightArm=(-0.6, 0.6, -0.52), RightForeArm=(-0.45, 0.4, -0.8),
                LeftLeg=(0.18, -0.92, -0.35), LeftShin=(0.05, -0.75, -0.66), LeftFoot=(0, -1, 0.15),
                RightLeg=(-0.28, -0.9, -0.33), RightShin=(-0.05, 0.75, -0.66), RightFoot=(0, -0.55, -0.83))
glisse_fin = dict(glissade, **torse(34, 20)); glisse_fin['hauteur'] = 0.50
debout_ = dict(torse(12, 6), hauteur=0.88,
               LeftArm=(0.3, -0.25, -0.92), LeftForeArm=(0.2, -0.45, -0.87), RightArm=(-0.3, 0.1, -0.95), RightForeArm=(-0.2, -0.3, -0.93),
               LeftLeg=(0.12, -0.35, -0.93), LeftShin=(0, 0.15, -1), LeftFoot=(0, -1, -0.2),
               RightLeg=(-0.12, 0.05, -1), RightShin=(0, 0.2, -0.98), RightFoot=(0, -0.9, -0.45))
a, bases = charger()
for f, p in ((1, accroupi), (5, bond), (9, detente), (13, glissade), (25, glisse_fin), (31, debout_)):
    poser(a, bases, p); cles(a, f)
sortir(a, 'cine_dash_pose', 31)


# ---------------- chute : boucle de 36 images, bras qui moulinent, jambes qui pedalent, dos vers le bas
def chute(t):
    w = 2 * math.pi * t
    s, c = math.sin(w), math.cos(w)
    s2, c2 = math.sin(w + math.pi), math.cos(w + math.pi)
    P = dict(torse(-14, -22), hauteur=0.95 + 0.03 * s)
    P.update(
        LeftArm=(0.75, -0.25 * c, 0.35 + 0.55 * s), LeftForeArm=(0.45, -0.5 - 0.3 * c, 0.6 + 0.4 * c),
        RightArm=(-0.75, -0.25 * c2, 0.35 + 0.55 * s2), RightForeArm=(-0.45, -0.5 - 0.3 * c2, 0.6 + 0.4 * c2),
        LeftLeg=(0.2, -0.45 - 0.35 * s, -0.75), LeftShin=(0.05, 0.35 + 0.35 * c, -0.85), LeftFoot=(0, -0.7, -0.7),
        RightLeg=(-0.2, -0.45 - 0.35 * s2, -0.75), RightShin=(-0.05, 0.35 + 0.35 * c2, -0.85), RightFoot=(0, -0.7, -0.7))
    return P


a, bases = charger()
for i in range(13):
    poser(a, bases, chute(i / 12.0)); cles(a, 1 + 3 * i)
sortir(a, 'cine_chute_pose', 37)

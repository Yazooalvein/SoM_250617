# Juge des poses : part de la couche du dessous qui traverse celle du dessus, et planche de controle.
# blender -b modele.blend -P juge_poses.py -- dossier_sortie
import bpy, sys, math, os, mathutils
from mathutils.bvhtree import BVHTree
V = mathutils.Vector
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; arm = bpy.data.objects['Armature']


def rot(bone, axe, deg):
    pb = arm.pose.bones[bone]; m = arm.matrix_world @ pb.bone.matrix_local
    ax = (m.to_3x3().inverted() @ V(axe)).normalized()
    pb.rotation_quaternion = mathutils.Quaternion(ax, math.radians(deg)) @ pb.rotation_quaternion


def pose(nom):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
    if nom == 'bras_bas':
        rot('upperarm_l', (0, 1, 0), 55); rot('upperarm_r', (0, 1, 0), -55)
    elif nom == 'course':
        rot('thigh_l', (1, 0, 0), -55); rot('calf_l', (1, 0, 0), 70); rot('thigh_r', (1, 0, 0), 25); rot('calf_r', (1, 0, 0), 30)
        rot('upperarm_l', (0, 1, 0), 60); rot('upperarm_r', (0, 1, 0), -60); rot('upperarm_l', (1, 0, 0), 30); rot('upperarm_r', (1, 0, 0), -35)
        rot('lowerarm_l', (1, 0, 0), -60); rot('lowerarm_r', (1, 0, 0), -60)
    elif nom == 'frappe':
        rot('spine_03', (0, 0, 1), 25); rot('upperarm_l', (0, 0, 1), -95); rot('upperarm_r', (0, 0, 1), 65)
        rot('upperarm_l', (1, 0, 0), -35); rot('upperarm_r', (1, 0, 0), -45); rot('lowerarm_l', (0, 0, 1), -50); rot('lowerarm_r', (0, 0, 1), 60)
    elif nom == 'penche':
        rot('spine_02', (1, 0, 0), 25); rot('spine_04', (1, 0, 0), 15); rot('head', (1, 0, 0), -25); rot('head', (0, 0, 1), 35)
    bpy.context.view_layer.update()


def evalue(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    co = [o.matrix_world @ v.co for v in me.vertices]
    no = [(o.matrix_world.to_3x3() @ v.normal).normalized() for v in me.vertices]
    fa = [list(p.vertices) for p in me.polygons]
    e.to_mesh_clear(); return co, no, fa


def traverse(dessous, dessus):
    """Sommets du dessous dont la couche du dessus est passee derriere eux."""
    vco, vfa = [], []
    for n in dessus:
        co, _, fa = evalue(bpy.data.objects[n]); k = len(vco); vco += co; vfa += [[i + k for i in f] for f in fa]
    t = BVHTree.FromPolygons(vco, vfa)
    pres = dehors = 0
    for n in dessous:
        if n not in bpy.data.objects:
            continue
        co, no, _ = evalue(bpy.data.objects[n])
        for p, d in zip(co, no):
            devant = t.ray_cast(p + d * 0.0005, d, 0.06)[0]
            derriere = t.ray_cast(p - d * 0.0005, -d, 0.03)[0]
            if devant or derriere:
                pres += 1; dehors += not devant
    return round(dehors / max(pres, 1) * 100, 1)


def voir(fichier, az, z, ech):
    a = math.radians(az); d = V((math.sin(a), -math.cos(a), 0))
    cam.ortho_scale = ech; co_.location = V((0, 0, z)) + d * 6; co_.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = fichier; bpy.ops.render.render(write_still=True)


sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = False; sc.render.resolution_x = sc.render.resolution_y = 700
for o in [o for o in sc.objects if o.type in ('LIGHT', 'CAMERA')]:
    bpy.data.objects.remove(o)
w = bpy.data.worlds.new('w2'); sc.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0.55, 0.55, 0.58, 1)
for nom, e, rx, rz in (('s1', 2.6, 52, -35), ('s2', 1.0, 65, 120)):
    l = bpy.data.objects.new(nom, bpy.data.lights.new(nom, 'SUN')); l.data.energy = e
    l.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(l)
cam = bpy.data.cameras.new('p'); cam.type = 'ORTHO'; co_ = bpy.data.objects.new('p', cam); sc.collection.objects.link(co_); sc.camera = co_
arm.hide_render = True
for nom, az in (('repos', 325), ('bras_bas', 325), ('course', 300), ('frappe', 20), ('penche', 150)):
    pose(nom)
    print('POSE %-9s chemise_dans_veste %s%%  veste_sur_harnais %s%%' % (
        nom, traverse(['Chemise', 'Taille'], ['Veste']), traverse(['Veste'], ['Harnais_l', 'Harnais_r']) if 'Harnais_l' in bpy.data.objects else '-'))
    voir('%s/pose_%s.png' % (out, nom), az, 0.95, 1.9)

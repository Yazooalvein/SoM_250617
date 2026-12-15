# Hero T07 etape 3 -- poses de test du skinning (rendus, rien n'est sauve)
#   pose A : bras baisses a ~45 deg (proche de la pose de repos de Manny)
#   pose B : coudes plies, genou leve, tete tournee, buste tourne
# Usage : run_in_blender.py --blend SK_Hero_T07_03_skin.blend t07_03_poses_test.py -- <dossier_rendus>
import bpy, json, math, os, sys
from mathutils import Vector, Euler, Quaternion

rdir = sys.argv[sys.argv.index("--") + 1]
os.makedirs(rdir, exist_ok=True)
arm = bpy.data.objects["Armature"]; lo = bpy.data.objects["SK_Hero"]
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = o is not lo
arm.hide_render = True

def rot(bone, axis_world, deg):
    """rotation autour d'un axe monde, convertie dans l'espace local de l'os au repos"""
    pb = arm.pose.bones[bone]
    m = arm.matrix_world @ pb.bone.matrix_local
    ax = (m.to_3x3().inverted() @ Vector(axis_world)).normalized()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Quaternion(ax, math.radians(deg)) @ pb.rotation_quaternion

def reset():
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 768
sc.view_settings.view_transform = 'Standard'
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.77, 1)
sun = bpy.data.objects.new("SunP", bpy.data.lights.new("SunP", 'SUN'))
sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("CamP", bpy.data.cameras.new("CamP")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.0
def shoot(name, dv):
    dv = Vector(dv).normalized(); c = Vector((0, 0, 0.92))
    cam.location = c + dv * 6; cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, name + ".png"); bpy.ops.render.render(write_still=True)
    return sc.render.filepath

out = []
reset()
rot("upperarm_l", (0, 1, 0), 45); rot("upperarm_r", (0, 1, 0), -45)
bpy.context.view_layer.update()
out += [shoot("poseA_face", (0, -1, 0)), shoot("poseA_34", (0.7, -0.7, 0.1))]
reset()
rot("upperarm_l", (0, 1, 0), 60); rot("upperarm_r", (0, 1, 0), -20)
rot("lowerarm_l", (0, 0, 1), -70); rot("lowerarm_r", (0, 0, 1), 90)
rot("upperarm_r", (0, 0, 1), 30)
rot("thigh_l", (1, 0, 0), -60); rot("calf_l", (1, 0, 0), 80)
rot("thigh_r", (1, 0, 0), 15)
rot("spine_03", (0, 0, 1), 15); rot("head", (0, 0, 1), 30); rot("neck_01", (1, 0, 0), -10)
bpy.context.view_layer.update()
out += [shoot("poseB_face", (0, -1, 0)), shoot("poseB_34", (0.7, -0.7, 0.1)), shoot("poseB_profil", (1, 0, 0))]
print("@@JSON@@" + json.dumps({"ok": True, "rendus": out}))

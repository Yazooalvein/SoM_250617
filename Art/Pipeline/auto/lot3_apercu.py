# Apercu des clips : n images par clip.  Usage : run_in_blender.py --blend <anims.blend> lot3_apercu.py -- <N> <prefixe> <n> [angle]
import bpy, math, sys
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
N, out, n = args[0], args[1], int(args[2])
ang = float(args[3]) if len(args) > 3 else 35
arm = bpy.data.objects["Armature"]; arm.hide_render = True
H = .45 if N == "Fee" else 1.1
c = Vector((0, -.03 if N == "Fee" else -.1, .21 if N == "Fee" else .58))
s = .52 if N == "Fee" else 1.55
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = 400
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.45, 0.45, 0.5, 1); bg.inputs[1].default_value = 1.0
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 2.0; sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = s
a = math.radians(ang)
d = Vector((math.sin(a), -math.cos(a), .12)).normalized()
cam.location = c + d * 3; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
sun.rotation_euler = (math.radians(50), 0, a + math.radians(25))
for act in sorted(bpy.data.actions, key=lambda x: x.name):
    arm.animation_data.action = act
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
    fin = int(act.frame_range[1])
    for i in range(n):
        sc.frame_set(int(round(fin * i / n)))
        sc.render.filepath = "%s_%s_%d.png" % (out, act.name, i)
        bpy.ops.render.render(write_still=True)

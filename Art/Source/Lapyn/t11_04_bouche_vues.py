# T11 etape 4 -- vues rapprochees de la bouche (face et profil, gris + texture) pour placer la machoire
#   Sortie : <dossier>/bouche_*.png. Le .blend n'est pas modifie.
# Usage : run_in_blender.py --blend SK_Lapyn_T11_03_rig.blend t11_04_bouche_vues.py -- <dossier_sortie> [angle_jaw_deg]
import bpy, json, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
jaw = float(args[1]) if len(args) > 1 else 0.0          # angle d'ouverture (rotation X locale de jaw), en degres
arm = bpy.data.objects.get("Armature_Lapyn")
if arm and "jaw" in arm.pose.bones:
    import math
    pb = arm.pose.bones["jaw"]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(jaw), 0, 0)
    bpy.context.view_layer.update()
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
bpy.data.objects["SK_Lapyn_high"].hide_render = True
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.render.resolution_x = sc.render.resolution_y = 640
cd = bpy.data.cameras.new("C"); cd.type = "ORTHO"; cd.ortho_scale = 0.5
cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
fichiers = []
for nom, pos in (("face", (0, -3, 0.2)), ("profil", (-3, -0.3, 0.2)), ("trois_quarts", (-1.6, -2.6, 0.6))):
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector((0, -0.3, 0.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for mode in ("SINGLE", "MATERIAL"):
        sc.display.shading.color_type = mode
        sc.display.shading.single_color = (0.75, 0.72, 0.68)
        f = os.path.join(out, f"bouche_{nom}_{mode.lower()}_jaw{int(jaw)}.png"); sc.render.filepath = f
        bpy.ops.render.render(write_still=True); fichiers.append(f)
print("@@JSON@@" + json.dumps({"ok": True, "fichiers": fichiers}))

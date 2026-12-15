# T11 etape 3 -- poses de test du rig de Lapyn, rendues en planche (Workbench, texture)
#   Poses : repos, oreilles pliees (2 sens), oreilles ecartees, squash, stretch + bascule, queue, machoire.
#   Le .blend n'est pas modifie (aucune sauvegarde).
#   Rendu gris uni (pas la texture) pour lire les deformations.
# Usage : run_in_blender.py --blend SK_Lapyn_T11_01_rig.blend t11_03_poses.py -- <dossier_sortie> [angle_machoire_deg]
import bpy, json, sys, os, math
import numpy as np
from mathutils import Vector, Euler

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
arm = bpy.data.objects["Armature_Lapyn"]
bpy.data.objects["SK_Lapyn_high"].hide_render = True

sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"          # gris clair : la fourrure noire masque les formes
sc.display.shading.single_color = (0.75, 0.72, 0.68)
sc.render.resolution_x = sc.render.resolution_y = 520
sc.render.film_transparent = False
sc.world = sc.world or bpy.data.worlds.new("W")
cam_d = bpy.data.cameras.new("CamT11"); cam_d.lens = 85
cam = bpy.data.objects.new("CamT11", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cible = Vector((0, 0, 0.5))
cam.location = Vector((-2.2, -3.4, 1.5))
cam.rotation_euler = (cible - cam.location).to_track_quat("-Z", "Y").to_euler()

R = math.radians
JAW_OUV = float(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 30
def pose(nom, reglages):
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"; pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1); pb.location = (0, 0, 0)
    for os_, (rot, sca) in reglages.items():
        for cote in ("l", "r"):
            n = os_.replace("*", cote)
            if n not in arm.pose.bones: continue
            pb = arm.pose.bones[n]
            r = list(rot)
            if "*" in os_ and cote == "r": r[2] = -r[2]          # miroir sur l'axe Z local
            pb.rotation_euler = [R(a) for a in r]; pb.scale = sca
    bpy.context.view_layer.update()
    f = os.path.join(out, nom + ".png")
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    return f

U = (1, 1, 1)
poses = [
    ("01_repos", {}),
    ("02_oreilles_pliees_A", {"ear_01_*": ((35, 0, 0), U), "ear_02_*": ((30, 0, 0), U), "ear_03_*": ((25, 0, 0), U)}),
    ("03_oreilles_pliees_B", {"ear_01_*": ((-35, 0, 0), U), "ear_02_*": ((-30, 0, 0), U), "ear_03_*": ((-25, 0, 0), U)}),
    ("04_oreilles_ecartees", {"ear_01_*": ((0, 0, 30), U), "ear_02_*": ((0, 0, 20), U)}),
    ("05_squash", {"body": ((0, 0, 0), (1.18, 0.72, 1.18)), "ear_01_*": ((0, 0, 15), U)}),
    ("06_stretch_bascule", {"body": ((15, 0, 0), (0.92, 1.2, 0.92)), "ear_01_*": ((-25, 0, 0), U), "ear_02_*": ((-15, 0, 0), U)}),
    ("07_queue", {"tail": ((0, 0, 35), U), "body": ((0, 0, -10), U)}),
    ("08_machoire", {"jaw": ((JAW_OUV, 0, 0), U)}),
]
fichiers = [pose(n, r) for n, r in poses]

# planche 4 x 2
W = 520
planche = np.full((W * 2, W * 4, 4), 0.2, dtype=np.float32); planche[..., 3] = 1
for i, f in enumerate(fichiers):
    im = bpy.data.images.load(f)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(W, W, 4)
    r, c = 1 - i // 4, i % 4                                    # pixels Blender : bas -> haut
    planche[r * W:(r + 1) * W, c * W:(c + 1) * W] = px
img = bpy.data.images.new("planche", W * 4, W * 2, alpha=True)
img.pixels[:] = planche.ravel()
img.filepath_raw = os.path.join(out, "T11_planche_poses.png"); img.file_format = "PNG"; img.save()
print("@@JSON@@" + json.dumps({"ok": True, "planche": img.filepath_raw, "poses": [p[0] for p in poses]}))

# Pipeline art SoM -- apercus des clips d'une creature : planche de poses + video MP4 par clip
#   Workbench, couleur des materiaux (mesh gris, interieur de bouche colore), vue 3/4 avant (cote droit de la creature),
#   sol gris visible pour juger contacts et hauteurs. Le .blend n'est pas modifie.
#   Planche : 8 frames reparties sur le clip (numero de frame en haut a gauche). MP4 : clip entier, 30 i/s.
# Usage : run_in_blender.py --blend <anims.blend> anim_preview.py -- <spec.json> <dossier_sortie> [clip ...]
import bpy, json, os, sys
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
spec = json.load(open(args[0], encoding="utf-8")); out = args[1]; seuls = set(args[2:])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
arm = bpy.data.objects[spec["armature"]]; mesh = bpy.data.objects[spec["mesh"]]
for o in bpy.data.objects:
    if o.type == "MESH" and o != mesh: o.hide_render = True

sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.display.shading.show_shadows = True
for m in mesh.data.materials:
    if m and m.name != "M_Lapyn_Bouche" and not m.name.endswith("_Bouche"): m.diffuse_color = (0.72, 0.7, 0.67, 1)
W = 480
sc.render.resolution_x = sc.render.resolution_y = W
sc.render.fps = spec.get("fps", 30)
# sol
# "apercu_echelle" (spec, defaut 1) : cadrage prevu pour une creature d'environ 1 m (Lapyn) ; ex. 4 pour un boss de 4 m
K = spec.get("apercu_echelle", 1.0)
bpy.ops.mesh.primitive_plane_add(size=6 * K, location=(0, 0, 0))
sol = bpy.context.active_object; sol.name = "_sol_apercu"
ms = bpy.data.materials.new("_sol"); ms.diffuse_color = (0.32, 0.33, 0.35, 1); sol.data.materials.append(ms)
cd = bpy.data.cameras.new("_cam"); cd.lens = 50
cam = bpy.data.objects.new("_cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = Vector((-2.3, -3.5, 1.15)) * K
cam.rotation_euler = (Vector((0, -0.35, 0.4)) * K - cam.location).to_track_quat("-Z", "Y").to_euler()

def chiffres(px, n, x0, y0, t=5):
    # numero de frame en blocs 3x5 (pas de police necessaire)
    G = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
         "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001",
         "8": "111101111101111", "9": "111101111001111"}
    for k, ch in enumerate(str(n)):
        for i, b in enumerate(G[ch]):
            if b == "1":
                r, c = i // 3, i % 3
                y = W - 1 - (y0 + r * t); x = x0 + k * 4 * t + c * t
                px[y - t + 1:y + 1, x:x + t] = (1, 1, 1, 1)

res = {}
for clip in spec["clips"]:
    nom, n = clip["nom"], clip["frames"]
    if seuls and nom not in seuls: continue
    arm.animation_data.action = bpy.data.actions[nom]
    # MP4
    sc.frame_start, sc.frame_end = 0, n
    im = sc.render.image_settings
    try:
        im.media_type = "VIDEO"
    except Exception:
        pass
    im.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.filepath = os.path.join(out, nom + "_")
    bpy.ops.render.render(animation=True)
    mp4 = [f for f in os.listdir(out) if f.startswith(nom + "_") and f.endswith(".mp4")]
    # planche
    try: im.media_type = "IMAGE"
    except Exception: pass
    im.file_format = "PNG"
    frames = [round(i * n / 7) for i in range(8)]
    planche = np.full((W * 2, W * 4, 4), 0.2, dtype=np.float32); planche[..., 3] = 1
    for i, fr in enumerate(frames):
        sc.frame_set(fr)
        f = os.path.join(out, f"_tmp_{fr}.png"); sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(f)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(W, W, 4)
        chiffres(px, fr, 10, 10)
        r, c = 1 - i // 4, i % 4
        planche[r * W:(r + 1) * W, c * W:(c + 1) * W] = px
        bpy.data.images.remove(img); os.remove(f)
    p = bpy.data.images.new("planche_" + nom, W * 4, W * 2, alpha=True)
    p.pixels[:] = planche.ravel()
    p.filepath_raw = os.path.join(out, nom + "_planche.png"); p.file_format = "PNG"; p.save()
    res[nom] = {"planche": p.filepath_raw, "mp4": [os.path.join(out, m) for m in mp4], "frames_planche": frames}
print("@@JSON@@" + json.dumps({"ok": True, "clips": res}))

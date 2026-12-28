import sys, numpy as np
from PIL import Image, ImageDraw

# usage: poses.py sortie.jpg skeleton.bvh fichiers.npz...
AV, LAT = (0.0, 1.0) if "--face" in sys.argv else (0.9, 0.45)
if "--face" in sys.argv:
    sys.argv.remove("--face")
out, bvh, files = sys.argv[1], sys.argv[2], sys.argv[3:]
names, parents, stack, last = [], [], [], None
for line in open(bvh):
    t = line.split()
    if not t:
        continue
    if t[0] in ("ROOT", "JOINT"):
        names.append(t[1]); parents.append(stack[-1] if stack else -1); last = len(names) - 1
    elif t[0] == "End":
        last = None
    elif t[0] == "{":
        stack.append(last)
    elif t[0] == "}":
        stack.pop()
    elif t[0] == "MOTION":
        break
off = len(names) - np.load(files[0])["posed_joints"].shape[-2]
names = names[off:]; parents = [p - off if p is not None else -1 for p in parents[off:]]
rh = names.index("RightHand")

N, W, H = 12, 140, 180
sheet = Image.new("RGB", (W * N, H * len(files)), "white")
dr = ImageDraw.Draw(sheet)
for row, f in enumerate(files):
    p = np.load(f)["posed_joints"]
    p = p[0] if p.ndim == 4 else p
    idx = np.linspace(0, len(p) - 1, N).astype(int)
    c0 = p[0][0]
    for col, i in enumerate(idx):
        q = p[i] - np.array([p[i][0][0], 0, p[i][0][2]])
        ox, oy = col * W + W // 2, row * H + H - 12
        # profil : avant du personnage (+z) vers la droite
        pts = [(ox + (v[2] * AV - v[0] * LAT) * 62, oy - v[1] * 80) for v in q]
        dr.line([(col * W + 5, oy), ((col + 1) * W - 5, oy)], fill=(200, 200, 200))
        for j, pa in enumerate(parents):
            if pa < 0 or "Hand" in names[pa]:
                continue
            col_ = (215, 30, 30) if names[j].startswith("Right") else (30, 90, 200) if names[j].startswith("Left") else (40, 40, 40)
            dr.line([pts[pa], pts[j]], fill=col_, width=3)
        x, y = pts[rh]
        dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 140, 0))
        trav = p[i][0][2] - c0[2]
        dr.text((col * W + 4, row * H + 2), f"{i} z={trav:.1f}", fill="black")
    dr.text((60, row * H + 2), f.replace("\\", "/").split("/")[-1], fill="blue")
    hz = p[:, rh, 2] - p[:, 0, 2]
    spd = np.linalg.norm(np.diff(p[:, rh], axis=0), axis=1) * 30
    print(f.split("/")[-1], "n", len(p), "main_avant_max", int(hz.argmax()), round(float(hz.max()), 2), "main_vite", int(spd.argmax()), round(float(spd.max()), 1))
sheet.save(out)

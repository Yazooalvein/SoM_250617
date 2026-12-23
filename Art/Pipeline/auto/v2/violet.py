# Cristaux mana : ramene les bleus satures vers le violet dans les textures BC des V2 (original garde en *_orig.png).
# Usage : python violet.py Nom [Nom ...]
import os, shutil, sys
import numpy as np
from PIL import Image

for n in sys.argv[1:]:
    p = f"C:/AI/Blender/{n}/export/T_{n}_BC.png"
    orig = f"C:/AI/Blender/{n}/T_{n}_BC_orig.png"
    if not os.path.exists(p): print(n, "absent"); continue
    if not os.path.exists(orig): shutil.copy(p, orig)
    hsv = np.array(Image.open(orig).convert("RGB").convert("HSV")).astype(np.int16)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = (h >= 148) & (h <= 188) & (s > 130) & (v > 60)       # teinte 209-265 degres
    h[m] = 192 + (h[m] - 148) // 3                            # -> 271-290 degres
    Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB").save(p)
    print(n, "pixels recolores : %.1f %%" % (100 * m.mean()))

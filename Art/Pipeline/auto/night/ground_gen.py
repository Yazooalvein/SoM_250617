# Textures de sol seamless : Qwen-Image-Edit (vue de dessus) puis raccord des bords par fondu en 2 passes. Sortie : night/ground/<nom>_cN.png (1024, tileable).
import os, sys, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import auto_gen as A
from PIL import Image
import numpy as np
OUT = os.path.join(A.HERE, "night", "ground"); os.makedirs(OUT, exist_ok=True)
STYLE = " Flat top-down orthographic view filling the whole canvas edge to edge, even soft lighting, no shadows, no perspective, no objects, no border, no text. stylized hand-painted game texture, soft saturated colors, chunky readable shapes, warm lush fantasy-plains mood."
T = {
 "Herbe": "Fill this blank white canvas entirely with: a lush green grass ground texture with short tufts of grass blades in varied greens.",
 "HerbeFleurie": "Fill this blank white canvas entirely with: a green meadow ground texture with grass and a few tiny white and yellow flowers scattered sparsely.",
 "TerreChemin": "Fill this blank white canvas entirely with: a packed dirt path ground texture in warm brown, with small pebbles and subtle cracks.",
 "Pierre": "Fill this blank white canvas entirely with: a worn flagstone ground texture of irregular grey-beige stone slabs with moss in the gaps.",
}
def seam(img):
    a = np.asarray(img.convert("RGB").resize((1024, 1024), Image.LANCZOS), dtype=np.float32)
    for ax in (1, 0):
        n = a.shape[ax]; R = np.roll(a, n // 2, axis=ax)
        x = np.abs(np.linspace(-1, 1, n)); w = x * x * (3 - 2 * x)  # 1 aux bords, 0 au centre
        w = w[None, :, None] if ax == 1 else w[:, None, None]
        a = R * w + a * (1 - w)
    return Image.fromarray(a.clip(0, 255).astype("uint8"))
if __name__ == "__main__":
    names = sys.argv[1:] or list(T)
    for nm in names:
        for c in range(2):
            f = A.qwen_concept({"ref": "refs/blank_ref.png"}, T[nm] + STYLE, 700 + c * 13, f"gnd_{nm}_c{c}")
            if f:
                im = Image.open(f); im.save(os.path.join(OUT, f"{nm}_c{c}_raw.png")); seam(im).save(os.path.join(OUT, f"{nm}_c{c}.png")); A.log("sol", nm, c, im.size)
    A.comfy_stop()

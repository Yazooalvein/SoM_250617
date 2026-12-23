# Sols V2 : textures raccordables (Qwen, vue de dessus) + normale et rugosite deduites, en 2048. 3 candidats par sol, choix a l'oeil.
# Usage : python sols_v2.py [Nom ...]   -> C:/AI/Blender/_Sols_V2/<Nom>_cN.png (+ _N, _ORM) et planche _sols.jpg
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AUTO = os.path.dirname(HERE)
sys.path.insert(0, AUTO); sys.path.insert(0, os.path.join(AUTO, "night"))
import auto_gen as A
from ground_gen import seam, STYLE
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = "C:/AI/Blender/_Sols_V2"; os.makedirs(OUT, exist_ok=True)
F = "Fill this blank white canvas entirely with: "
T = {
    "Herbe": F + "a lush meadow grass ground with many small fine tufts of different sizes and greens, tiny clover leaves, very even distribution with no large pattern or focal point.",
    "Terre": F + "a packed earth path ground in warm brown with small and medium pebbles, fine cracks and bits of dry grass, very even distribution with no focal point.",
    "Pierre": F + "an ancient flagstone floor of irregular beveled grey-beige stone slabs with deep gaps filled with moss, fine chips and cracks on each slab.",
    "HerbeMana": F + "a sickly meadow grass ground with olive and dry tufts, a few very small violet mana crystal shards and thin violet veins in the soil, very even distribution.",
    "PierreMana": F + "a shattered ancient flagstone floor of broken grey stone slabs with thin violet veins running through the cracks and a few tiny violet crystals, even distribution.",
}


def cartes(img):
    """normale (convention UE, G vers le bas) et ORM deduits de la luminance"""
    g = np.asarray(img.convert("L").filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32) / 255
    dx = (np.roll(g, -1, 1) - np.roll(g, 1, 1)) * 6; dy = (np.roll(g, -1, 0) - np.roll(g, 1, 0)) * 6
    n = np.dstack([-dx, -dy, np.ones_like(g)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    wide = np.asarray(img.convert("L").filter(ImageFilter.GaussianBlur(10)), dtype=np.float32) / 255
    ao = np.clip(1 + (g - wide) * 1.2, 0.45, 1)
    orm = np.dstack([ao, np.full_like(g, 0.85), np.zeros_like(g)])
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype("uint8")), Image.fromarray((orm * 255).astype("uint8"))


if __name__ == "__main__":
    names = sys.argv[1:] or list(T)
    for nm in names:
        for c in range(3):
            if os.path.exists(f"{OUT}/{nm}_c{c}.png"): continue
            f = A.qwen_concept({"ref": "refs/blank_ref.png"}, T[nm] + STYLE, 900 + c * 17, f"gnd2_{nm}_c{c}")
            if not f: A.log("sol", nm, c, "ECHEC"); continue
            im = seam(Image.open(f)).resize((2048, 2048), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
            im.save(f"{OUT}/{nm}_c{c}.png"); nrm, orm = cartes(im); nrm.save(f"{OUT}/{nm}_c{c}_N.png"); orm.save(f"{OUT}/{nm}_c{c}_ORM.png")
            A.log("sol", nm, c)
    A.comfy_stop()
    # planche : chaque candidat repete 2x2 pour juger le raccord et la repetition
    s = Image.new("RGB", (3 * 512, len(T) * 512), "white")
    for i, nm in enumerate(T):
        for c in range(3):
            p = f"{OUT}/{nm}_c{c}.png"
            if not os.path.exists(p): continue
            t = Image.open(p).convert("RGB").resize((256, 256))
            for x in range(2):
                for y in range(2): s.paste(t, (c * 512 + x * 256, i * 512 + y * 256))
            ImageDraw.Draw(s).text((c * 512 + 6, i * 512 + 6), f"{nm}_c{c}", fill="white")
    s.save(f"{OUT}/_sols.jpg", quality=85)
    A.log("=== FIN sols")

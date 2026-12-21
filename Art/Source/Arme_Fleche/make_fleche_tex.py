# Textures palette de la fleche : BC (bois | fer | plume), N plat, ORM (AO / rugosite / metal par case). Usage : python make_fleche_tex.py <dossier_sortie>
import sys, os
from PIL import Image
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, H = 96, 32
def cases(c1, c2, c3):
    im = Image.new("RGB", (W, H))
    for i, c in enumerate((c1, c2, c3)): im.paste(c, (i * 32, 0, (i + 1) * 32, H))
    return im
cases((150, 98, 56), (156, 162, 172), (238, 228, 205)).save(os.path.join(out, "T_Arme_Fleche_BC.png"))
Image.new("RGB", (W, H), (128, 128, 255)).save(os.path.join(out, "T_Arme_Fleche_N.png"))
cases((255, 190, 0), (255, 110, 255), (255, 230, 0)).save(os.path.join(out, "T_Arme_Fleche_ORM.png"))
print("ok")

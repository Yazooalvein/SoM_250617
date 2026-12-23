# Retire les variations de luminosite a grande echelle (bandes du raccord) des sols choisis -> <Nom>_BC/N/ORM.png
import numpy as np
from PIL import Image
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H), os.path.join(os.path.dirname(H), "night")]
from sols_v2 import cartes, OUT
CHOIX = {"Herbe": 1, "Terre": 1, "Pierre": 0, "HerbeMana": 0, "PierreMana": 2}
for n, c in CHOIX.items():
    a = np.asarray(Image.open(f"{OUT}/{n}_c{c}.png").convert("RGB"), dtype=np.float32)
    f = np.fft.fftfreq(2048)
    g = np.exp(-2 * (np.pi * 90) ** 2 * (f[None, :] ** 2 + f[:, None] ** 2))  # flou gaussien periodique, sigma 90 px
    low = np.real(np.fft.ifft2(np.fft.fft2(a.mean(axis=2)) * g))
    b = Image.fromarray(np.clip(a * (low.mean() / np.maximum(low, 1))[..., None], 0, 255).astype("uint8"))
    b.save(f"{OUT}/{n}_BC.png"); nrm, orm = cartes(b); nrm.save(f"{OUT}/{n}_N.png"); orm.save(f"{OUT}/{n}_ORM.png")
    print(n, "ok")
s = Image.new("RGB", (5 * 512, 512))
for i, n in enumerate(CHOIX):
    t = Image.open(f"{OUT}/{n}_BC.png").resize((256, 256))
    for x in range(2):
        for y in range(2): s.paste(t, (i * 512 + x * 256, y * 256))
s.save(f"{OUT}/_sols_plat.jpg", quality=88)

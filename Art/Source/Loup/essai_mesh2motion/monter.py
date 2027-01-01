import sys, glob
from PIL import Image, ImageDraw
S = sys.argv[1]
paires = (('Course', 'A_Loup_Run', 'M2M_Run', True), ('Morsure', 'A_Loup_Attack_Bite', 'M2M_Bite', False), ('Mort', 'A_Loup_Death', 'M2M_Death', False))
L = {n: [Image.open(f).convert('RGBA') for f in sorted(glob.glob(f'{S}/work/r/{n}_*.png'))] for p in paires for n in p[1:3]}
def fond(im):
    b = Image.new('RGBA', im.size, (178, 178, 184, 255)); b.alpha_composite(im); return b.convert('RGB')
T = 96   # pas de 1/15 s, 6,4 s en boucle
images, planche = [], Image.new('RGB', (480 * 6, 360 * 6), 'white')
for t in range(T):
    c = Image.new('RGB', (960, 1080), 'white')
    for j, (titre, a, b, boucle) in enumerate(paires):
        for i, n in enumerate((a, b)):
            l = L[n]; k = t % len(l) if boucle else min(t % 48, len(l) - 1)
            im = fond(l[k]); ImageDraw.Draw(im).text((10, 10), f'{titre} - {"ACTUEL" if i == 0 else "RENARD (Mesh2Motion)"}', fill=(0, 0, 0))
            c.paste(im, (i * 480, j * 360))
    images.append(c)
images[0].save(f'{S}/comparaison.gif', save_all=True, append_images=images[1:], duration=67, loop=0)
noms = [n for p in paires for n in p[1:3]]
for j, n in enumerate(noms):
    for i in range(6): planche.paste(fond(L[n][int(i * (len(L[n]) - 1) / 5)]), (i * 480, j * 360))
planche.resize((1440, 1080)).save(f'{S}/planche.png')

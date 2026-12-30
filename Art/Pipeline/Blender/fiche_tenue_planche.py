import sys
from PIL import Image
W, dest = sys.argv[1:3]
def bg(p):
    im = Image.open(p).convert('RGBA'); b = Image.new('RGBA', im.size, (190, 190, 195, 255)); b.alpha_composite(im); return b.convert('RGB')
for g, lignes in (('repos', ('a', 'b')), ('poses', ('c', 'd'))):
    c = Image.new('RGB', (4000, 1000 * len(lignes)), (190, 190, 195))
    for j, l in enumerate(lignes):
        for i in range(4): c.paste(bg(f'{W}/tn_{l}{i}.png'), (i * 1000, j * 1000))
    c.resize((2400, 600 * len(lignes))).save(f'{dest}/08_tenue_{g}.png')

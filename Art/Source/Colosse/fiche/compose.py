# Planche sans plumes : dessin d'origine, seules les zones a plumes sont remplacees (python -I compose.py)
from PIL import Image, ImageDraw, ImageFilter
def ouvre(p): return Image.open(p).convert('RGB').resize((1024, 1024))
def poly(pts, flou=1.5):
    m = Image.new('L', (1024, 1024)); ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(flou))
blanc = Image.new('RGB', (1024, 1024), 'white')
zones = {
  'face': {'tete': [(548,72),(556,55),(575,25),(600,0),(640,0),(640,150),(580,150),(575,120),(568,100),(556,82)],
           'epaule': [(551,196),(566,168),(590,150),(665,150),(705,235),(705,320),(630,345),(585,300)]},
  'dos':  {'tete': [],
           'epaule': [(300,185),(330,150),(420,150),(455,172),(478,200),(455,265),(430,320),(380,345),(320,300)]},
}
for n, z in zones.items():
    im = ouvre(f'01_{n}.png')
    im.paste(ouvre(f'03_{n}.png'), (0, 0), poly(z['epaule']))
    if z['tete']: im.paste(blanc, (0, 0), poly(z['tete'], 0.6))
    else: im.paste(ouvre(f'03_{n}.png'), (0, 0), poly([(340,0),(466,0),(474,90),(478,150),(440,158),(340,120)]))
    if n == 'face':
        im.paste(blanc, (0, 0), poly([(589,130),(672,130),(672,168),(589,168)], 0.6))
        im.paste(blanc, (0, 0), poly([(682,190),(722,190),(722,232),(708,232),(682,210)], 0.6))
    im.save(f'05_{n}.png')

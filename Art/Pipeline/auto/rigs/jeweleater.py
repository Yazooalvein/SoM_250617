import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Jewel Eater v1 (boss taupe 1,6 m de haut, ~3,2 m de long, regarde -Y). Mesures (tranches z du low) : corps z 0.2-1.4 (dos a piques jusqu'a 1.55), y -1.4 (museau) a +1.2 (croupe) ;
# grosses pattes-griffes devant (x +/- 1.0-1.5, y ~ -1.6, z 0-0.3) ; pattes arriere cachees sous la fourrure (y ~ +0.9). Memes noms d'os que le Loup (chaines pattes_av / pattes_ar).
bones = ['os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)',
 'os_("body", (0, 0.1, 0.65), (0, 0.3, 0.65), "root", deform=False)',
 'os_("body_squash", (0, 0.1, 0.25), (0, 0.1, 1.15), "body")',
 'os_("neck", (0, -0.6, 0.75), (0, -0.9, 0.7), "body")',
 'os_("head", (0, -0.9, 0.7), (0, -1.45, 0.55), "neck")',
 'os_("tail1", (0, 1.0, 0.7), (0, 1.35, 0.55), "body")']
for s, c in ((1, "l"), (-1, "r")):
    bones += [
     f'os_("leg_f{c}_up", ({0.7 * s}, -0.6, 0.72), ({0.95 * s}, -0.9, 0.35), "body")',
     f'os_("leg_f{c}_lo", ({0.95 * s}, -0.9, 0.35), ({1.1 * s}, -1.35, 0.1), "leg_f{c}_up")',
     f'os_("leg_b{c}_up", ({0.6 * s}, 0.8, 0.65), ({0.75 * s}, 0.85, 0.3), "body")',
     f'os_("leg_b{c}_lo", ({0.75 * s}, 0.85, 0.3), ({0.8 * s}, 0.95, 0.05), "leg_b{c}_up")']
write("JewelEater", "Jewel Eater v1 : regarde -Y, quadrupede. Skin auto. cou/tete, queue, pattes avant (griffes) et arriere 2 segments.", bones, (), "", "body_squash", auto=True)

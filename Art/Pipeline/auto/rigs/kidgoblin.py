import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Kid Goblin v1 (humanoide bipede, regarde -Y, +X = sa gauche). Centre du corps cx = 0.075 (le maillage TRELLIS n'est pas centre : lance dans la main droite).
# Mesures (tranches z du low 1,1 m) : pieds z 0-0.2 a cx +/- 0.17 ; bassin ~0.33 ; torse 0.45-0.62 ; tete 0.62-1.1 (oreilles jusqu'a 1.1) ; mains ~0.3 a cx +/- 0.34.
cx = 0.075
bones = ['os_("root", (%s, 0, 0), (%s, 0.3, 0), deform=False)' % (cx, cx),
 'os_("body", (%s, 0, 0.33), (%s, 0, 0.45), "root", deform=False)' % (cx, cx),
 'os_("body_squash", (%s, 0, 0.33), (%s, 0, 0.62), "body")' % (cx, cx),
 'os_("head", (%s, 0, 0.62), (%s, -0.03, 0.9), "body")' % (cx, cx),
 'os_("jaw", (%s, -0.08, 0.68), (%s, -0.2, 0.66), "head")' % (cx, cx)]
for s, c in ((1, "l"), (-1, "r")):
    bones += [
     f'os_("ear_{c}", ({cx + 0.1 * s}, 0, 0.92), ({cx + 0.14 * s}, 0, 1.08), "head")',
     f'os_("arm_up_{c}", ({cx + 0.2 * s}, 0, 0.57), ({cx + 0.3 * s}, 0, 0.43), "body")',
     f'os_("arm_lo_{c}", ({cx + 0.3 * s}, 0, 0.43), ({cx + 0.34 * s}, -0.04, 0.29), "arm_up_{c}")',
     f'os_("leg_up_{c}", ({cx + 0.12 * s}, 0, 0.33), ({cx + 0.15 * s}, 0, 0.17), "body")',
     f'os_("leg_lo_{c}", ({cx + 0.15 * s}, 0, 0.17), ({cx + 0.17 * s}, 0, 0.05), "leg_up_{c}")',
     f'os_("foot_{c}", ({cx + 0.17 * s}, 0, 0.05), ({cx + 0.17 * s}, -0.14, 0.02), "leg_lo_{c}")']
write("KidGoblin", "Kid Goblin v1 : regarde -Y, 2 pieds. Skin auto. head+jaw, oreilles, bras 2 segments, jambes 2 segments + pieds.", bones, (), "", "body_squash", auto=True)

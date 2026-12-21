import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Chobin Hood v1 (rongeur archer humanoide 1 m, regarde -Y, +X = sa gauche). Centre du corps cx = -0.06 (maillage TRELLIS non centre).
# Mesures (tranches z du low) : pieds z 0-0.12 ; bassin ~0.30 ; torse 0.35-0.62 ; tete 0.62-0.9 ; oreilles jusqu'a 1.0 ; arc tenu devant (y jusqu'a -0.34) ; queue derriere (y jusqu'a +0.38, z 0.1-0.35).
cx = -0.06
bones = ['os_("root", (%s, 0, 0), (%s, 0.3, 0), deform=False)' % (cx, cx),
 'os_("body", (%s, 0, 0.30), (%s, 0, 0.42), "root", deform=False)' % (cx, cx),
 'os_("body_squash", (%s, 0, 0.30), (%s, 0, 0.60), "body")' % (cx, cx),
 'os_("head", (%s, 0, 0.60), (%s, -0.03, 0.84), "body")' % (cx, cx),
 'os_("tail1", (%s, 0.08, 0.28), (%s, 0.20, 0.22), "body")' % (cx, cx),
 'os_("tail2", (%s, 0.20, 0.22), (%s, 0.32, 0.20), "tail1")' % (cx, cx),
 'os_("tail3", (%s, 0.32, 0.20), (%s, 0.42, 0.26), "tail2")' % (cx, cx)]
for s, c in ((1, "l"), (-1, "r")):
    bones += [
     f'os_("ear_{c}", ({cx + 0.09 * s}, 0, 0.82), ({cx + 0.12 * s}, 0, 1.0), "head")',
     f'os_("arm_up_{c}", ({cx + 0.17 * s}, 0, 0.56), ({cx + 0.22 * s}, -0.04, 0.42), "body")',
     f'os_("arm_lo_{c}", ({cx + 0.22 * s}, -0.04, 0.42), ({cx + 0.24 * s}, -0.16, 0.36), "arm_up_{c}")',
     f'os_("leg_up_{c}", ({cx + 0.09 * s}, 0, 0.30), ({cx + 0.10 * s}, 0, 0.16), "body")',
     f'os_("leg_lo_{c}", ({cx + 0.10 * s}, 0, 0.16), ({cx + 0.10 * s}, 0, 0.05), "leg_up_{c}")',
     f'os_("foot_{c}", ({cx + 0.10 * s}, 0, 0.05), ({cx + 0.10 * s}, -0.12, 0.02), "leg_lo_{c}")']
write("ChobinHood", "Chobin Hood v1 : regarde -Y, 2 pieds. Skin auto. head, oreilles, queue 3 segments, bras 2 segments, jambes 2 segments + pieds.", bones, (), "", "body_squash", auto=True)

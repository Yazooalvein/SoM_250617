import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Lullabud v1 (plante carnivore enracinee 0,9 m, regarde -Y). Mesures (tranches z du low) : racines/pied z 0-0.1 (x +/- 0.23) ; tige etroite z 0.1-0.35 ;
# feuilles ~z 0.2-0.3 (x +/- 0.3) ; fleur-tete = disque plat tourne vers -Y, centre z ~0.55, rayon ~0.33, epaisseur y 0.3.
# La tete est un os "simple" avec canal gonfle (echelle uniforme) : elle grossit quand elle attaque.
bones = ['os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)',
 'os_("body", (0, 0, 0.1), (0, 0, 0.2), "root", deform=False)',
 'os_("body_squash", (0, 0, 0.03), (0, 0, 0.2), "body")',
 'os_("stem2", (0, 0, 0.2), (0, 0, 0.38), "body_squash")',
 'os_("head", (0, -0.02, 0.55), (0, -0.02, 0.82), "stem2")']
for s, c in ((1, "l"), (-1, "r")):
    bones.append(f'os_("leaf_{c}", ({0.06 * s}, 0, 0.2), ({0.30 * s}, 0, 0.26), "body_squash")')
write("Lullabud", "Lullabud v1 : plante enracinee, regarde -Y. Skin auto. tige 2 segments, tete (fleur) avec echelle, 2 feuilles.", bones, (), "", "body_squash", auto=True)

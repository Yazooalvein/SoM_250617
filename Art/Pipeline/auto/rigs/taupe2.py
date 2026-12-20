import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Taupe v2 : tete + machoire, crete 2 segments, bras 2 segments (bras-avant-bras/griffes), pieds
bones=['os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)',
'os_("body", (0, 0, 0.3), (0, 0, 0.5), "root", deform=False)',
'os_("body_squash", (0, 0.0, 0.3), (0, 0.0, 0.62), "body")',
'os_("head", (0, 0.0, 0.62), (0, -0.04, 0.82), "body")',
'os_("jaw", (0, -0.1, 0.62), (0, -0.23, 0.6), "head")',
'os_("crest1", (0, 0.12, 0.7), (0, 0.18, 0.8), "head")',
'os_("crest2", (0, 0.18, 0.8), (0, 0.22, 0.92), "crest1")']
for s,c in ((1,"l"),(-1,"r")):
    bones.append(f'os_("arm_up_{c}", ({0.17*s}, 0.0, 0.56), ({0.22*s}, -0.02, 0.34), "body")')
    bones.append(f'os_("arm_lo_{c}", ({0.22*s}, -0.02, 0.34), ({0.26*s}, -0.04, 0.1), "arm_up_{c}")')
    bones.append(f'os_("foot_{c}", ({0.1*s}, 0.0, 0.3), ({0.12*s}, -0.08, 0.02), "body")')
write("Taupe","Taupe v2 : regarde -Y, debout sur 2 pieds. Skin auto. head+jaw, crete 2 segments, bras 2 segments, pieds.",bones,(),"", "body_squash", auto=True)

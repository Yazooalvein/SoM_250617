import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Loup v2 (20/12) : cou + tete + machoire, oreilles, queue 3 segments, pattes 2 segments (hanche-genou-patte)
bones=['os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)',
'os_("body", (0, 0, 0.45), (0, 0.2, 0.45), "root", deform=False)',
'os_("body_squash", (0, 0.05, 0.3), (0, 0.05, 0.62), "body")',
'os_("neck", (0, -0.2, 0.62), (0, -0.3, 0.72), "body")',
'os_("head", (0, -0.3, 0.72), (0, -0.52, 0.7), "neck")',
'os_("jaw", (0, -0.38, 0.66), (0, -0.55, 0.62), "head")',
'os_("tail1", (0, 0.3, 0.54), (0, 0.4, 0.52), "body")',
'os_("tail2", (0, 0.4, 0.52), (0, 0.5, 0.5), "tail1")',
'os_("tail3", (0, 0.5, 0.5), (0, 0.56, 0.47), "tail2")']
for s,c in ((1,"l"),(-1,"r")):
    bones.append(f'os_("ear_{c}", ({0.1*s}, -0.34, 0.78), ({0.15*s}, -0.36, 0.9), "head")')
    for nm,y,x in (("f",-0.19,0.13),("b",0.3,0.14)):
        bones.append(f'os_("leg_{nm}{c}_up", ({x*s}, {y}, 0.42), ({(x+0.01)*s}, {y}, 0.22), "body")')
        bones.append(f'os_("leg_{nm}{c}_lo", ({(x+0.01)*s}, {y}, 0.22), ({(x+0.02)*s}, {y}, 0.02), "leg_{nm}{c}_up")')
write("Loup","Loup v2 : regarde -Y, gauche = +X. Skin auto. cou/tete/machoire, oreilles, queue 3 segments, pattes 2 segments.",bones,(),"", "body_squash", auto=True)

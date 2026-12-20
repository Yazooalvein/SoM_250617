import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Boss2 v2 : torse + face, 6 pattes a 2 segments, bras cristallins (faux) a 3 segments sous une epaule non deformante
bones=['os_("root", (0, 0, 0), (0, 0.4, 0), deform=False)',
'os_("body", (0, 0, 0.7), (0, 0, 1.0), "root", deform=False)',
'os_("torso", (0, 0, 0.45), (0, 0, 1.2), "body")',
'os_("face", (0, -0.35, 0.95), (0, -0.66, 0.95), "torso")']
for s,c in ((1,"l"),(-1,"r")):
    for nm,y in (("f",-0.45),("m",0.1),("b",0.55)):
        bones.append(f'os_("leg_{nm}{c}_up", ({0.35*s}, {y}, 0.65), ({0.48*s}, {y}, 0.38), "body")')
        bones.append(f'os_("leg_{nm}{c}_lo", ({0.48*s}, {y}, 0.38), ({0.65*s}, {y}, 0.02), "leg_{nm}{c}_up")')
    bones.append(f'os_("shoulder_{c}", ({0.4*s}, -0.15, 1.05), ({0.5*s}, -0.16, 1.1), "body", deform=False)')
    bones.append(f'os_("scythe1_{c}", ({0.4*s}, -0.15, 1.05), ({0.55*s}, -0.17, 1.15), "shoulder_{c}")')
    bones.append(f'os_("scythe2_{c}", ({0.55*s}, -0.17, 1.15), ({0.7*s}, -0.18, 1.25), "scythe1_{c}")')
    bones.append(f'os_("scythe3_{c}", ({0.7*s}, -0.18, 1.25), ({0.85*s}, -0.2, 1.35), "scythe2_{c}")')
write("Boss2","Boss2 v2 : regarde -Y. Skin auto. torso+face, 6 pattes a 2 segments (pattes_av/mi/ar), faux 3 segments (faux) sous shoulder_* non deformant.",bones,(),"","torso",auto=True)

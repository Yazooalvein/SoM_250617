import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
# Chauvesouris v2 (maillage TRELLIS 20/12, ailes en V vers le haut, tete ronde) : torse + tete + machoire, oreilles, ailes 2 segments + membrane, pattes pendantes, queue 2 segments
bones=['os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)',
'os_("body", (0, 0, 0.33), (0, 0, 0.5), "root", deform=False)',
'os_("torso", (0, 0.0, 0.2), (0, 0.0, 0.46), "body")',
'os_("head", (0, -0.04, 0.36), (0, -0.14, 0.36), "torso")',
'os_("jaw", (0, -0.1, 0.3), (0, -0.16, 0.28), "head")',
'os_("tail1", (0, 0.06, 0.2), (0, 0.14, 0.17), "torso")',
'os_("tail2", (0, 0.14, 0.17), (0, 0.21, 0.14), "tail1")']
for s,c in ((1,"l"),(-1,"r")):
    bones.append(f'os_("ear_{c}", ({0.07*s}, -0.03, 0.45), ({0.1*s}, -0.03, 0.57), "head")')
    bones.append(f'os_("wing1_{c}", ({0.15*s}, 0.0, 0.38), ({0.3*s}, 0.0, 0.6), "torso")')
    bones.append(f'os_("wing2_{c}", ({0.3*s}, 0.0, 0.6), ({0.42*s}, 0.0, 0.8), "wing1_{c}")')
    bones.append(f'os_("mem_{c}", ({0.3*s}, 0.0, 0.5), ({0.4*s}, 0.0, 0.14), "wing1_{c}")')
    bones.append(f'os_("leg_{c}", ({0.08*s}, -0.05, 0.2), ({0.09*s}, -0.08, 0.02), "torso")')
write("Chauvesouris","Chauvesouris v2 : regarde -Y. Skin auto. torso, head+jaw, oreilles, ailes en V (wing1/wing2) + membrane (mem), pattes pendantes, queue 2 segments.",bones,(),"", "torso", auto=True)

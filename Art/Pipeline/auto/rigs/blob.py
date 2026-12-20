import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkrig import write
bones=['os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)',
'os_("body", (0, 0, 0.1), (0, 0, 0.3), "root", deform=False)',
'os_("body_squash", (0, 0, 0.02), (0, 0, 0.6), "body")',
'os_("top", (0, 0, 0.32), (0, 0, 0.62), "body")']
weights='''
wt = cl((z - 0.3) / 0.25)
if wt > 0: w["top"] = wt
'''
write("Blob","Blob : body_squash porte tout l'ecrasement (hop, ecrasement), top = sommet du dome (os simple, ressort de gelee).",bones,("body_squash","top"),weights,"body_squash")

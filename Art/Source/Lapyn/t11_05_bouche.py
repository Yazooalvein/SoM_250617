# T11 etape 5 -- ouvrir la bouche de Lapyn (mesh low uniquement) pour un os de machoire
#   1. Fente : courbe z = ZC(x) dans la zone avant (|x| < COIN, y < Y_AVANT) ; la courbe passe SOUS le croc
#      (|x| < 0,035) pour qu'il reste sur la levre du haut. Les aretes coupees sont scindees a la courbe,
#      reliees dans chaque face, puis separees (split) : levre du haut / levre du bas.
#   2. Cavite : eventail de triangles des bords de la fente vers un point au fond de la bouche,
#      materiau a part M_Lapyn_Bouche (couleur unie, aucun rebake de la texture principale).
#   Mesures (t11_01 + profil avant) : pli des levres z ~ 0,25 entre |x| 0,06 et 0,14 ; croc |x| < 0,04, bas ~ 0,20.
# Usage : run_in_blender.py --blend SK_Lapyn_T10_final.blend t11_05_bouche.py -- <blend_sortie>
import bpy, bmesh, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
Z_PLI, Z_CROC, COIN, Y_AVANT = 0.252, 0.198, 0.15, -0.30
FOND = Vector((0.0, -0.27, 0.225))                 # fond de la cavite (~15 cm derriere les levres)

def lisse(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def zc(x):                                         # courbe de coupe : descend sous le croc au centre
    return Z_CROC + (Z_PLI - Z_CROC) * lisse(0.035, 0.065, abs(x))
def zone(co):
    return co.y < Y_AVANT and abs(co.x) < COIN

lo = bpy.data.objects["SK_Lapyn"]
bm = bmesh.new(); bm.from_mesh(lo.data)
dl = bm.verts.layers.deform.verify()             # avant toute reference : ajouter une couche invalide les sommets
f = lambda v: v.co.z - zc(v.co.x)

# 1a. scinder les aretes qui traversent la courbe dans la zone avant
nouveaux = set()
for e in [e for e in bm.edges]:
    a, b = e.verts
    if not (zone(a.co) and zone(b.co)): continue
    fa, fb = f(a), f(b)
    if fa * fb >= 0 or abs(fa - fb) < 1e-9: continue
    _, v = bmesh.utils.edge_split(e, a, fa / (fa - fb))
    nouveaux.add(v)
# sommets deja sur la courbe
for v in bm.verts:
    if zone(v.co) and abs(f(v)) < 1e-5: nouveaux.add(v)
# 1b. relier les nouveaux sommets dans chaque face
bmesh.ops.connect_verts(bm, verts=list(nouveaux))
coupe = [e for e in bm.edges if e.verts[0] in nouveaux and e.verts[1] in nouveaux and len(e.link_faces) == 2]
# 1c. ouvrir la fente (les extremites aux coins restent soudees)
bmesh.ops.split_edges(bm, edges=coupe)

# 1d. cote de chaque sommet de la fente (les copies haut/bas ont la meme position) :
#     lu sur le centre des faces voisines -> groupe "levre_bas" (lu puis retire par t11_02_rig.py)
bords = [e for e in bm.edges if e.is_boundary and zone(e.verts[0].co) and zone(e.verts[1].co)]
fente = {v for e in bords for v in e.verts}
bas = []
for v in fente:
    cs = [fc.calc_center_median() for fc in v.link_faces]
    d = sum(c.z - zc(c.x) for c in cs) / max(1, len(cs))
    if d < 0: bas.append(v)
gb = lo.vertex_groups.get("levre_bas") or lo.vertex_groups.new(name="levre_bas")
for v in bas: v[dl][gb.index] = 1.0

# 2. cavite : eventail depuis les bords libres de la fente
mat = bpy.data.materials.get("M_Lapyn_Bouche") or bpy.data.materials.new("M_Lapyn_Bouche")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.09, 0.015, 0.05, 1)   # violet-rouge sombre
bsdf.inputs["Roughness"].default_value = 0.55
mat.diffuse_color = (0.25, 0.04, 0.12, 1)                  # couleur d affichage (rendus Workbench de controle)
if mat.name not in lo.data.materials: lo.data.materials.append(mat)
mi = list(lo.data.materials).index(mat)
c = bm.verts.new(FOND)
uv = bm.loops.layers.uv.active
cav = []
for e in bords:
    a, b = e.verts
    try: fc = bm.faces.new((a, b, c))
    except ValueError: continue
    if fc.normal.y > 0: fc.normal_flip()          # tournee vers l'avant (visible bouche ouverte)
    fc.material_index = mi
    for l in fc.loops:                             # UV planaires dans un petit coin (materiau a part)
        l[uv].uv = (0.002 + (l.vert.co.x + 0.2) * 0.02, 0.002 + (l.vert.co.z - 0.1) * 0.02)
    cav.append(fc)
bm.to_mesh(lo.data); lo.data.update()
tris = sum(len(p.vertices) - 2 for p in lo.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "sommets_coupe": len(nouveaux), "fente": len(fente), "levre_bas": len(bas), "aretes_fendues": len(coupe),
    "bords_fente": len(bords), "faces_cavite": len(cav), "tris_total": tris, "materiaux": [m.name for m in lo.data.materials]}))

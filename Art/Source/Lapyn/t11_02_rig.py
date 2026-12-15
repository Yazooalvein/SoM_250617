# T11 etape 2 -- squelette simple de Lapyn (tete seule, pas d'humanoide) + skinning
#   Os : root (sol, non deformant) > body (mouvement du corps : deplacement + rotation, non deformant, JAMAIS d'echelle)
#        body > body_squash (deforme la masse de la tete ; porte l'ecrasement / etirement)
#        body > ear_01..03_l / ear_01..03_r (chaines suivant l'axe de chaque oreille)
#        body > tail (queue = piece separee, rigide a 100 %)
#   Les appendices dependent de body et pas de body_squash : ils n'heritent pas d'une echelle non uniforme
#   (cisaillement, mal gere par l'export FBX / UE) ; anim_build.py les deplace avec la surface ecrasee.
#   Lapyn regarde -Y (queue en +Y) : sa gauche = +X -> suffixes _l en X positif.
#   L'axe des oreilles est mesure sur le mesh (centroide de chaque oreille par tranche de hauteur).
#   Skinning : chaleur des os (ARMATURE_AUTO), puis queue forcee a 100 % sur l'os tail,
#   oreilles attenuees sous leur base (surplus -> body_squash), root et body non deformants, normalisation a 4 influences.
#   SK_Lapyn_high n'est pas rigge (source de bake uniquement).
#   jaw (body > jaw) : levre du bas, sur le mesh ouvert par t11_05_bouche.py.
# Usage : run_in_blender.py --blend SK_Lapyn_T11_02_bouche.blend t11_02_rig.py -- <blend_sortie>
import bpy, bmesh, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
# machoire (bouche ouverte par t11_05_bouche.py : memes constantes de coupe)
JAW_HEAD, JAW_TAIL = (0, -0.16, 0.235), (0, -0.40, 0.17)
Z_PLI, Z_CROC = 0.252, 0.198
lo = bpy.data.objects["SK_Lapyn"]
me = lo.data
# sommets bas de la fente, marques par t11_05_bouche.py ; le groupe n'est pas un os -> retire
LEVRE_BAS = set()
if "levre_bas" in lo.vertex_groups:
    gi = lo.vertex_groups["levre_bas"].index
    LEVRE_BAS = {v.index for v in me.vertices for x in v.groups if x.group == gi and x.weight > 0.5}
    lo.vertex_groups.remove(lo.vertex_groups["levre_bas"])

# --- ilots : queue = petit ilot
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen, ilots = set(), []
for v in bm.verts:
    if v.index in seen: continue
    pile, ile = [v], []
    seen.add(v.index)
    while pile:
        a = pile.pop(); ile.append(a.index)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen: seen.add(b.index); pile.append(b)
    ilots.append(ile)
ilots.sort(key=len)
queue = set(ilots[0])
tete = [me.vertices[i].co for i in ilots[-1]]
qco = [me.vertices[i].co for i in queue]

# --- axe de l'oreille gauche (x > 0), par tranches
def centre(z0, z1, cote):
    pts = [c for c in tete if z0 <= c.z < z1 and c.x * cote > 0.15]
    return sum(pts, Vector()) / len(pts)
zt = max(c.z for c in tete)
pts_l = [centre(z, z + 0.04, 1) for z in (0.70, 0.83, 0.96)]
tip = sum((c for c in tete if c.z > zt - 0.03 and c.x > 0), Vector()) / len([c for c in tete if c.z > zt - 0.03 and c.x > 0])
base = pts_l[0] - (pts_l[1] - pts_l[0]) * 0.8     # prolonge vers le crane
chaine_l = [base, pts_l[1] * 0.5 + pts_l[0] * 0.5, pts_l[2], tip]

# --- armature
arm_data = bpy.data.armatures.new("SKEL_Lapyn")
arm = bpy.data.objects.new("Armature_Lapyn", arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
for o in bpy.context.selected_objects: o.select_set(False)
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, connect=False):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]; b.use_connect = connect
    return b
os_("root", (0, 0, 0), (0, 0.15, 0))                          # au sol, pointe vers l'arriere comme un root UE
os_("body", (0, 0, 0.12), (0, 0, 0.52), "root")
os_("body_squash", (0, 0, 0.12), (0, 0, 0.52), "body")
for cote, s in (("l", 1), ("r", -1)):
    pts = [Vector((p.x * s, p.y, p.z)) for p in chaine_l]
    for i in range(3):
        b = os_(f"ear_0{i+1}_{cote}", pts[i], pts[i + 1],
                "body" if i == 0 else f"ear_0{i}_{cote}", connect=i > 0)
        b.align_roll(Vector((0, -1, 0)))      # Z local vers l'avant des deux cotes : rotation X = pli avant/arriere symetrique
qc = sum(qco, Vector()) / len(qco)
os_("tail", (0, qc.y - 0.08, qc.z), (0, qc.y + 0.12, qc.z), "body")
# machoire : charniere dans la tete derriere les coins de la bouche, pointe vers le menton
j = os_("jaw", JAW_HEAD, JAW_TAIL, "body")
j.align_roll(Vector((0, 0, -1)))                             # X local = +X monde : rotation X positive = ouverture (verifie)
j.use_deform = False                                         # hors calcul de chaleur ; poids poses a la main plus bas
eb["root"].use_deform = False                                # root UE : ne porte aucun poids
eb["body"].use_deform = False                                # mouvement seul ; la masse est sur body_squash
bpy.ops.object.mode_set(mode="OBJECT")

# --- skinning par chaleur
for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")

# queue rigide : 100 % tail, rien d'autre
for g in lo.vertex_groups:
    g.remove(list(queue))
lo.vertex_groups["tail"].add(list(queue), 1.0, "REPLACE")
# tete : aucun poids sur tail
lo.vertex_groups["tail"].remove([i for i in range(len(me.vertices)) if i not in queue])

# oreilles : la chaleur deborde sur le crane -> attenuation sous la base de chaque oreille
#   t = projection sur l'axe base->milieu ; poids x0 a t <= -FONDU, x1 a t >= +FONDU
FONDU = 0.05
MASSE = "body_squash"
G = {g.name: g for g in lo.vertex_groups}
for cote, s in (("l", 1), ("r", -1)):
    b0 = Vector((chaine_l[0].x * s, chaine_l[0].y, chaine_l[0].z))
    d = (Vector((chaine_l[1].x * s, chaine_l[1].y, chaine_l[1].z)) - b0).normalized()
    for v in me.vertices:
        if v.index in queue: continue
        t = (v.co - b0).dot(d)
        f = min(1.0, max(0.0, (t + FONDU) / (2 * FONDU)))
        f = f * f * (3 - 2 * f)
        for i in (1, 2, 3):
            g = G[f"ear_0{i}_{cote}"]
            try: w = g.weight(v.index)
            except RuntimeError: continue
            if w * f > 1e-4: g.add([v.index], w * f, "REPLACE")
            else: g.remove([v.index])
            G[MASSE].add([v.index], w * (1 - f), "ADD")         # le poids retire revient a la masse

# normalisation : le reste va a la masse ; 4 influences max
def normaliser():
    for v in me.vertices:
        gs = sorted(((x.group, x.weight) for x in v.groups if x.weight > 1e-4), key=lambda x: -x[1])
        for gi, _ in gs[4:]: lo.vertex_groups[gi].remove([v.index])
        gs = gs[:4]
        tot = sum(w for _, w in gs)
        if tot < 1e-4:
            G[MASSE].add([v.index], 1.0, "REPLACE"); continue
        for gi, w in gs: lo.vertex_groups[gi].add([v.index], w / tot, "REPLACE")
normaliser()
if "root" in G: lo.vertex_groups.remove(G["root"])

# machoire : champ de poids sur la levre du bas et le menton (sous la courbe de coupe, a l'avant)
#   coins de la bouche moins ouverts que le centre ; fond de la cavite partage 50/50 avec body_squash.
#   Les sommets de la fente existent en double (haut / bas, meme position) : le cote se lit
#   sur les voisins (au-dessus ou au-dessous de la courbe).
arm_data.bones["jaw"].use_deform = True
gj = lo.vertex_groups.new(name="jaw")
def lisse(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def zc(x): return Z_CROC + (Z_PLI - Z_CROC) * lisse(0.035, 0.065, abs(x))
from collections import Counter
mi_bouche = next((i for i, m in enumerate(me.materials) if m and m.name == "M_Lapyn_Bouche"), None)
cnt = Counter(v for p in me.polygons if p.material_index == mi_bouche for v in p.vertices) if mi_bouche is not None else Counter()
fond = cnt.most_common(1)[0][0] if cnt else None          # sommet commun a toutes les faces de cavite
def en_dessous(i):
    co = me.vertices[i].co
    d = co.z - zc(co.x)
    if abs(d) > 1e-4: return d < 0
    return i in LEVRE_BAS                                     # sommet de la fente : cote marque a la decoupe
nb_jaw = 0
for v in me.vertices:
    if v.index in queue: continue
    co = v.co
    if v.index == fond: w = 0.5
    elif v.index in LEVRE_BAS:                              # bord de la levre du bas : suit la machoire en entier
        w = 1 - lisse(0.09, 0.20, abs(co.x))
    elif co.y < -0.18 and en_dessous(v.index):
        w = lisse(-0.20, -0.33, co.y) * lisse(0.04, 0.14, co.z) * (1 - lisse(0.09, 0.20, abs(co.x)))
    else: continue
    if w < 1e-3: continue
    for x in v.groups:
        if x.group != gj.index: lo.vertex_groups[x.group].add([v.index], x.weight * (1 - w), "REPLACE")
    gj.add([v.index], w, "REPLACE"); nb_jaw += 1
G = {g.name: g for g in lo.vertex_groups}
normaliser()

# --- controles
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
max_inf = max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices)
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones],
    "chaine_oreille_l": [[round(c, 3) for c in p] for p in chaine_l],
    "tail": [round(qc.y, 3), round(qc.z, 3)],
    "sommets_jaw": nb_jaw, "sommets_sans_poids": sans_poids, "influences_max": max_inf, "sommets_par_os": par_os}))

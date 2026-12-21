# Pipeline art SoM -- construction des clips d'animation d'une creature depuis un fichier JSON
#
# Principe : les clips sont decrits en canaux SEMANTIQUES, dans l'espace de l'armature, pas en
# rotations locales d'os (qui dependent du roll de chaque os). Le script convertit en pose locale,
# ajoute le suivi d'inertie des appendices, garde la creature au-dessus du sol, et cree une Action
# Blender par clip (cle a chaque frame, pret pour l'export FBX).
#
# Convention : la creature regarde -Y (avant), +Z = haut, +X = sa gauche.
# Canaux (valeurs par defaut = 0, sauf ecrasement = 1) :
#   os "corps" (racine du mouvement) :
#     haut (m), avant (m), cote (m, + = gauche)
#     tangage (deg, + = nez vers le bas), roulis (deg, + = tombe sur sa droite), lacet (deg, + = tourne a gauche)
#     ecrasement (facteur vertical, volume conserve : 0,8 = ecrase, 1,2 = etire) ; ancre au sol :
#       le bas de la creature reste a la hauteur 'haut', l'excedent s'etale sur les cotes
#   chaines symetriques (oreilles) : pli (deg, + = vers l'avant), ecart (deg, + = vers l'exterieur),
#     reparti sur la chaine selon "repartition" (surchargeable par clip : {"repartition": {"oreilles": [...]}}, ex. pointes
#     plus pliees pour des oreilles molles) ; pli_l / pli_r / ecart_l / ecart_r s'ajoutent d'un seul cote
#   os simples : pli, lacet, ouverture (deg ; ouverture = rotation X locale, + = ouvre, ex. jaw)
#
# Cles : {"f": frame, "<canal>": valeur, "interp": "doux"|"lin"|"sortie"|"entree"} ; "interp" regle
# le segment qui ARRIVE sur la cle (doux = ease in-out par defaut).
# Suivi : ressorts amortis (chaines : ecart <- acceleration verticale, pli <- acceleration avant ;
# os simples : pli <- acceleration verticale), excites par le mouvement du corps ;
# les boucles sont simulees sur 3 cycles et le dernier est garde (raccord propre).
#
# Usage : run_in_blender.py --blend <rig.blend> anim_build.py -- <spec.json> <blend_sortie>
import bpy, json, math, sys
from mathutils import Matrix, Vector, Euler

spec_path, out = sys.argv[sys.argv.index("--") + 1:][:2]
spec = json.load(open(spec_path, encoding="utf-8"))
arm = bpy.data.objects[spec["armature"]]
mesh = bpy.data.objects[spec["mesh"]]
FPS = spec.get("fps", 30)
bpy.context.scene.render.fps = FPS
corps = spec["corps"]                                  # os du mouvement (ex. body) : deplacement + rotation, jamais d'echelle
masse = spec.get("masse", corps)                       # os qui porte l'ecrasement (ex. body_squash, enfant de corps)
# appendices enfants de corps (non connectes) : suivent la surface ecrasee par un decalage de position
appendices = [d_["os_l"][0] for d_ in spec.get("chaines", {}).values()] + [d_["os_r"][0] for d_ in spec.get("chaines", {}).values()] + list(spec.get("simples", {}).values())
chaines = spec.get("chaines", {})                      # {"oreilles": {"os_l": [...], "os_r": [...], "repartition": [...], "suivi": {...}}}
simples = spec.get("simples", {})                      # {"machoire": "jaw", "queue": "tail"}
suivis_simples = spec.get("suivis_simples", {})        # {"queue": {"raideur":..., "amorti":..., "gain":...}}

def ease(t, mode):
    if mode == "lin": return t
    if mode == "sortie": return 1 - (1 - t) ** 2       # part vite, arrive doucement
    if mode == "entree": return t * t                  # part doucement, arrive vite (impact)
    return t * t * (3 - 2 * t)

def courbe(cles, canal, defaut):
    pts = [(k["f"], k[canal], k.get("interp", "doux")) for k in cles if canal in k]
    def val(f):
        if not pts: return defaut
        if f <= pts[0][0]: return pts[0][1]
        for (f0, v0, _), (f1, v1, m) in zip(pts, pts[1:]):
            if f0 <= f <= f1:
                return v0 + (v1 - v0) * ease((f - f0) / max(1e-9, f1 - f0), m)
        return pts[-1][1]
    return val

R = math.radians
def rot_arm(tangage=0, roulis=0, lacet=0, pli=0, ecart=0, cote=1):
    # rotations dans l'espace armature ; pli = autour de -X ... + = pointe vers l'avant (-Y)
    m = Matrix.Rotation(R(lacet), 4, "Z") @ Matrix.Rotation(R(-roulis), 4, "Y") @ Matrix.Rotation(R(tangage), 4, "X")
    if pli or ecart:
        m = Matrix.Rotation(R(ecart * cote), 4, "Y") @ Matrix.Rotation(R(pli), 4, "X") @ m
    return m

def vers_local(nom, m_arm, loc_arm=Vector()):
    b = arm.data.bones[nom]
    B = b.matrix_local.to_3x3().to_4x4()
    ml = B.inverted() @ m_arm @ B
    pb = arm.pose.bones[nom]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = ml.to_euler("XYZ")
    pb.location = B.to_3x3().inverted() @ loc_arm

def ressort(entree, k, c, gain, n):
    # theta'' = -k theta - c theta' - gain * a ; pas = 1 frame
    th, v, outv = 0.0, 0.0, []
    dt = 1.0 / FPS
    for i in range(n):
        a = entree[i]
        acc = -k * th - c * v - gain * a
        v += acc * dt; th += v * dt
        outv.append(math.degrees(th))
    return outv

def min_z():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg); me = ev.to_mesh()
    mw = mesh.matrix_world
    z = min((mw @ v.co).z for v in me.vertices)
    ev.to_mesh_clear(); return z

h_pivot = arm.data.bones[masse].head_local.z            # hauteur du pivot du corps au repos
rapport = {}
arm.animation_data_create()
for clip in spec["clips"]:
    nom, n, boucle, cles = clip["nom"], clip["frames"], clip.get("boucle", False), clip["cles"]
    C = {c: courbe(cles, c, 1.0 if c == "ecrasement" else 0.0)
         for c in ("haut", "avant", "cote", "tangage", "roulis", "lacet", "ecrasement")}
    # entree du ressort : acceleration (haut, avant) du corps, en m/s^2
    cycles = 3 if boucle else 1
    N = n * cycles + 1
    hz = [C["haut"](i % n if boucle else min(i, n)) for i in range(N + 2)]
    av = [C["avant"](i % n if boucle else min(i, n)) for i in range(N + 2)]
    tg = [C["tangage"](i % n if boucle else min(i, n)) for i in range(N + 2)]
    accz = [((hz[i + 1] - 2 * hz[i] + hz[i - 1]) if i > 0 else 0) * FPS * FPS for i in range(N + 1)]
    accy = [((av[i + 1] - 2 * av[i] + av[i - 1]) if i > 0 else 0) * FPS * FPS for i in range(N + 1)]
    acct = [((tg[i + 1] - 2 * tg[i] + tg[i - 1]) if i > 0 else 0) * FPS * FPS / 50.0 for i in range(N + 1)]
    # suivi : ressort amorti, valeur au repos = -gain * entree / raideur
    #   chaines : ecart <- acceleration verticale (decollage / reception : les oreilles s'ecartent),
    #             pli   <- acceleration avant + tangage (elan vers l'avant : les oreilles partent en arriere)
    #   os simples : pli <- acceleration verticale (la queue traine vers le bas quand le corps monte)
    garder = lambda th: th[(cycles - 1) * n:] if boucle else th
    suivi = {}
    if clip.get("suivi", True):
        for ch, d in chaines.items():
            s_ = d.get("suivi")
            if not s_: continue
            k, c_, g = s_["raideur"], s_["amorti"], s_["gain"] / 100.0
            suivi[ch + ".ecart"] = garder(ressort([-a * s_.get("gain_haut", 1) for a in accz], k, c_, g, N + 1))
            suivi[ch + ".pli"] = garder(ressort([accy[i] * s_.get("gain_avant", 1) + acct[i] * s_.get("gain_tangage", 0) for i in range(N + 1)], k, c_, g, N + 1))
        for nm, s_ in suivis_simples.items():
            suivi[nm + ".pli"] = garder(ressort([a * s_.get("gain_haut", 1) for a in accz], s_["raideur"], s_["amorti"], s_["gain"] / 100.0, N + 1))
    zero = [0.0] * (n + 2)

    act = bpy.data.actions.get(nom) or bpy.data.actions.new(nom)
    act.use_fake_user = True
    arm.animation_data.action = act
    corrections = 0
    for i in range(n + 1):
        for pb in arm.pose.bones:
            pb.rotation_mode = "XYZ"; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        # corps
        s = C["ecrasement"](i); lat = 1 / math.sqrt(max(0.05, s))
        m = rot_arm(C["tangage"](i), C["roulis"](i), C["lacet"](i))
        loc = Vector((C["cote"](i), -C["avant"](i), C["haut"](i)))
        loc.z -= h_pivot * (1 - s)                           # ecrasement ancre au sol, pas au pivot de l'os
        vers_local(corps, m, loc)
        arm.pose.bones[masse].scale = (lat, s, lat)          # Y local = axe de l'os (vertical)
        if masse != corps:
            Bc = arm.data.bones[corps].matrix_local.to_3x3(); piv = arm.data.bones[masse].head_local
            Sm = Matrix.Diagonal((lat, s, lat))
            decal = {}
            for o in appendices:                             # position de la base de l'appendice sur la masse ecrasee
                hb = Bc.inverted() @ (arm.data.bones[o].head_local - piv)
                decal[o] = Bc @ (Sm @ hb - hb)
        # chaines symetriques
        for ch, d in chaines.items():
            pli = courbe(cles, ch + ".pli", 0)(i) + suivi.get(ch + ".pli", zero)[i]
            ec = courbe(cles, ch + ".ecart", 0)(i) + suivi.get(ch + ".ecart", zero)[i]
            rep = clip.get("repartition", {}).get(ch) or d.get("repartition", [1.0 / len(d["os_l"])] * len(d["os_l"]))
            for cote, sfx, liste in ((1, "l", d["os_l"]), (-1, "r", d["os_r"])):
                p_ = pli + courbe(cles, f"{ch}.pli_{sfx}", 0)(i)      # reglage d'un seul cote (ex. oreille sous le corps)
                e_ = ec + courbe(cles, f"{ch}.ecart_{sfx}", 0)(i)
                for k, o in enumerate(liste):
                    vers_local(o, rot_arm(pli=p_ * rep[k], ecart=e_ * rep[k], cote=cote), decal.get(o, Vector()) if masse != corps else Vector())
        # os simples
        for nm, o in simples.items():
            ouv = courbe(cles, nm + ".ouverture", 0)(i)
            pli = courbe(cles, nm + ".pli", 0)(i) + suivi.get(nm + ".pli", zero)[i]
            lac = courbe(cles, nm + ".lacet", 0)(i)
            d0 = decal.get(o, Vector()) if masse != corps else Vector()
            if ouv:
                pb = arm.pose.bones[o]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (R(ouv), 0, 0)
                pb.location = arm.data.bones[o].matrix_local.to_3x3().inverted() @ d0
            else:
                vers_local(o, rot_arm(pli=pli, lacet=lac), d0)
            gon = courbe(cles, nm + ".gonfle", 1.0)(i)         # echelle uniforme de l'os (ex. la tete de la Lullabud qui grossit)
            if gon != 1.0: arm.pose.bones[o].scale = (gon, gon, gon)
        # sol : jamais sous z = 0
        if clip.get("sol", spec.get("sol", True)):
            bpy.context.view_layer.update()
            z = min_z()
            if z < -0.002:
                b = arm.data.bones[corps]; B = b.matrix_local.to_3x3()
                loc.z -= z; arm.pose.bones[corps].location = B.inverted() @ loc; corrections += 1
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_euler", frame=i, group=pb.name)
            pb.keyframe_insert("location", frame=i, group=pb.name)
            pb.keyframe_insert("scale", frame=i, group=pb.name)
    act.frame_range = (0, n)
    act.use_frame_range = True
    rapport[nom] = {"frames": n + 1, "boucle": boucle, "corrections_sol": corrections,
                    "evenements": clip.get("evenements", {})}

arm.animation_data.action = bpy.data.actions[spec["clips"][0]["nom"]]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "clips": rapport}))

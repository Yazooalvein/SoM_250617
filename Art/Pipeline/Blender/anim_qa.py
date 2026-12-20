# Pipeline art SoM -- controle automatique des clips d'une creature (sans rendu, sans Claude dans la boucle)
#   Pour chaque clip, echantillonne des frames, evalue le maillage deforme et mesure :
#     - mouvement  : deplacement max d'un sommet (en % de la hauteur) -> clip "fige" si trop faible
#     - etirement  : rapport longueur d'arete posee / au repos (p99.9 et max) -> bras-rubans, peau arrachee
#     - sol        : z min du maillage pose (en % de la hauteur) -> penetration / decollage
#   Le .blend n'est pas modifie. Sortie : une ligne JSON {"ok":..., "clips":{...}} ; code retour 0 si tout est OK, 1 sinon.
# Usage : run_in_blender.py --blend <anims.blend> anim_qa.py -- <spec.json> [sortie.json]
import bpy, json, sys
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
spec = json.load(open(args[0], encoding="utf-8"))
sortie = args[1] if len(args) > 1 else None
qa = spec.get("qa", {})
SEUIL_FIGE = qa.get("mouvement_min_pct", 1.0)      # % de la hauteur
SEUIL_ETIRE_P = qa.get("etirement_p999_max", 2.2)  # rapport d'arete
SEUIL_ETIRE_MAX = qa.get("etirement_max", 6.0)
SOL_MIN, SOL_MAX = qa.get("sol_pct", [-6.0, 25.0])  # z min tolere, en % de la hauteur (sauf clips "en l'air")
N_ECH = 9

arm = bpy.data.objects[spec["armature"]]; mesh = bpy.data.objects[spec["mesh"]]
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
nv = len(mesh.data.vertices)
edges = np.empty(len(mesh.data.edges) * 2, dtype=np.int32)
mesh.data.edges.foreach_get("vertices", edges)
edges = edges.reshape(-1, 2)

def sommets():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    me = ev.to_mesh()
    a = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get("co", a)
    ev.to_mesh_clear()
    a = a.reshape(-1, 3)
    # espace monde
    M = np.array(mesh.matrix_world)
    return a @ M[:3, :3].T + M[:3, 3]

# repos
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
rest = sommets()
H = float(rest[:, 2].max() - rest[:, 2].min())
L0 = np.linalg.norm(rest[edges[:, 0]] - rest[edges[:, 1]], axis=1)
garde = L0 > H * 0.002  # ignore les aretes quasi nulles (soudures)

res = {}; ok_global = True
for clip in spec["clips"]:
    nom, n = clip["nom"], clip["frames"]
    arm.animation_data.action = bpy.data.actions[nom]
    frames = np.linspace(0, n, N_ECH).round().astype(int)
    P = []
    for f in frames:
        sc.frame_set(int(f)); bpy.context.view_layer.update()
        P.append(sommets())
    P = np.array(P)  # (N_ECH, nv, 3)
    # mouvement : deplacement max d'un sommet par rapport a la premiere frame, et amplitude globale
    dep = np.linalg.norm(P - P[0:1], axis=2).max()  # max sur frames et sommets
    mouv = 100.0 * float(dep) / H
    # etirement
    ratios = np.linalg.norm(P[:, edges[:, 0]] - P[:, edges[:, 1]], axis=2)[:, garde] / L0[garde]
    p999 = float(np.percentile(ratios, 99.9)); rmax = float(ratios.max())
    # sol
    zmin = 100.0 * float(P[:, :, 2].min() - rest[:, 2].min()) / H
    zmax = 100.0 * float(P[:, :, 2].max() - rest[:, 2].min()) / H - 100.0
    pb = []
    if mouv < SEUIL_FIGE: pb.append("fige")
    if p999 > SEUIL_ETIRE_P: pb.append("etirement_p999")
    if rmax > SEUIL_ETIRE_MAX: pb.append("etirement_max")
    if not clip.get("air", False) and not (SOL_MIN <= zmin <= SOL_MAX): pb.append("sol")
    res[nom] = {"mouvement_pct": round(mouv, 2), "etirement_p999": round(p999, 2), "etirement_max": round(rmax, 2),
                "zmin_pct": round(zmin, 1), "problemes": pb}
    if pb: ok_global = False

arm.animation_data.action = None
out = {"ok": ok_global, "hauteur_m": round(H, 3), "clips": res}
if sortie:
    json.dump(out, open(sortie, "w", encoding="utf-8"), indent=1)
print(json.dumps(out))
sys.exit(0 if ok_global else 1)

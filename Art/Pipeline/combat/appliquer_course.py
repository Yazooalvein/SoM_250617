"""A executer dans l'editeur UE : reporte retouches_course_epee.json sur des copies de MF_Unarmed_Jog_Fwd / MM_Idle."""
import unreal
import json
import math

ICI = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Art/Pipeline/combat/'
RETOUCHES = json.loads(open(ICI + 'retouches_course_epee.json').read())
DATA = json.loads(open(ICI + 'course_data.json').read())
LAME_MAIN = (-0.381883, -0.152189, 0.911594)  # axe de la lame dans le repere de hand_r (mesure en jeu)
DOSSIER = '/Game/Characters/Players/Animations/'
JOG = '/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd'
IDLE = '/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle'
MONDE = unreal.AnimPoseSpaces.WORLD
LOCAL = unreal.AnimPoseSpaces.LOCAL


def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def mul(a, k): return tuple(x * k for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def croix(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def longueur(a): return math.sqrt(dot(a, a))
def norme(a): return mul(a, 1 / longueur(a)) if longueur(a) > 1e-6 else (0, 0, 1)


def qm(a, b):  # quaternions (x, y, z, w)
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz)


def inv(q): return (-q[0], -q[1], -q[2], q[3])
def tourne(q, v): return qm(qm(q, (v[0], v[1], v[2], 0)), inv(q))[:3]


def arc(a, b):
    a, b = norme(a), norme(b)
    c = croix(a, b)
    q = (c[0], c[1], c[2], 1 + dot(a, b))
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q) if n > 1e-6 else (1, 0, 0, 0)


def vue(v):  # [droite, devant, haut] de l'editeur -> repere composant UE
    return (-v[0], v[1], v[2])


def cle(mode, phase):
    k = RETOUCHES[mode]
    n = len(k)
    if n == 1:
        return k[0]
    x = (phase % 1) * n
    i, u = int(x) % n, x - int(x)
    p = [k[(i+n-1) % n], k[i], k[(i+1) % n], k[(i+2) % n]]
    o = {}
    for c in p[1]:
        o[c] = []
        for j in range(3):
            a, b, d, e = [q[c][j] for q in p]
            o[c].append(0.5 * (2*b + (d-a)*u + (2*a-5*b+4*d-e)*u*u + (3*b-a-3*d+e)*u*u*u))
    return o


def coude(main, voulu, l1, l2):
    d = max(abs(l1-l2)+1, min(longueur(main), (l1+l2)*0.998))
    n = norme(main)
    x = (l1*l1 - l2*l2 + d*d) / (2*d)
    h = math.sqrt(max(l1*l1 - x*x, 0))
    cote = norme(sub(voulu, mul(n, dot(voulu, n))))
    return add(mul(n, x), mul(cote, h)), mul(n, d)


def lire(pose, os_, espace):
    t = unreal.AnimPoseExtensions.get_bone_pose(pose, os_, espace)
    p, q, s = t.translation, t.rotation, t.scale3d
    return (p.x, p.y, p.z), (q.x, q.y, q.z, q.w), s


def fabriquer(source, nom, mode, phase_de):
    chemin = DOSSIER + nom
    if not unreal.EditorAssetLibrary.does_asset_exist(chemin):
        unreal.EditorAssetLibrary.duplicate_asset(source, chemin)
    anim = unreal.load_asset(chemin)
    ref = unreal.load_asset(source)
    idle = unreal.load_asset(IDLE)
    options = unreal.AnimPoseEvaluationOptions()
    pose_idle = unreal.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, options)
    images = unreal.AnimationLibrary.get_num_frames(ref)
    duree = ref.get_play_length()
    pistes = {b: ([], [], []) for b in ('upperarm_r', 'lowerarm_r', 'hand_r', 'upperarm_l', 'lowerarm_l')}
    ecart = 0.0
    for f in range(images + 1):
        t = duree * f / images
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(ref, t, options)
        k = cle(mode, phase_de(t))
        monde = {}
        for cote, main_k, coude_k in (('r', 'rh', 're'), ('l', 'lh', 'le')):
            clav, haut, bas, main = ('clavicle_' + cote, 'upperarm_' + cote, 'lowerarm_' + cote, 'hand_' + cote)
            # bras de l'epee : on part de l'orientation du bras au repos (pas de torsion heritee du balancement)
            base = pose_idle if cote == 'r' else pose
            s = lire(pose, haut, MONDE)[0]
            pos = {b: lire(base, b, MONDE)[0] for b in (haut, bas, main)}
            rot = {b: lire(base, b, MONDE)[1] for b in (haut, bas, main)}
            l1, l2 = longueur(sub(pos[bas], pos[haut])), longueur(sub(pos[main], pos[bas]))
            cd, md = coude(vue(k[main_k]), vue(k[coude_k]), l1, l2)
            d1 = arc(sub(pos[bas], pos[haut]), cd)
            r_haut = qm(d1, rot[haut])
            avant_bras = tourne(d1, sub(pos[main], pos[bas]))
            d2 = arc(avant_bras, sub(md, cd))
            r_bas = qm(d2, qm(d1, rot[bas]))
            r_main = qm(d2, qm(d1, rot[main]))
            if cote == 'r':
                r_main = qm(arc(tourne(r_main, LAME_MAIN), vue(k['lame'])), r_main)
            monde[clav] = lire(pose, clav, MONDE)[1]
            for os_, parent, r in ((haut, monde[clav], r_haut), (bas, r_haut, r_bas), (main, r_bas, r_main)):
                if os_ not in pistes:
                    continue
                p, _, ech = lire(pose, os_, LOCAL)
                q = qm(inv(parent), r)
                pistes[os_][0].append(unreal.Vector(*p))
                pistes[os_][1].append(unreal.Quat(*q))
                pistes[os_][2].append(ech)
    ctrl = anim.get_editor_property('controller')
    ctrl.open_bracket(unreal.Text('retouche course epee'))
    for os_, (p, q, s) in pistes.items():
        assert ctrl.set_bone_track_keys(os_, p, q, s), os_
    ctrl.close_bracket()
    # controle : la main relue correspond-elle a la retouche ?
    for f in range(0, images + 1, max(1, images // 12)):
        t = duree * f / images
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(anim, t, options)
        voulu = vue(cle(mode, phase_de(t))['rh'])
        lu = sub(lire(pose, 'hand_r', MONDE)[0], lire(pose, 'upperarm_r', MONDE)[0])
        ecart = max(ecart, longueur(sub(lu, voulu)))
    unreal.EditorAssetLibrary.save_asset(chemin, False)
    return {'images': images, 'ecart_main_cm': round(ecart, 1)}


def phase_course(t):
    L = sorted(m.time for m in unreal.AnimationLibrary.get_animation_sync_markers(unreal.load_asset(JOG))
               if str(m.marker_name) == 'L')
    bornes = [L[0] - (L[1] - L[0])] + L + [L[-1] + (L[-1] - L[-2])]
    for a, b in zip(bornes, bornes[1:]):
        if a <= t < b:
            return (t - a) / (b - a)
    return 0.0


resultat = {'course': fabriquer(JOG, 'A_Course_Epee', 'course', phase_course),
            'arret': fabriquer(IDLE, 'A_Arret_Epee', 'arret', lambda t: 0.0)}

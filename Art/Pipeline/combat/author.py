"""Anime le squelette SOMA (BVH Kimodo) a partir de poses cles.

blender --background --factory-startup --python author.py -- specs.json
Repere personnage, en cm : f = devant, r = droite, u = haut.
"""
import json, math, sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, r"C:\AI\Kimodo\kimodo-mcp")
import blender_export as be  # meme import / export que la chaine Kimodo

F, R, U = Vector((0, -1, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))


def cs(v):
    """(r, f, u) -> espace armature."""
    return R * v[0] + F * v[1] + U * v[2]


def ease(t, kind):
    if kind == "in":
        return t * t
    if kind == "out":
        return 1 - (1 - t) * (1 - t)
    if kind == "lin":
        return t
    return t * t * (3 - 2 * t)


def sample(keys, t):
    """Valeurs interpolees ; chaque cle herite des champs absents de la precedente."""
    full, acc = [], {"rroll": 0, "ltor": 0, "lflex": 0, "lside": 0}
    for k in keys:
        acc = {**acc, **k}
        full.append(dict(acc))
    if t <= full[0]["t"]:
        return full[0]
    for a, b in zip(full, full[1:]):
        if a["t"] <= t <= b["t"]:
            w = ease((t - a["t"]) / (b["t"] - a["t"]), b.get("e", "io"))
            out = {}
            for key, va in a.items():
                vb = b[key]
                if key in ("t", "e"):
                    continue
                if isinstance(va, list):
                    out[key] = [x + (y - x) * w for x, y in zip(va, vb)]
                else:
                    out[key] = va + (vb - va) * w
            return out
    return full[-1]


class Rig:
    def __init__(self, arm):
        self.arm = arm
        self.wrist, self.tw, self.log = Quaternion(), 0.0, []
        self.rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
        self.head = {b.name: b.head_local.copy() for b in arm.data.bones}

    def upd(self):
        bpy.context.view_layer.update()

    def pos(self, name):
        return self.arm.pose.bones[name].head.copy()

    def set_world(self, name, rot):
        """Applique a l'os la rotation 'rot' (depuis son repos), a sa position courante."""
        pb = self.arm.pose.bones[name]
        m = rot.to_matrix().to_4x4() @ self.rest[name].to_3x3().to_4x4()
        m.translation = pb.head
        pb.matrix = m
        self.upd()

    def delta(self, name):
        pb = self.arm.pose.bones[name]
        return (pb.matrix.to_3x3() @ self.rest[name].to_3x3().inverted()).to_quaternion()

    def aim(self, name, child, direction, base):
        """Oriente name pour que name->child pointe vers direction, torsion heritee de base."""
        cur = base @ (self.head[child] - self.head[name])
        self.set_world(name, cur.rotation_difference(direction) @ base)

    def ik(self, a, b, c, target, pole, base):
        s = self.pos(a)
        l1 = (self.head[b] - self.head[a]).length
        l2 = (self.head[c] - self.head[b]).length
        d = target - s
        dist = max(abs(l1 - l2) + 1, min(d.length, (l1 + l2) * 0.995))
        dn = d.normalized()
        x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        h = math.sqrt(max(l1 * l1 - x * x, 0))
        side = (pole - dn * pole.dot(dn)).normalized()
        elbow = s + dn * x + side * h
        self.aim(a, b, elbow - s, base)
        self.aim(b, c, (s + dn * dist) - self.pos(b), self.delta(a))


def basis(main, second):
    a = main.normalized()
    b = second - a * second.dot(a)
    b = b.normalized() if b.length > 1e-4 else a.orthogonal().normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def curl_fingers(rig, side):
    """Ferme la main sur le manche."""
    hand = rig.delta(side + "Hand")
    out = R if side == "Right" else -R
    q = out.rotation_difference(-U)
    axis, _ = q.to_axis_angle()
    axis = hand @ axis
    for finger in ("Index", "Middle", "Ring", "Pinky"):
        for i, ang in ((2, 70), (3, 80), (4, 60)):
            n = f"{side}Hand{finger}{i}"
            base = rig.delta(rig.arm.pose.bones[n].parent.name)
            ax = base @ (hand.inverted() @ axis)
            rig.set_world(n, Matrix.Rotation(math.radians(ang), 3, ax).to_quaternion() @ base)


def pose(rig, p):
    for pb in rig.arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    rig.upd()
    hips = rig.arm.pose.bones["Hips"]
    m = hips.matrix.copy()
    off = cs(p["hips"])
    yaw, twist, lean = (math.radians(p[k]) for k in ("yaw", "twist", "lean"))
    qy = Matrix.Rotation(-yaw, 3, U).to_quaternion()
    rot = qy.to_matrix().to_4x4() @ rig.rest["Hips"].to_3x3().to_4x4()
    rot.translation = rig.head["Hips"] + off
    hips.matrix = rot
    rig.upd()
    spine = ["Spine1", "Spine2", "Chest"]
    for i, n in enumerate(spine, 1):
        k = i / len(spine)
        q = Matrix.Rotation(-(yaw + twist * k), 3, U).to_quaternion()
        side = q @ R
        q = Matrix.Rotation(-lean * k, 3, side).to_quaternion() @ q
        rig.set_world(n, q)
    chest = rig.delta("Chest")
    # la tete regarde devant
    look = Matrix.Rotation(-(yaw + twist) * 0.25, 3, U).to_quaternion()
    for n in ("Neck1", "Neck2", "Head"):
        rig.set_world(n, look)
    # bras droit : suit la lame ; la torsion du poignet est partagee avec l'avant-bras
    rig.set_world("RightShoulder", chest)
    pole = chest @ cs(p.get("rpole", [1.0, -0.4, -0.8]))
    rig.ik("RightArm", "RightForeArm", "RightHand", cs(p["rh"]), pole, chest)
    fore = (rig.pos("RightHand") - rig.pos("RightForeArm")).normalized()
    blade = cs(p["blade"]).normalized()
    fq = rig.delta("RightForeArm")
    base = fq @ rig.wrist
    q = (base @ F).rotation_difference(blade) @ base
    rig.wrist = fq.inverted() @ q
    q = q @ Quaternion(F, math.radians(p.get("rroll", 0)))  # tranchant : rotation autour du manche
    rel = q @ fq.inverted()
    v = Vector((rel.x, rel.y, rel.z))
    tw = 2 * math.atan2(v.dot(fore), rel.w)
    tw += 2 * math.pi * round((rig.tw - tw) / (2 * math.pi))
    tw = max(-math.pi, min(math.pi, tw))
    rig.tw = tw
    rig.set_world("RightForeArm", Matrix.Rotation(tw * 0.55, 3, fore).to_quaternion() @ fq)
    rig.set_world("RightHand", q)
    if rig.log is not None:
        rig.log.append([[round(w.dot(a), 3) for a in (R, F, U)] for w in (q @ R, q @ F)])
    curl_fingers(rig, "Right")
    # bras gauche : garde liee au buste (cible relative a l'epaule), poignet libre
    rig.set_world("LeftShoulder", chest)
    target = rig.pos("LeftArm") + chest @ cs(p["lh"])
    rig.ik("LeftArm", "LeftForeArm", "LeftHand", target, chest @ cs((-0.7, -0.5, -1.0)), chest)
    lq, doigts = rig.delta("LeftForeArm"), -R
    tor = math.radians(p.get("ltor", 0))
    axe = (rig.pos("LeftHand") - rig.pos("LeftForeArm")).normalized()
    rig.set_world("LeftForeArm", Quaternion(axe, tor * 0.5) @ lq)
    rig.set_world("LeftHand", lq @ Quaternion(doigts, tor) @ Quaternion(F, math.radians(p.get("lflex", 0)))
                  @ Quaternion(U, math.radians(p.get("lside", 0))))
    curl_fingers(rig, "Left")
    for side, key, sgn in (("Right", "rf", 1), ("Left", "lf", -1)):
        foot = cs((p[key][0], p[key][1], p[key][2] + rig.head[side + "Foot"].z))
        base = rig.delta("Hips")
        rig.ik(side + "Leg", side + "Shin", side + "Foot", foot, cs((sgn * 0.15, 1, 0)), base)
        turn = Matrix.Rotation(-(yaw * 0.6 + math.radians(sgn * 12)), 3, U).to_quaternion()
        rig.set_world(side + "Foot", turn)
        rig.set_world(side + "ToeBase", turn)


def key_all(arm, frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if pb.name in ("Root", "Hips"):
            pb.keyframe_insert("location", frame=frame)


def dump(rig, arm, frames, path):
    names = [b.name for b in arm.data.bones][1:]
    out = []
    for f in range(1, frames + 1):
        bpy.context.scene.frame_set(f)
        rows = []
        for n in names:
            h = arm.pose.bones[n].head
            rows.append((-h.dot(R) / 100, h.dot(U) / 100, h.dot(F) / 100))
        out.append(rows)
    np.savez(path, posed_joints=np.array(out))


def main():
    specs = json.load(open(sys.argv[sys.argv.index("--") + 1]))
    for spec in specs["clips"]:
        be.clear_scene()
        arm = be.import_bvh(spec.get("bvh", specs["skeleton"]), 30.0, 1.0)
        scene = bpy.context.scene
        rig_frames = None
        if "keys" in spec:
            arm.animation_data_clear()
            for pb in arm.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.matrix_basis = Matrix.Identity(4)
            rig = Rig(arm)
            rig.upd()
            if not rig_frames:
                print("REPOS", {n: [round(rig.head[n].dot(a), 1) for a in (R, F, U)]
                                for n in ("Hips", "RightArm", "RightHand", "RightFoot")})
            dur = spec["keys"][-1]["t"]
            frames = int(round(dur * 30)) + 1
            baked = []
            for i in range(frames):
                pose(rig, sample(spec["keys"], i / 30))
                baked.append({pb.name: (pb.rotation_quaternion.copy(), pb.location.copy())
                              for pb in arm.pose.bones})
            prev = {}
            for i, b in enumerate(baked):
                for pb in arm.pose.bones:
                    q, loc = b[pb.name]
                    if pb.name in prev:
                        q.make_compatible(prev[pb.name])
                    prev[pb.name] = q
                    pb.rotation_quaternion, pb.location = q, loc
                key_all(arm, i + 1)
            worst = {}
            for a_, b_ in zip(baked, baked[1:]):
                for n_ in a_:
                    ang = math.degrees(a_[n_][0].rotation_difference(b_[n_][0]).angle)
                    ang = min(ang, 360 - ang)
                    worst[n_] = max(worst.get(n_, 0), ang)
            json.dump(rig.log, open(spec["out"] + ".main.json", "w"))
            print("VIF", {n_: int(v_) for n_, v_ in worst.items() if v_ > 45})
        else:
            # clip Kimodo : decoupe + sur place + poings fermes
            rig = Rig(arm)
            a, b = spec["trim"]
            hips = arm.pose.bones["Hips"]
            baked = []
            for f in range(a, b + 1):
                scene.frame_set(f)
                rig.upd()
                m = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
                h = hips.head
                m["_off"] = -(R * (h - rig.head["Hips"]).dot(R) + F * (h - rig.head["Hips"]).dot(F))
                baked.append(m)
            arm.animation_data_clear()
            for pb in arm.pose.bones:
                pb.rotation_mode = "QUATERNION"
            for i, m in enumerate(baked):
                for pb in arm.pose.bones:
                    pb.matrix_basis = m[pb.name]
                rig.upd()
                hm = hips.matrix.copy()
                hm.translation = hm.translation + m["_off"]
                hips.matrix = hm
                rig.upd()
                for side in ("Right", "Left"):
                    curl_fingers(rig, side)
                key_all(arm, i + 1)
            frames = len(baked)
        scene.frame_start, scene.frame_end = 1, frames
        scene.render.fps = 30
        dump(rig, arm, frames, spec["out"] + ".npz")
        be.export_fbx(spec["out"] + ".fbx", "unreal")
        print("OK", spec["out"], frames)


main()

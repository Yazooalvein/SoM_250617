"""Pose le nouveau dash (A_Cine_Dash) sur MM_Dash, l'anim du dash aerien.

La piste root (root motion, distance) et les notifications d'AM_Dash restent celles d'origine :
seuls les os du corps changent. A relancer apres cine_anims.py.
"""
import json
import unreal

al = unreal.AnimationLibrary
eal = unreal.EditorAssetLibrary
src = eal.load_asset('/Game/Characters/Players/Animations/Cine/A_Cine_Dash')
dst = eal.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Dash')
# image de MM_Dash -> image du nouveau dash : la glissade est tenue jusqu'a AN_EndDash (image 19)
CLES = [(0, 0), (3, 4), (6, 8), (9, 12), (20, 24), (29, 30)]


def image_source(f):
    for (a, x), (b, y) in zip(CLES, CLES[1:]):
        if a <= f <= b:
            return x + (y - x) * (f - a) / float(b - a)
    return CLES[-1][1]


n = al.get_num_frames(dst)
os_ = [str(o) for o in al.get_animation_track_names(src) if str(o) != 'root']
presents = {str(o) for o in al.get_animation_track_names(dst)}
ctl = dst.controller
ctl.open_bracket(unreal.Text('dash fente'), False)
ecrits = 0
for o in os_:
    if o not in presents:
        continue
    pos, rot, ech = [], [], []
    for f in range(n + 1):
        t = image_source(f) / 30.0
        x = al.get_bone_pose_for_time(src, o, min(t, src.get_play_length()), False)
        pos.append(x.translation)
        rot.append(x.rotation)
        ech.append(x.scale3d)
    ctl.set_bone_track_keys(o, pos, rot, ech, False)
    ecrits += 1
ctl.close_bracket(False)
ok = eal.save_asset(dst.get_path_name(), only_if_is_dirty=False)
resultat_dash = {'os': ecrits, 'images': n, 'sauve': ok}

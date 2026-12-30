"""Anims de cinematique : FBX Kimodo -> SK_KimodoSoma -> Manny -> heros et Pretresse. A lancer dans l'editeur.

Les BVH doivent sortir de kimodo_convert avec --bvh_standard_tpose (repos = celui de SK_KimodoSoma),
puis passer par cine_bvh_fbx.py. Sinon le retargeting retourne le buste.
"""
import json
import unreal

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
K = 'C:/AI/Kimodo/kimodo_out/cine'
SRC = {'Dash': K + '/pose/cine_dash_pose.fbx', 'Chute': K + '/pose/cine_chute_pose.fbx',
       'Impact': K + '/tpose/impact.fbx', 'ReleveVentre': K + '/tpose/releve_ventre.fbx',
       'ReleveDos': K + '/tpose/releve_dos.fbx'}
D_K = '/Game/_Tests/Kimodo/Cine'                                  # source Kimodo (brouillon)
D_M = '/Game/Characters/Players/Animations/Cine'                  # sur Manny (montages en jeu)
D_C = '/Game/Systems/Story/Chute'                                 # heros / Pretresse (sequences)
M = '/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'
skel_k = eal.load_asset('/Game/_Tests/Kimodo/SK_KimodoSoma').get_editor_property('skeleton')

importes = []
for nom, fichier in SRC.items():
    ui = unreal.FbxImportUI()
    for k, v in (('import_mesh', False), ('import_animations', True), ('import_materials', False), ('import_textures', False),
                 ('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION), ('skeleton', skel_k)):
        ui.set_editor_property(k, v)
    d = ui.anim_sequence_import_data
    for k, v in (('use_default_sample_rate', False), ('custom_sample_rate', 30), ('snap_to_closest_frame_boundary', True)):
        d.set_editor_property(k, v)
    t = unreal.AssetImportTask()
    t.filename = fichier; t.destination_path = D_K; t.destination_name = 'A_Kimodo_Cine_' + nom
    t.automated = True; t.replace_existing = True; t.save = True; t.options = ui
    at.import_asset_tasks([t])
    importes += [str(p) for p in t.imported_object_paths]


def copier(src, dst):
    """reecrit les pistes d'une sequence existante : les montages et LS_ChuteF2 gardent leur reference"""
    al = unreal.AnimationLibrary
    n = al.get_num_frames(dst)
    assert al.get_num_frames(src) == n, (src.get_name(), al.get_num_frames(src), n)
    ctl = dst.controller
    ctl.open_bracket(unreal.Text('maj'), False)
    for o in [str(x) for x in al.get_animation_track_names(src)]:
        x = [al.get_bone_pose_for_frame(src, o, f, False) for f in range(n + 1)]
        ctl.set_bone_track_keys(o, [t.translation for t in x], [t.rotation for t in x], [t.scale3d for t in x], False)
    ctl.close_bracket(False)


def retarget(anims, rtg, src, dst, dossier, renommer):
    donnees = [eal.find_asset_data(a) for a in anims]
    r = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
        donnees, eal.load_asset(src), eal.load_asset(dst), eal.load_asset(rtg), include_referenced_assets=False)
    sorties = []
    for a, d in zip(anims, r):
        cible = dossier + '/' + renommer(a)
        orig = str(d.package_name)
        if eal.does_asset_exist(cible):
            copier(eal.load_asset(orig), eal.load_asset(cible))
            eal.delete_asset(orig)
        else:
            eal.rename_asset(orig, cible)
        eal.save_asset(cible, only_if_is_dirty=False)
        sorties.append(cible)
    return sorties


manny = retarget(importes, '/Game/_Tests/Kimodo/RTG_Kimodo_To_Manny', '/Game/_Tests/Kimodo/SK_KimodoSoma', M, D_M,
                 lambda a: 'A_Cine_' + a.split('A_Kimodo_Cine_')[-1].split('.')[0])
heros = retarget(manny, '/Game/Art/Characters/Hero/Rig/RTG_Manny_To_Hero', M, '/Game/Art/Characters/Hero/SK_Hero', D_C,
                 lambda a: 'A_Hero_Cine_' + a.split('A_Cine_')[-1])
pretresse = retarget(manny[1:4], D_C + '/RTG_Manny_To_Pretresse', M, D_C + '/SK_Pretresse_Cm', D_C,
                     lambda a: 'A_Pretresse_Cine_' + a.split('A_Cine_')[-1])
resultat = {p.split('/')[-1]: round(eal.load_asset(p).get_play_length(), 2) for p in manny + heros + pretresse}

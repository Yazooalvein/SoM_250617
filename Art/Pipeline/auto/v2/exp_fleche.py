import bpy
for o in bpy.context.view_layer.objects: o.select_set(o.name == "SM_Arme_Fleche_N2")
bpy.ops.export_scene.fbx(filepath="C:/AI/Blender/Arme_Fleche_N2/export/SM_Arme_Fleche_N2.fbx", use_selection=True, object_types={'MESH'},
                         mesh_smooth_type='FACE', apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y')

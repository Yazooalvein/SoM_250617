# Capture de controle : 3 exemplaires du BP CIBLE (corrompue, transition, sacree), rien n'est sauve
import unreal, json
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level('/Game/Art/_V2/L_Test_V2')
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cls = unreal.load_object(None, CIBLE + '.' + CIBLE.split('/')[-1] + '_C')
acts = []
for i, t in enumerate((0.0, 2.4, 10.0)):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(-500, (i - 1) * 260, 0))
    cs = {c.get_name(): c for c in a.get_components_by_class(unreal.SceneComponent)}
    for n in ('MeshSacred', 'WaterPool', 'WaterJets', 'Sparkles'): cs[n].set_visibility(True)
    if t == 10.0: cs['FountainMesh'].set_visibility(False)
    a.call_method('ApplyLook', (t,)); acts.append(a)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 700, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0)); c = cap.capture_component2d
c.set_editor_property('texture_target', rt); c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('capture_every_frame', False); c.set_editor_property('fov_angle', 50.0)
l = unreal.Vector(-1120, 0, 380); cap.set_actor_location_and_rotation(l, unreal.MathLibrary.find_look_at_rotation(l, unreal.Vector(-500, 0, 60)), False, True)
c.capture_scene(); unreal.RenderingLibrary.export_render_target(world, rt, 'C:/AI/Blender/_V2_ue', NOM)
for a in acts: eas.destroy_actor(a)
eas.destroy_actor(cap)

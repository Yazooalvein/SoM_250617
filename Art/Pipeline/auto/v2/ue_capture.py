# Captures de controle de L_Test_V2 (acteur de capture temporaire, carte non sauvegardee)
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
OUT = "C:/AI/Blender/_V2_ue"
rt = unreal.RenderingLibrary.create_render_target2d(world, 1600, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
c = cap.capture_component2d
c.set_editor_property("texture_target", rt); c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property("capture_every_frame", False); c.set_editor_property("fov_angle", 60.0)
pp = c.get_editor_property("post_process_settings")
pp.set_editor_property("override_auto_exposure_method", True); pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True); pp.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
pp.set_editor_property("override_auto_exposure_bias", True); pp.set_editor_property("auto_exposure_bias", BIAS)
c.set_editor_property("post_process_settings", pp)
pos = {}
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if m and m.get_path_name().startswith("/Game/Art/_V2"): pos[m.get_name()] = a.get_actor_location()


def shot(nom, loc, cible):
    l = unreal.Vector(*loc); cap.set_actor_location_and_rotation(l, unreal.MathLibrary.find_look_at_rotation(l, unreal.Vector(*cible)), False, True)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, OUT, nom + ".png")


def rangee(nom, noms):
    xs = [pos[n].x for n in noms if n in pos]; cx = (min(xs) + max(xs)) / 2; d = (max(xs) - min(xs)) / 2 + 250
    shot(nom, (cx, -d * 1.25, d * 0.85), (cx, 100, 60))


P = lambda n: f"SM_Prop_{n}_V2"
for nom, noms in VUES:
    if nom == "hero": shot(nom, (-650, 0, 200), (-150, 0, 90))
    elif nom == "sols": shot(nom, (2900, -6000, 2000), (2900, -3500, 0))
    else: rangee(nom, [P(n) for n in noms])
eas.destroy_actor(cap)
json.dumps(sorted(pos)[:3])

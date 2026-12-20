import unreal, json
# Controle de la mini-map L_Test_Bestiaire (editeur, sans PIE) : chaque SkeletalMeshActor doit avoir
#   - un mesh squelettique et un materiau assigne,
#   - une animation de lecture (SINGLE_NODE) en boucle, dont la duree est > 0,
#   - une courbe d'os reellement animee (pose differente entre t=0 et 4 instants du clip).
# Ecrit le resultat dans qa_level.json (dossier temp de Claude) : {"ok": bool, "acteurs": n, "problemes": [...]}
log = {"problemes": []}
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les.load_level("/Game/Maps/Test/L_Test_Bestiaire")
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() != "SkeletalMeshActor":
            continue
        n += 1
        lab = a.get_actor_label()
        comp = a.skeletal_mesh_component
        if comp.get_editor_property("skeletal_mesh_asset") is None:
            log["problemes"].append(f"{lab}: pas de mesh"); continue
        if len(comp.get_materials()) == 0 or comp.get_material(0) is None:
            log["problemes"].append(f"{lab}: pas de materiau")
        if comp.get_editor_property("animation_mode") != unreal.AnimationMode.ANIMATION_SINGLE_NODE:
            log["problemes"].append(f"{lab}: mode d'animation != SINGLE_NODE"); continue
        d = comp.get_editor_property("animation_data")
        anim = d.get_editor_property("anim_to_play")
        if anim is None:
            log["problemes"].append(f"{lab}: aucune animation"); continue
        if not d.get_editor_property("saved_looping") or not d.get_editor_property("saved_playing"):
            log["problemes"].append(f"{lab}: lecture/boucle desactivee")
        L = anim.get_editor_property("sequence_length")
        if L <= 0.0:
            log["problemes"].append(f"{lab}: clip de duree nulle"); continue
        # pose animee ? compare la transform d'un os mobile entre t=0 et 20-80% du clip
        sk = anim.get_editor_property("skeleton") if hasattr(anim, "get_editor_property") else None
        bones = [str(b) for b in unreal.AnimationLibrary.get_animation_track_names(anim)] if hasattr(unreal, "AnimationLibrary") else []
        bouge = False
        for b in bones:
            if b in ("root", "Root"):
                continue
            try:
                t0 = unreal.AnimationLibrary.get_bone_pose_for_time(anim, b, 0.0, True)
                for fr in (0.2, 0.4, 0.6, 0.8):
                    t1 = unreal.AnimationLibrary.get_bone_pose_for_time(anim, b, L * fr, True)
                    q = abs(t0.rotation.x*t1.rotation.x + t0.rotation.y*t1.rotation.y + t0.rotation.z*t1.rotation.z + t0.rotation.w*t1.rotation.w)
                    if t0.translation.distance(t1.translation) > 0.01 or q < 0.99999:
                        bouge = True; break
            except Exception:
                continue
            if bouge:
                break
        if bones and not bouge:
            log["problemes"].append(f"{lab}: pose identique a t=0 et 20-80% du clip (clip fige)")
    log["acteurs"] = n
    log["ok"] = (len(log["problemes"]) == 0 and n > 0)
except Exception as e:
    import traceback
    log["ok"] = False
    log["error"] = traceback.format_exc()
open("C:/Users/nmarc/AppData/Local/Temp/claude/qa_level.json", "w").write(json.dumps(log))

import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "S3_SignalLamp_NW_0":
        print("DIR", [n for n in dir(a) if "hidden" in n.lower() or "visible" in n.lower()])
        for prop in ("hidden", "b_hidden", "actor_hidden"):
            try:
                print("PROP", prop, a.get_editor_property(prop))
            except Exception as exc:
                print("PROPERR", prop, repr(exc))
        break

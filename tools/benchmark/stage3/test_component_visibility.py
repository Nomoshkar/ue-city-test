import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "S3_SignalLamp_NW_1":
        mesh = a.get_component_by_class(unreal.StaticMeshComponent)
        print("DIR", [n for n in dir(mesh) if "vis" in n.lower() or "hidden" in n.lower()])
        for prop in ("visible", "b_visible", "hidden_in_game"):
            try:
                print("PROP", prop, mesh.get_editor_property(prop))
            except Exception as exc:
                print("PROPERR", prop, repr(exc))
        print("BEFORE", mesh.is_visible())
        mesh.set_visibility(False, False)
        print("AFTER_SET", mesh.is_visible())
        break

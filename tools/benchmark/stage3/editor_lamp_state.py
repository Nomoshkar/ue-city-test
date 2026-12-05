import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith("S3_SignalLamp_"):
        mesh = a.get_component_by_class(unreal.StaticMeshComponent)
        print("LAMP", a.get_actor_label(), "visible", mesh.is_visible())
    if a.get_actor_label() == "ST2_Signal_NW":
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if "Lens" in c.get_name():
                print("ORIG", c.get_name(), c.is_visible())

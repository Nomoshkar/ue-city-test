import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith("S3_SignalLamp_"):
        print("LAMP", a.get_actor_label(),
              "axis", a.get_editor_property("axis"),
              "color", a.get_editor_property("color_index"),
              "visible", a.get_component_by_class(unreal.StaticMeshComponent).get_editor_property("visible"))

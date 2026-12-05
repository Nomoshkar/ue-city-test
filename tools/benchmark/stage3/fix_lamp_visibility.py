import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if not a.get_actor_label().startswith("S3_SignalLamp_"):
        continue
    axis = a.get_editor_property("axis")
    color = a.get_editor_property("color_index")
    visible = (axis == 0 and color == 2) or (axis == 1 and color == 0)
    mesh = a.get_component_by_class(unreal.StaticMeshComponent)
    mesh.set_visibility(visible, False)
    print("SET", a.get_actor_label(), visible)
unreal.EditorLevelLibrary.save_current_level()
print("SAVED")

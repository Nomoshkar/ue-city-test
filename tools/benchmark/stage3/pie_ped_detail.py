import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    label = a.get_actor_label()
    if label.startswith("S3_Ped_"):
        c = a.get_controller()
        cm = a.character_movement
        print("PED", label, "CTRL", c, "VEL", cm.velocity, "MODE", cm.movement_mode, "MAX", cm.max_walk_speed)
    if label.startswith("S3_PedWaypoint_"):
        try:
            tags = a.get_editor_property("tags")
        except Exception as exc:
            tags = "ERR"
        print("WP", label, a.get_actor_location(), tags)
print("NAVPROJ", unreal.NavigationSystemV1.project_point_to_navigation(w, unreal.Vector(-2100,-2450,105), unreal.Vector(0,0,0), False))

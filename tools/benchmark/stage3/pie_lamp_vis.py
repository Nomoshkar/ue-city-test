import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("WORLD", w.get_name() if w else None)
if not w:
    raise SystemExit
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label().startswith("S3_SignalLamp_"):
        mesh = a.get_component_by_class(unreal.StaticMeshComponent)
        print("LAMP", a.get_actor_label(), "visible", mesh.get_editor_property("visible"))

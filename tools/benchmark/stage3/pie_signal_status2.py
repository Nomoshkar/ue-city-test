import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label().startswith("S3_SignalLamp_"):
        print("LAMP", a.get_actor_label(), "hidden", a.get_editor_property("hidden"))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label().startswith("S3_Traffic_"):
        print("CAR", a.get_actor_label(), a.get_actor_location())

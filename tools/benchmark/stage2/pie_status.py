import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print("PLAY", LES.is_in_play_in_editor())
w = UES.get_game_world()
print("WORLD", w.get_name() if w else None)
if w:
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
        print("PAWN", a.get_name(), a.get_actor_location(), a.get_actor_rotation())
    print("SCREEN", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))

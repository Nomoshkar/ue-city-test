import os
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("no game world")

for cmd in ("r.ScreenPercentage 100", "r.DynamicRes.OperationMode 0", "r.VSync 0",
            "t.MaxFPS 0", "stat unit", "stat fps"):
    unreal.SystemLibrary.execute_console_command(world, cmd)

pc = unreal.GameplayStatics.get_player_controller(world, 0)
if pc:
    pc.client_message("Stage 2 | output 2560x1440 | r.ScreenPercentage 100 | internal 2560x1440", 30.0)

pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
print("PAWN", pawn.get_actor_location() if pawn else None)
unreal.SystemLibrary.execute_console_command(world, "HighResShot 2560x1440")
print("REQUESTED", os.path.join(unreal.Paths.convert_relative_path_to_full(
    unreal.Paths.project_saved_dir()), "Screenshots"))

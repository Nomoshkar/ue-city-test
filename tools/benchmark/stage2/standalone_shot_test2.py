import os
import unreal

world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pc = unreal.GameplayStatics.get_player_controller(world, 0)
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
print("PC", pc.get_name() if pc else None)
print("PAWN", pawn.get_name() if pawn else None, pawn.get_actor_location() if pawn else None)

for cmd in ("r.ScreenPercentage 100", "r.DynamicRes.OperationMode 0", "r.VSync 0",
            "t.MaxFPS 0", "stat unit", "stat fps"):
    unreal.SystemLibrary.execute_console_command(world, cmd, pc)
try:
    unreal.SystemLibrary.print_string(world, "Stage 2 | output 2560x1440 | screen percentage 100 | internal 2560x1440",
                                      True, True, unreal.LinearColor(1.0, 1.0, 0.2, 1.0), 30.0)
    print("PRINTED")
except Exception as exc:
    print("PRINTERR", repr(exc))
unreal.SystemLibrary.execute_console_command(world, "HighResShot 2560x1440", pc)
print("SHOT", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))

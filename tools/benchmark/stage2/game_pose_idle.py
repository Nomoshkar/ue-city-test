import unreal

world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pc = unreal.GameplayStatics.get_player_controller(world, 0)
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
if not pc or not pawn:
    raise RuntimeError("no player")

for cmd in ("r.ScreenPercentage 100", "r.DynamicRes.OperationMode 0", "r.VSync 0",
            "rhi.SyncInterval 0", "t.MaxFPS 0", "stat none", "stat unit", "stat fps"):
    unreal.SystemLibrary.execute_console_command(world, cmd, pc)

pawn.set_actor_location(unreal.Vector(-3000.0, -1500.0, 107.15), False, False)
rot = unreal.Rotator(pitch=-2.0, yaw=45.0, roll=0.0)
pawn.set_actor_rotation(rot, False)
pc.set_control_rotation(rot)

message = "STAGE 2 GAMEPLAY | 2560x1440 OUTPUT | r.ScreenPercentage 100 | INTERNAL 2560x1440"
unreal.SystemLibrary.print_string(world, message, True, True,
                                  unreal.LinearColor(1.0, 0.92, 0.25, 1.0), 120.0)
print("PAWN", pawn.get_actor_location(), pawn.get_actor_rotation())
print("CTRL", pc.get_control_rotation())
print("FPS_CAP", unreal.SystemLibrary.get_console_variable_float_value("t.MaxFPS"),
      "SYNC", unreal.SystemLibrary.get_console_variable_float_value("rhi.SyncInterval"),
      "VSYNC", unreal.SystemLibrary.get_console_variable_float_value("r.VSync"),
      "SP", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))

import unreal
world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pawn = unreal.GameplayStatics.get_player_pawn(world,0)
pc = unreal.GameplayStatics.get_player_controller(world,0)
m = pawn.character_movement
print("LOC", pawn.get_actor_location())
print("VEL", m.velocity, "MODE", m.movement_mode, "JUMP", pawn.is_jumping())
print("SP", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))
print("VSYNC", unreal.SystemLibrary.get_console_variable_float_value("r.VSync"))
print("MAXFPS", unreal.SystemLibrary.get_console_variable_float_value("t.MaxFPS"))

import unreal
w = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
pc = unreal.GameplayStatics.get_player_controller(w,0)
for cmd in ("r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1024", "stat none", "stat unit", "stat fps"):
    unreal.SystemLibrary.execute_console_command(w, cmd, pc)
print("STATS_ON")

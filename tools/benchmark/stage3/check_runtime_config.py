import unreal
w = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
print("RT_POOL", unreal.SystemLibrary.get_console_variable_float_value("r.RayTracing.ResidentGeometryMemoryPoolSizeInMB"))
pc = unreal.GameplayStatics.get_player_controller(w,0)
print("PC", pc.get_name() if pc else None)

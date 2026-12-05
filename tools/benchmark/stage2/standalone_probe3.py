import unreal
print("LOAD", hasattr(unreal, "load_asset"))
try:
    w = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
    print("ASSET", w, type(w))
    print("WORLD", unreal.SystemLibrary.get_world(w) if w else None)
    print("PC", unreal.GameplayStatics.get_player_controller(w, 0) if w else None)
except Exception as exc:
    print("ERR", repr(exc))

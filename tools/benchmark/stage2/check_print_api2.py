import unreal

print("NAMES", [n for n in dir(unreal) if "Kismet" in n or "Blueprint" in n or "Gameplay" in n][:80])
for cls in (unreal.SystemLibrary, unreal.GameplayStatics):
    print("CLS", cls.__name__)
    for n in dir(cls):
        if any(k in n.lower() for k in ("print", "viewport", "resolution", "screen", "message")):
            print("  ", n)

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("WORLD", world)
pc = unreal.GameplayStatics.get_player_controller(world, 0)
print("PC", pc)
for n in dir(pc):
    if any(k in n.lower() for k in ("message", "hud", "screen", "debug")):
        print("  PC", n)
print("PLAY", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())

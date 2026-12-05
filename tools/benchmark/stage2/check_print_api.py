import unreal

for cls in (unreal.KismetSystemLibrary, unreal.SystemLibrary, unreal.GameplayStatics):
    print("CLS", cls.__name__)
    for n in dir(cls):
        if any(k in n.lower() for k in ("print", "viewport", "resolution", "screen")):
            print("  ", n)

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(world, 0)
print("PC", pc)
for n in dir(pc):
    if any(k in n.lower() for k in ("message", "hud", "screen", "debug")):
        print("  PC", n)
print("PLAY", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())

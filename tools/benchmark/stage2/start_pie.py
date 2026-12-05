import time
import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print("BEFORE", LES.is_in_play_in_editor(), UES.get_game_world())
LES.editor_request_begin_play()
for i in range(20):
    time.sleep(0.5)
    world = UES.get_game_world()
    if world:
        print("PLAYING", i, LES.is_in_play_in_editor(), world.get_name())
        break
else:
    print("NOTPLAYING", LES.is_in_play_in_editor(), UES.get_game_world())

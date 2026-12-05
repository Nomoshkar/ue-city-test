import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("PLAY", LES.is_in_play_in_editor())
LES.editor_request_end_play()
print("END")

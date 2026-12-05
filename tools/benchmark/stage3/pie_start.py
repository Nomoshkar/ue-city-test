import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("BEFORE", LES.is_in_play_in_editor())
LES.editor_request_begin_play()
print("REQUESTED")

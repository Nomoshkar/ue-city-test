import time
import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("PLAY", LES.is_in_play_in_editor())
LES.editor_request_end_play()
LES.editor_invalidate_viewports()
print("END_REQUESTED")

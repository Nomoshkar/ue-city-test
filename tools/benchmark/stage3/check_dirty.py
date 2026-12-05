import unreal
print("HAS_DIRTY", hasattr(unreal.EditorLoadingAndSavingUtils, "get_dirty_map_packages"))
try:
    print("DIRTY", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
except Exception as exc:
    print("ERR", repr(exc))
print("WORLD", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())

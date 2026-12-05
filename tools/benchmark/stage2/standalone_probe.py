import unreal
print("ENGINE", unreal.SystemLibrary.get_engine_version())
print("HAS_EDITOR_SUB", hasattr(unreal, "get_editor_subsystem"))
w = None
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
except Exception as exc:
    print("EDERR", repr(exc))
print("WORLD", w)
for name in ("get_game_world", "get_world", "get_editor_world"):
    print("SYS", name, hasattr(unreal.SystemLibrary, name))
print("RES", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))

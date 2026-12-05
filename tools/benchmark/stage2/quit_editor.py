import unreal

print("HAS_QUIT", hasattr(unreal.SystemLibrary, "quit_editor"), hasattr(unreal.SystemLibrary, "quit_game"))
try:
    unreal.SystemLibrary.quit_editor()
    print("QUIT_REQUESTED")
except Exception as exc:
    print("ERR", repr(exc))

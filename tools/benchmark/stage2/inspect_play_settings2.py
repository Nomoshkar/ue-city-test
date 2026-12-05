import unreal

print("CLASS", [n for n in dir(unreal.LevelEditorPlaySettings) if not n.startswith("_")])
ps = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).get_play_settings()
for name in ("play_in_new_window", "play_in_editor", "game_viewport_size", "new_window_width",
             "new_window_height", "center_new_window", "game_viewport_size_type",
             "play_net_mode", "run_under_one_process"):
    try:
        print("PROP", name, ps.get_editor_property(name))
    except Exception as exc:
        print("PROPERR", name, repr(exc))

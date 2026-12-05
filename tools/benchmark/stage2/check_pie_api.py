import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
names = [n for n in dir(LES) if "play" in n.lower() or "pie" in n.lower() or "viewport" in n.lower()]
print("LES", names)
for cls in (unreal.UnrealEditorSubsystem, unreal.EditorLevelLibrary):
    try:
        print("CLS", cls.__name__, [n for n in dir(cls) if "play" in n.lower()])
    except Exception as exc:
        print("ERR", cls, exc)

print("SCREEN", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))
for cv in ("r.ScreenPercentage", "r.SetRes", "r.VSync", "t.MaxFPS", "r.DynamicRes.OperationMode",
           "r.TemporalAA.Upsampling", "r.Upscale.Quality"):
    try:
        print("CV", cv, unreal.SystemLibrary.get_console_variable_float_value(cv))
    except Exception as exc:
        print("CVERR", cv, repr(exc))

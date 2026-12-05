import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ps = LES.get_play_settings()
print("PLAYSETTINGS", ps)
for p in dir(ps):
    if p.startswith("_"):
        continue
    try:
        v = ps.get_editor_property(p)
        if not callable(v):
            print("PROP", p, "=", v)
    except Exception:
        pass
print("METHOD", LES.editor_request_begin_play_with_settings)
try:
    print("DOC", LES.editor_request_begin_play_with_settings.__doc__)
except Exception as exc:
    print("DOCERR", exc)

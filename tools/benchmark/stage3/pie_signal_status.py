import unreal

UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = UES.get_game_world()
print("WORLD", w.get_name() if w else None)
if not w:
    raise SystemExit
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    label = a.get_actor_label()
    if label.startswith("S3_SignalLamp_"):
        try:
            hidden = a.is_hidden()
        except Exception:
            try:
                hidden = a.get_actor_hidden_in_game()
            except Exception as exc:
                hidden = "ERR " + repr(exc)
        print("LAMP", label, hidden)
    if label.startswith("S3_Traffic_"):
        print("CAR", label, a.get_actor_location())

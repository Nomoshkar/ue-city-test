import time
import unreal

UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = UES.get_game_world()
print("WORLD", w.get_name() if w else None)
if not w:
    raise SystemExit
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    label = a.get_actor_label()
    if label.startswith("S3_Traffic_"):
        print("CAR", label, a.get_actor_location(), a.get_actor_rotation())
    if label.startswith("S3_Route_"):
        print("ROUTE", label, a.get_actor_location())

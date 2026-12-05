import unreal

UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = UES.get_game_world()
print("WORLD", w.get_name() if w else None)
if not w:
    raise SystemExit
try:
    nav = unreal.NavigationSystemV1.get_navigation_system(w)
    print("NAV", nav)
except Exception as exc:
    print("NAVERR", repr(exc))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    label = a.get_actor_label()
    if label.startswith("S3_Ped_"):
        print("PED", label, a.get_actor_location(), a.get_actor_rotation())
    if isinstance(a, unreal.RecastNavMesh):
        print("RECAST", a.get_actor_label(), a.get_actor_bounds(False))

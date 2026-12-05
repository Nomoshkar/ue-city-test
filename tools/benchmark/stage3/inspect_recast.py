import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("WORLD", w.get_name())
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.RecastNavMesh):
        print("RECAST", a.get_actor_label(), a.get_actor_bounds(False))
        for prop in ("runtime_generation", "runtime_generation_type", "b_force_rebuild_on_load"):
            try:
                print("PROP", prop, a.get_editor_property(prop))
            except Exception as exc:
                print("PROPERR", prop, repr(exc))
print("NAVSYS", unreal.NavigationSystemV1.get_navigation_system(w))
try:
    print("BUILD", unreal.NavigationSystemV1.is_navigation_being_built(w))
except Exception as exc:
    print("BUILDERR", repr(exc))

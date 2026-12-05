import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for cmd in ("RebuildNavigation", "nav.ForceRebuild"):
    try:
        unreal.SystemLibrary.execute_console_command(None, cmd)
        print("CMD", cmd)
    except Exception as exc:
        print("CMDERR", cmd, repr(exc))
import time
time.sleep(2)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.RecastNavMesh):
        print("RECAST", a.get_actor_label(), a.get_actor_bounds(False), a.get_editor_property("runtime_generation"))

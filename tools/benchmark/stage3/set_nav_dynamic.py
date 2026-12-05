import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.RecastNavMesh):
        a.set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC)
        n += 1
        print("SET", a.get_actor_label(), a.get_editor_property("runtime_generation"))
unreal.EditorLevelLibrary.save_current_level()
print("SAVED", n)

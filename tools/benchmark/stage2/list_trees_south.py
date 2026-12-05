import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() != "ST2_Furn_Tree":
        continue
    hism = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    for i in range(hism.get_instance_count()):
        t = hism.get_instance_transform(i, False)
        p = t.translation
        if -8500 < p.x < 0 and -2300 < p.y < -1200:
            print("TREE", i, round(p.x), round(p.y))

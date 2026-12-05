import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() not in ("ST2_Furn_Tree", "ST2_Furn_Streetlight", "ST2_Furn_Planter", "ST2_Furn_Bench"):
        continue
    print("GROUP", a.get_actor_label())
    hism = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    for i in range(hism.get_instance_count()):
        p = hism.get_instance_transform(i, False).translation
        if -5500 < p.x < 0 and -2300 < p.y < -1200:
            print("  P", round(p.x), round(p.y))

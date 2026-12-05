import unreal
world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
    try:
        label = a.get_actor_label()
    except Exception:
        continue
    if label not in ("ST2_Furn_Tree", "ST2_Furn_Streetlight", "ST2_Furn_Meter", "ST2_Furn_Bench"):
        continue
    hism = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    if not hism:
        continue
    print("GROUP", label)
    for i in range(hism.get_instance_count()):
        p = hism.get_instance_transform(i, False).translation
        if 2500 < p.x < 6000 and 1200 < p.y < 2200:
            print("  P", round(p.x), round(p.y))

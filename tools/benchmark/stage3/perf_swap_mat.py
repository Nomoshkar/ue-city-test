import unreal
world = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
mat = unreal.load_asset("/Game/City/Stage2/Materials/M_Skyline_Windows")
n = 0
for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
    if a.get_actor_label() in ("ST2_Horizon_Buildings", "ST2_Roof_Infill"):
        h = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        h.set_material(0, mat)
        n += 1
print("SWAPPED", n)

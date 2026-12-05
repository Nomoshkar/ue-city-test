import unreal
w = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
n = 0
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label().startswith("S3_NavBounds") or isinstance(a, unreal.RecastNavMesh):
        a.destroy_actor()
        n += 1
        print("DESTROYED", a.get_actor_label())
print("N", n)

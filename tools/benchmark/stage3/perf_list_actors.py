import unreal
w = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
print("WORLD", w, w.get_name() if w else None)
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
print("COUNT", len(actors))
for a in actors:
    label = a.get_actor_label()
    if "Traffic" in label or "Route" in label or "Ped" in label or "Signal" in label:
        print("ACT", label, a.get_class().get_name(), a.get_actor_location())

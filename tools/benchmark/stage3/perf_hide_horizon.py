import unreal
world = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
    if a.get_actor_label() in ("ST2_Horizon_Buildings", "ST2_Roof_Infill", "S3_InfillTrim"):
        a.set_actor_hidden_in_game(True)
        print("HID", a.get_actor_label())

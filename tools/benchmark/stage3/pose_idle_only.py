import unreal
world = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
pc = unreal.GameplayStatics.get_player_controller(world, 0)
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
pawn.set_actor_location(unreal.Vector(-3000.0, -1500.0, 107.15), False, False)
rot = unreal.Rotator(pitch=-2.0, yaw=45.0, roll=0.0)
pawn.set_actor_rotation(rot, False)
pc.set_control_rotation(rot)
print("POSE", pawn.get_actor_location())

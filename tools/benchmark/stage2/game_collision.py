import unreal

world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pc = unreal.GameplayStatics.get_player_controller(world, 0)
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
if not pc or not pawn:
    raise RuntimeError("no player")

pawn.set_actor_location(unreal.Vector(4700.0, 1600.0, 107.15), False, False)
rot = unreal.Rotator(pitch=-2.0, yaw=90.0, roll=0.0)
pawn.set_actor_rotation(rot, False)
pc.set_control_rotation(rot)
movement = pawn.character_movement
movement.velocity = unreal.Vector(0.0, 420.0, 0.0)
print("WALK_INTO_WALL", pawn.get_actor_location(), movement.velocity)

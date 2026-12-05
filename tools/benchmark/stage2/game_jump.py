import unreal

world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pc = unreal.GameplayStatics.get_player_controller(world, 0)
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
if not pc or not pawn:
    raise RuntimeError("no player")

pawn.set_actor_location(unreal.Vector(-3000.0, -1500.0, 107.15), False, False)
rot = unreal.Rotator(pitch=2.0, yaw=45.0, roll=0.0)
pawn.set_actor_rotation(rot, False)
pc.set_control_rotation(rot)
movement = pawn.character_movement
movement.velocity = unreal.Vector(420.0, 420.0, 0.0)
try:
    pawn.jump()
    print("JUMP_CALLED")
except Exception as exc:
    print("JUMPERR", repr(exc))
    movement.velocity = unreal.Vector(420.0, 420.0, 520.0)
print("BEFORE", pawn.get_actor_location(), movement.velocity,
      "MODE", movement.movement_mode, "JUMPING", pawn.is_jumping())

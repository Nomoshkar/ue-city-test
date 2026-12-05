"""Hold forward movement so the character actually walks into the hero facade."""
import time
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

state = {"start": time.monotonic(), "handle": None}


def tick(delta):
    elapsed = time.monotonic() - state["start"]
    pawn.add_movement_input(unreal.Vector(0.0, 1.0, 0.0), 1.0)
    if elapsed > 3.0:
        try:
            unreal.unregister_ticker_callback(state["handle"])
        except Exception as exc:
            print("UNREGERR", repr(exc))
        print("TICK_END", pawn.get_actor_location(), pawn.character_movement.velocity)


state["handle"] = unreal.register_ticker_callback(tick)
print("TICK_START", state["handle"], pawn.get_actor_location())

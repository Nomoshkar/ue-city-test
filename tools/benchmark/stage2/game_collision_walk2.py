"""Walk into the hero facade using a Slate tick callback for held input."""
import time
import unreal

world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pc = unreal.GameplayStatics.get_player_controller(world, 0)
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
if not pc or not pawn:
    raise RuntimeError("no player")

pawn.set_actor_location(unreal.Vector(5500.0, 1600.0, 107.15), False, False)
rot = unreal.Rotator(pitch=-2.0, yaw=90.0, roll=0.0)
pawn.set_actor_rotation(rot, False)
pc.set_control_rotation(rot)

state = {"start": time.monotonic(), "handle": None, "n": 0}


def tick(delta):
    state["n"] += 1
    pawn.add_movement_input(unreal.Vector(0.0, 1.0, 0.0), 1.0)
    if state["n"] % 30 == 0:
        print("TICK", state["n"], pawn.get_actor_location(), pawn.character_movement.velocity)
    if time.monotonic() - state["start"] > 4.0:
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception as exc:
            print("UNREGERR", repr(exc))
        print("SLATE_END", pawn.get_actor_location(), pawn.character_movement.velocity)


state["handle"] = unreal.register_slate_post_tick_callback(tick)
print("SLATE_START", state["handle"], pawn.get_actor_location())

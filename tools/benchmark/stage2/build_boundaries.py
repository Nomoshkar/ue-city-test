"""Move the Stage 1 gameplay boundary walls outward for the Stage 2 block."""
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue

EAS = ue.EAS
EXTENT = 11600.0
LENGTH = 232.0

moved = 0
for a in EAS.get_all_level_actors():
    label = a.get_actor_label()
    if not label.startswith("BENCH_Boundary_"):
        continue
    if label.endswith("_N"):
        a.set_actor_location(unreal.Vector(0.0, EXTENT, 500.0), False, False)
        a.set_actor_scale3d(unreal.Vector(LENGTH, 5.0, 10.0))
    elif label.endswith("_S"):
        a.set_actor_location(unreal.Vector(0.0, -EXTENT, 500.0), False, False)
        a.set_actor_scale3d(unreal.Vector(LENGTH, 5.0, 10.0))
    elif label.endswith("_E"):
        a.set_actor_location(unreal.Vector(EXTENT, 0.0, 500.0), False, False)
        a.set_actor_scale3d(unreal.Vector(5.0, LENGTH, 10.0))
    elif label.endswith("_W"):
        a.set_actor_location(unreal.Vector(-EXTENT, 0.0, 500.0), False, False)
        a.set_actor_scale3d(unreal.Vector(5.0, LENGTH, 10.0))
    else:
        continue
    moved += 1
    print("[ST2B] moved", label, a.get_actor_location())

ue.save_level()
print("[ST2B] moved", moved)

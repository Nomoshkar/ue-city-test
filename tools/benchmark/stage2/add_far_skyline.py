"""Add a distant skyline cluster on each avenue axis to close the horizon.

The playable block's avenues currently run into an empty ground plane.  These
towers sit 760-850 m away, far outside the gameplay bounds, and are appended to
the existing skyline HISM so they add no extra draw batch.
"""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

DISTANT = [
    # east
    (76000, 0, 170, 55, 50), (83000, 16000, 210, 48, 44), (85000, -18000, 180, 46, 42),
    # west
    (-76000, 0, 165, 55, 50), (-83000, -16000, 200, 48, 44), (-85000, 18000, 175, 46, 42),
    # north
    (0, 76000, 175, 50, 55), (16000, 83000, 210, 44, 48), (-18000, 85000, 185, 42, 46),
    # south
    (0, -76000, 170, 50, 55), (16000, -83000, 205, 44, 48), (-18000, -85000, 180, 42, 46),
]


def run():
    actor = None
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == "ST2_Horizon_Buildings":
            actor = a
            break
    if not actor:
        return "horizon actor missing"
    hism = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    before = hism.get_instance_count()
    for x, y, h, w, d in DISTANT:
        # The existing builder places a 100 cm cube with its base at z=-0.6 m.
        hism.add_instance(unreal.Transform(
            location=unreal.Vector(float(x), float(y), h * 50.0 - 60.0),
            rotation=unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0),
            scale=unreal.Vector(float(w), float(d), float(h))), world_space=False)
    print("[ST2FS] before", before, "added", len(DISTANT), "now", hism.get_instance_count())
    unreal.EditorLevelLibrary.save_current_level()
    print("[ST2FS] SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())

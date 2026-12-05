"""Stage 3 pedestrians on the pocket plaza, with a navmesh volume.

The existing BP_Pedestrian already has the AI possession, Quinn mesh and walk
animation; this script only places waypoints and a navmesh volume and spawns a
small group.  If navigation fails to build, the group is easy to remove.
"""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
FOLDER = "City/Stage3/Pedestrians"
BP = "/Game/City/Blueprints/BP_Pedestrian"

WAYPOINTS = [
    (-2350.0, -2300.0, 15.0),
    (-1750.0, -2700.0, 15.0),
    (-2900.0, -1750.0, 15.0),
    (-1550.0, -1550.0, 15.0),
    (-2600.0, -3100.0, 15.0),
]
PEDS = [
    (-2100.0, -2450.0, 107.15),
    (-2550.0, -1950.0, 107.15),
    (-1900.0, -3050.0, 107.15),
    (-3050.0, -2400.0, 107.15),
    (-1500.0, -2200.0, 107.15),
]


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        label = a.get_actor_label()
        if label.startswith(("S3_Ped_", "S3_PedWaypoint_", "S3_NavBounds")):
            EAS.destroy_actor(a)
            n += 1
    return n


def run():
    removed = remove()
    bp = EAL.load_asset(BP)
    if not bp:
        raise RuntimeError("pedestrian BP missing")

    nav = EAS.spawn_actor_from_class(unreal.NavMeshBoundsVolume,
                                     unreal.Vector(0.0, 0.0, 1000.0),
                                     unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    nav.set_actor_label("S3_NavBounds")
    nav.set_folder_path(FOLDER)
    nav.set_actor_scale3d(unreal.Vector(60.0, 60.0, 20.0))
    print("NAV", nav, nav.get_actor_bounds(False))

    for i, loc in enumerate(WAYPOINTS):
        wp = EAS.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*loc),
                                        unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
        wp.set_actor_label("S3_PedWaypoint_%02d" % i)
        wp.set_folder_path(FOLDER)
        try:
            wp.set_editor_property("tags", [unreal.Name("PedWaypoint")])
        except Exception as exc:
            print("TAGERR", i, repr(exc))

    made = 0
    for i, loc in enumerate(PEDS):
        ped = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(*loc),
                                         unreal.Rotator(pitch=0.0, yaw=45.0 * i, roll=0.0))
        ped.set_actor_label("S3_Ped_%02d" % i)
        ped.set_folder_path(FOLDER)
        made += 1

    # If a RecastNavMesh already exists, make it runtime-dynamic for PIE.
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.RecastNavMesh):
            for prop in ("runtime_generation", "runtime_generation_type"):
                try:
                    a.set_editor_property(prop, unreal.RuntimeGenerationType.DYNAMIC)
                    print("NAVGEN", prop, "ok")
                    break
                except Exception as exc:
                    print("NAVGENERR", prop, repr(exc))

    unreal.EditorLevelLibrary.save_current_level()
    print("[S3P] removed", removed, "peds", made, "SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())

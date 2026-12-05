"""Stage 3 moving traffic: four City Sample cars on the inner E-W lanes.

The project already has a working spline-following traffic Blueprint from the
earlier city prototype.  A Stage 3 copy is used so the original asset and the
validated Stage 2 level are untouched.  Cars use the signal-gate logic in that
Blueprint: they stop before the intersection when the E-W phase is red.
"""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary

SRC_BP = "/Game/City/Blueprints/BP_TrafficVehicleFinal"
BP = "/Game/City/Stage3/Blueprints/BP_TrafficVehicle_S3"
ROUTE_BP = "/Game/City/Blueprints/BP_TrafficRoute"
FOLDER = "City/Stage3/Traffic"
VEH = "/Game/CitySampleVehicles/"

# (name, points, start_distance, speed, mesh)
ROUTES = [
    ("East_A", [(-11200.0, -450.0, 0.0), (11200.0, -450.0, 0.0)], 4000.0, 760.0,
     VEH + "vehicle02_Car/Mesh/SM_vehCar_vehicle02_LOD"),
    ("East_B", [(-11200.0, -450.0, 0.0), (11200.0, -450.0, 0.0)], 10800.0, 760.0,
     VEH + "vehicle05_Car/Mesh/SM_vehCar_vehicle05_LOD"),
    ("West_A", [(11200.0, 450.0, 0.0), (-11200.0, 450.0, 0.0)], 3500.0, 800.0,
     VEH + "vehicle12_Car/Mesh/SM_vehCar_vehicle12_LOD"),
    ("West_B", [(11200.0, 450.0, 0.0), (-11200.0, 450.0, 0.0)], 10000.0, 800.0,
     VEH + "vehicle13_Car/Mesh/SM_vehCar_vehicle13_LOD"),
]
# Gate is 9200 cm from either route start, i.e. x = -2000 / +2000.
GATE = 9200.0


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        label = a.get_actor_label()
        if label.startswith("S3_Route_") or label.startswith("S3_Traffic_"):
            EAS.destroy_actor(a)
            n += 1
    return n


def set_prop(actor, names, value):
    for name in names:
        try:
            actor.set_editor_property(name, value)
            return True
        except Exception:
            pass
    return False


def run():
    removed = remove()
    if not EAL.does_directory_exist("/Game/City/Stage3/Blueprints"):
        EAL.make_directory("/Game/City/Stage3/Blueprints")
    if not EAL.does_asset_exist(BP):
        if not EAL.duplicate_asset(SRC_BP, BP):
            raise RuntimeError("could not duplicate traffic BP")
        EAL.save_asset(BP, only_if_is_dirty=False)
    vehicle_bp = EAL.load_asset(BP)
    route_bp = EAL.load_asset(ROUTE_BP)
    if not vehicle_bp or not route_bp:
        raise RuntimeError("traffic Blueprint assets missing")

    for name, points, start, speed, mesh_path in ROUTES:
        route = EAS.spawn_actor_from_class(route_bp.generated_class(),
                                           unreal.Vector(0, 0, 0),
                                           unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
        route.set_actor_label("S3_Route_" + name)
        route.set_folder_path(FOLDER)
        route.set_actor_hidden_in_game(True)
        spline = route.get_component_by_class(unreal.SplineComponent)
        spline.clear_spline_points(False)
        for point in points:
            spline.add_spline_point(unreal.Vector(*point),
                                    unreal.SplineCoordinateSpace.WORLD, False)
        spline.update_spline()

        car = EAS.spawn_actor_from_class(vehicle_bp.generated_class(),
                                         unreal.Vector(0, 0, 0),
                                         unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
        car.set_actor_label("S3_Traffic_" + name)
        car.set_folder_path(FOLDER)
        mesh = car.get_component_by_class(unreal.StaticMeshComponent)
        mesh.set_static_mesh(EAL.load_asset(mesh_path))
        mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        # The City Sample LOD0 car is ~60-70k primitives; LOD2 is sufficient for
        # moving background traffic and keeps the Stage 3 frame budget sane.
        try:
            mesh.set_editor_property("forced_lod_model", 2)
        except Exception as exc:
            print("LOD_SET_FAILED", name, repr(exc))
        for prop, value in (
            (("route", "Route"), route),
            (("spline", "Spline"), spline),
            (("distance", "Distance"), float(start)),
            (("speed", "Speed"), 0.0),
            (("desired_speed", "DesiredSpeed"), float(speed)),
            (("gate1", "Gate1"), GATE),
            (("gate2", "Gate2"), 9999999.0),
            (("gate3", "Gate3"), 9999999.0),
            (("axis1", "Axis1"), 0),
            (("axis2", "Axis2"), 0),
            (("axis3", "Axis3"), 0),
        ):
            if not set_prop(car, prop, value):
                print("SET_FAILED", name, prop[0])

        loc = spline.get_location_at_distance_along_spline(
            float(start), unreal.SplineCoordinateSpace.WORLD)
        rot = spline.get_rotation_at_distance_along_spline(
            float(start), unreal.SplineCoordinateSpace.WORLD)
        car.set_actor_location_and_rotation(loc, rot, False, False)
        print("CAR", name, loc, "speed", speed)

    unreal.EditorLevelLibrary.save_current_level()
    print("[S3T] removed", removed, "cars", len(ROUTES), "SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())

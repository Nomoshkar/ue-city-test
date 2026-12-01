"""Create route splines and place ten moving traffic vehicles."""
import sys
import math
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.bpgen as bg
importlib.reload(ue)
importlib.reload(bg)
EAS = ue.EAS
M = lambda n: unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/" + n)


def ensure_route_bp():
    path = "/Game/City/Blueprints/BP_TrafficRoute"
    bp = unreal.EditorAssetLibrary.load_asset(path)
    if bp:
        return bp
    bp = bg.create_bp("BP_TrafficRoute", unreal.Actor)
    bg.add_component(bp, "Spline", unreal.SplineComponent)
    bg.compile_bp(bp)
    bg.save(bp)
    return bp


def dist2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def gate_distance(points, gate):
    total = 0.0
    best = None
    for i in range(len(points) - 1):
        ax, ay = points[i][0], points[i][1]
        bx, by = points[i + 1][0], points[i + 1][1]
        abx, aby = bx - ax, by - ay
        apx, apy = gate[0] - ax, gate[1] - ay
        denom = abx * abx + aby * aby
        t = 0.0 if denom < 1e-6 else max(0.0, min(1.0, (apx * abx + apy * aby) / denom))
        projx, projy = ax + abx * t, ay + aby * t
        d = math.hypot(gate[0] - projx, gate[1] - projy)
        seglen = math.hypot(abx, aby)
        if best is None or d < best[0]:
            best = (d, total + t * seglen)
        total += seglen
    return best[1] if best else 0.0


ROUTES = [
    dict(name="E_Through", points=[(-11500, -250), (11500, -250)],
         gates=[(-9900, -250, 0), (-1400, -250, 0), (7100, -250, 0)],
         start=4200, car="SM_Car_Sedan", paint="M_Paint_Silver", speed=880),
    dict(name="W_Through", points=[(11500, 250), (-11500, 250)],
         gates=[(9900, 250, 0), (1400, 250, 0), (-7100, 250, 0)],
         start=4200, car="SM_Car_SUV", paint="M_Paint_Black", speed=820),
    dict(name="Central_N", points=[(250, -7000), (250, 7000)],
         gates=[(250, -1400, 1)], start=3300, car="SM_Car_Taxi",
         paint="M_Paint_Taxi", speed=760),
    dict(name="Central_S", points=[(-250, 7000), (-250, -7000)],
         gates=[(-250, 1400, 1)], start=3300, car="SM_Car_Van",
         paint="M_Paint_White", speed=720),
    dict(name="West_N", points=[(-8250, -7000), (-8250, 7000)],
         gates=[(-8250, -1400, 1)], start=3400, car="SM_Car_Red",
         paint="M_Paint_Red", speed=780),
    dict(name="West_S", points=[(-8750, 7000), (-8750, -7000)],
         gates=[(-8750, 1400, 1)], start=3400, car="SM_Car_Blue",
         paint="M_Paint_Blue", speed=800),
    dict(name="East_N", points=[(8250, -7000), (8250, 7000)],
         gates=[(8250, -1400, 1)], start=3200, car="SM_Car_Sedan",
         paint="M_Paint_White", speed=840),
    dict(name="East_S", points=[(8750, 7000), (8750, -7000)],
         gates=[(8750, 1400, 1)], start=3200, car="SM_Car_SUV",
         paint="M_Paint_Black", speed=820),
    dict(name="E_to_S", points=[(-4000, -250), (8000, -250), (8400, -250), (8650, -350),
                                (8750, -600), (8750, -1500), (8750, -7000)],
         gates=[(7100, -250, 0)], start=3000, car="SM_Car_Taxi",
         paint="M_Paint_Taxi", speed=740),
    dict(name="W_to_N", points=[(4000, 250), (1000, 250), (500, 250), (300, 350),
                                (250, 600), (250, 1500), (250, 7000)],
         gates=[(1400, 250, 0)], start=2200, car="SM_Car_Van",
         paint="M_Paint_White", speed=720),
]


def place():
    route_bp = ensure_route_bp()
    vehicle_bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Blueprints/BP_TrafficVehicle")
    if not vehicle_bp:
        return "vehicle BP missing"
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("CITY_Route_") or a.get_actor_label().startswith("CITY_Vehicle_"):
            EAS.destroy_actor(a)
    # create route splines
    route_components = {}
    for spec in ROUTES:
        route = EAS.spawn_actor_from_class(route_bp.generated_class(), unreal.Vector(0, 0, 0),
                                           unreal.Rotator(0, 0, 0))
        route.set_actor_label("CITY_Route_" + spec["name"])
        route.set_folder_path("City/Traffic/Routes")
        route.set_actor_hidden_in_game(True)
        spline = route.get_component_by_class(unreal.SplineComponent)
        spline.clear_spline_points(False)
        for (x, y) in spec["points"]:
            spline.add_spline_point(unreal.Vector(x, y, 8.0),
                                    unreal.SplineCoordinateSpace.WORLD, False)
        spline.update_spline()
        route_components[spec["name"]] = spline

    made = 0
    for spec in ROUTES:
        spline = route_components[spec["name"]]
        car = EAS.spawn_actor_from_class(vehicle_bp.generated_class(), unreal.Vector(0, 0, 0),
                                         unreal.Rotator(0, 0, 0))
        car.set_actor_label("CITY_Vehicle_" + spec["name"])
        car.set_folder_path("City/Traffic/Vehicles")
        mesh_comp = car.get_component_by_class(unreal.StaticMeshComponent)
        mesh_comp.set_static_mesh(unreal.EditorAssetLibrary.load_asset("/Game/City/Meshes/Vehicles/" + spec["car"]))
        mesh_comp.set_material(0, M(spec["paint"]))
        # Set BP variables (try exact then lower-case spellings).
        vals = {
            "Spline": spline,
            "Distance": float(spec["start"]),
            "Speed": 0.0,
            "DesiredSpeed": float(spec["speed"]),
            "Gate1": 9999999.0, "Gate2": 9999999.0, "Gate3": 9999999.0,
            "Axis1": 0, "Axis2": 0, "Axis3": 0,
        }
        for i, (gx, gy, axis) in enumerate(spec["gates"][:3]):
            vals["Gate" + str(i + 1)] = gate_distance(spec["points"], (gx, gy))
            vals["Axis" + str(i + 1)] = int(axis)
        for key, value in vals.items():
            for candidate in (key, key[0].lower() + key[1:]):
                try:
                    car.set_editor_property(candidate, value)
                    break
                except Exception:
                    continue
        start = float(spec["start"])
        loc = spline.get_location_at_distance_along_spline(start, unreal.SplineCoordinateSpace.WORLD)
        rot = spline.get_rotation_at_distance_along_spline(start, unreal.SplineCoordinateSpace.WORLD)
        car.set_actor_location_and_rotation(loc, rot, False, False)
        made += 1
    ue.save_level()
    return "routes and vehicles placed: " + str(made)


if __name__ == "__main__":
    print(place())

"""Make vehicle/signal data instance-editable and apply per-actor values."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.place_traffic as pt
importlib.reload(ue)
importlib.reload(pt)
EAS = ue.EAS


def make_editable(bp, names):
    for n in names:
        try:
            unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, n, True)
        except Exception as e:
            print("editable fail", n, e)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(bp.get_path_name().split(".")[0])


def run():
    vb = unreal.EditorAssetLibrary.load_asset("/Game/City/Blueprints/BP_TrafficVehicle")
    sb = unreal.EditorAssetLibrary.load_asset("/Game/City/Blueprints/BP_TrafficSignal")
    make_editable(vb, ["Spline", "Distance", "DesiredSpeed", "Gate1", "Gate2", "Gate3",
                       "Axis1", "Axis2", "Axis3"])
    make_editable(sb, ["Axis"])

    # build route spline lookup
    routes = {}
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("CITY_Route_"):
            routes[a.get_actor_label().replace("CITY_Route_", "")] = a.get_component_by_class(unreal.SplineComponent)
    vehicles = {}
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("CITY_Vehicle_"):
            vehicles[a.get_actor_label().replace("CITY_Vehicle_", "")] = a
    results = []
    for spec in pt.ROUTES:
        car = vehicles.get(spec["name"])
        spline = routes.get(spec["name"])
        if not car or not spline:
            results.append(spec["name"] + " MISSING")
            continue
        vals = {
            "spline": spline,
            "distance": float(spec["start"]),
            "desired_speed": float(spec["speed"]),
            "gate1": 9999999.0, "gate2": 9999999.0, "gate3": 9999999.0,
            "axis1": 0, "axis2": 0, "axis3": 0,
        }
        for i, (gx, gy, axis) in enumerate(spec["gates"][:3]):
            vals["gate" + str(i + 1)] = pt.gate_distance(spec["points"], (gx, gy))
            vals["axis" + str(i + 1)] = int(axis)
        for k, v in vals.items():
            try:
                car.set_editor_property(k, v)
            except Exception as e:
                results.append(spec["name"] + " set " + k + " ERR " + repr(e))
        loc = spline.get_location_at_distance_along_spline(float(spec["start"]), unreal.SplineCoordinateSpace.WORLD)
        rot = spline.get_rotation_at_distance_along_spline(float(spec["start"]), unreal.SplineCoordinateSpace.WORLD)
        car.set_actor_location_and_rotation(loc, rot, False, False)
        results.append(spec["name"] + " ok")
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("CITY_Signal_"):
            axis = 1 if ("North" in a.get_actor_label() or "South" in a.get_actor_label()) else 0
            try:
                a.set_editor_property("axis", axis)
            except Exception as e:
                results.append(a.get_actor_label() + " axis ERR " + repr(e))
    ue.save_level()
    return " | ".join(results[:12])


if __name__ == "__main__":
    print(run())

"""Place 12 working traffic signals around the three downtown intersections."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
importlib.reload(ue)
EAS = ue.EAS
M = lambda n: unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/" + n)


def place():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Blueprints/BP_TrafficSignal")
    if not bp:
        return "signal BP missing"
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("CITY_Signal_"):
            EAS.destroy_actor(a)
    body_mesh = unreal.EditorAssetLibrary.load_asset("/Game/City/Meshes/Props/SM_TrafficSignal")
    sphere = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
    red = M("M_Signal_RedOn")
    yellow = M("M_Signal_YellowOn")
    green = M("M_Signal_GreenOn")

    # (label, x, y, yaw, axis)
    spots = []
    for cx in (-8500, 0, 8500):
        spots.append(("East", cx + 1000, 1000, 180.0, 0))
        spots.append(("West", cx - 1000, -1000, 0.0, 0))
        spots.append(("North", cx - 1000, 1000, -90.0, 1))
        spots.append(("South", cx + 1000, -1000, 90.0, 1))
    made = 0
    for name, x, y, yaw, axis in spots:
        actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(x, y, ue.PODIUM_Z if hasattr(ue, 'PODIUM_Z') else 15.0),
                                           unreal.Rotator(pitch=0, yaw=yaw, roll=0))
        actor.set_actor_label("CITY_Signal_" + name + "_" + str(int(x)) + "_" + str(int(y)))
        actor.set_folder_path("City/Signals")
        try:
            actor.set_editor_property("axis", axis)
        except Exception:
            pass
        try:
            actor.set_actor_tick_interval(0.15)
        except Exception:
            pass
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        for comp in comps:
            n = comp.get_name()
            if "Body" in n:
                comp.set_static_mesh(body_mesh)
                comp.set_relative_location(unreal.Vector(0, 0, 0), False, False)
            elif "Red" in n:
                comp.set_static_mesh(sphere)
                comp.set_material(0, red)
                comp.set_relative_location(unreal.Vector(35, 585, 600), False, False)
                comp.set_relative_scale3d(unreal.Vector(0.24, 0.24, 0.24))
                comp.set_visibility(False, False)
            elif "Yellow" in n:
                comp.set_static_mesh(sphere)
                comp.set_material(0, yellow)
                comp.set_relative_location(unreal.Vector(35, 585, 560), False, False)
                comp.set_relative_scale3d(unreal.Vector(0.24, 0.24, 0.24))
                comp.set_visibility(False, False)
            elif "Green" in n:
                comp.set_static_mesh(sphere)
                comp.set_material(0, green)
                comp.set_relative_location(unreal.Vector(35, 585, 520), False, False)
                comp.set_relative_scale3d(unreal.Vector(0.24, 0.24, 0.24))
                comp.set_visibility(False, False)
        # Show a sensible static default in the editor (red)
        for comp in comps:
            if "Red" in comp.get_name():
                comp.set_visibility(True, False)
        made += 1
    ue.save_level()
    return "signals placed: " + str(made)


if __name__ == "__main__":
    print(place())


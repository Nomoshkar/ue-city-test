"""Place four Stage 2 traffic signals and set a plausible static light state."""
import sys

import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
FOLDER = "City/Stage2/Signals"
BP = "/Game/City/Blueprints/BP_TrafficSignal"
BODY = "/Game/City/Meshes/Props/SM_TrafficSignal"
SPHERE = "/Engine/BasicShapes/Sphere"
M = lambda n: EAL.load_asset("/Game/City/Materials/Instances/" + n)

# Pinwheel arm orientation, matching the Stage 1 intersection:
# NW arm +X, NE arm -Y, SE arm -X, SW arm +Y.
# (label, x, y, yaw, axis, state)
SPOTS = [
    ("NW", -1450.0, 1450.0, 270.0, 0, "green"),
    ("NE", 1450.0, 1450.0, 180.0, 0, "red"),
    ("SE", 1450.0, -1450.0, 90.0, 1, "green"),
    ("SW", -1450.0, -1450.0, 0.0, 1, "red"),
]


def remove():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ST2_Signal_"):
                EAS.destroy_actor(a)
                n += 1
        except Exception:
            pass
    return n


def configure(actor, state, body, sphere, red, yellow, green):
    comps = actor.get_components_by_class(unreal.StaticMeshComponent)
    for comp in comps:
        name = comp.get_name()
        if "Body" in name:
            comp.set_static_mesh(body)
            comp.set_relative_location(unreal.Vector(0, 0, 0), False, False)
        elif "Red" in name:
            comp.set_static_mesh(sphere)
            comp.set_material(0, red)
            comp.set_relative_location(unreal.Vector(34, 582, 600), False, False)
            comp.set_relative_scale3d(unreal.Vector(0.21, 0.21, 0.21))
            comp.set_visibility(state == "red", False)
        elif "Yellow" in name:
            comp.set_static_mesh(sphere)
            comp.set_material(0, yellow)
            comp.set_relative_location(unreal.Vector(34, 582, 560), False, False)
            comp.set_relative_scale3d(unreal.Vector(0.21, 0.21, 0.21))
            comp.set_visibility(False, False)
        elif "Green" in name:
            comp.set_static_mesh(sphere)
            comp.set_material(0, green)
            comp.set_relative_location(unreal.Vector(34, 582, 520), False, False)
            comp.set_relative_scale3d(unreal.Vector(0.21, 0.21, 0.21))
            comp.set_visibility(state == "green", False)


def run():
    removed = remove()
    bp = EAL.load_asset(BP)
    if not bp:
        return "missing signal BP"
    body = EAL.load_asset(BODY)
    sphere = EAL.load_asset(SPHERE)
    red, yellow, green = M("M_Signal_RedOn"), M("M_Signal_YellowOn"), M("M_Signal_GreenOn")
    made = 0
    for name, x, y, yaw, axis, state in SPOTS:
        actor = EAS.spawn_actor_from_class(bp.generated_class(),
                                           unreal.Vector(x, y, 15.0),
                                           unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0))
        actor.set_actor_label("ST2_Signal_" + name)
        actor.set_folder_path(FOLDER)
        try:
            actor.set_editor_property("axis", axis)
        except Exception as exc:
            print("axis failed", name, repr(exc))
        configure(actor, state, body, sphere, red, yellow, green)
        made += 1
    ue.save_level()
    print("[ST2S] removed", removed, "made", made)
    return "OK"


if __name__ == "__main__":
    print(run())

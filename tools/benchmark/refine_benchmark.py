"""Refine composition, daylight, and street detail in the benchmark level."""
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
import benchmark.build_corner as bc
importlib.reload(ue)
importlib.reload(cap)
importlib.reload(bc)

LEVEL = "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark"


def set_bottom(actor, x, y, z):
    origin, extent = actor.get_actor_bounds(False)
    actor.set_actor_location(unreal.Vector(x, y, z + extent.z - origin.z), False, False)


def run():
    ok = ue.LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    print("[REFINE] load", ok)
    if not ok:
        return "load failed"

    # Move the landmark tower back so the hero block owns the corner.
    for a in ue.EAS.get_all_level_actors():
        if a.get_actor_label() == "BENCH_Tower_CHA":
            set_bottom(a, -9000, 7000, 15)
            print("[REFINE] moved tower")

    # Higher, softer daylight from the camera side.
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-38, yaw=45, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 8.0)
            c.set_editor_property("temperature", 6200.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=250, b=240, a=255))
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 2.5)
            try:
                c.recapture_sky()
            except Exception:
                pass
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 1.0)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.0)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.3)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.12)
            a.set_editor_property("settings", s)

    # Move the parked car closer to the viewing corner.
    for a in ue.EAS.get_all_level_actors():
        if a.get_actor_label() == "BENCH_ParkedCar":
            a.set_actor_location(unreal.Vector(2600, -700, 0), False, False)
            a.set_actor_rotation(unreal.Rotator(0, 180, 0), False)
            print("[REFINE] moved car")

    # Add two more real scanned trees and tree pits on the approach sidewalks.
    tree = bc.PH + "/tree_small_02_4k/StaticMeshes/tree_small_02_4k"
    for i, (x, y, s) in enumerate(((-1500, 2600, 1.5), (-2600, -1700, 1.4), (1200, 6400, 1.3))):
        bc.spawn_mesh(tree, (x, y, 15), 20 + i * 70, s, "BENCH_Tree_Extra_" + str(i))
        pit = bc.cube("BENCH_TreePit_" + str(i), (x, y, 15.4), (160, 160, 2),
                      bc.load_mi("MI_Bench_Paint_Dark"), "City/Benchmark/Props", collision=False)

    # Warm fill for the hero's shaded ground-floor entrances.
    fill = ue.spawn_actor(unreal.PointLight, (1200, 1400, 420), (0, 0, 0),
                          "BENCH_StreetFill", "City/Benchmark/Lighting")
    c = fill.light_component
    c.set_editor_property("intensity", 900.0)
    c.set_editor_property("attenuation_radius", 1400.0)
    c.set_editor_property("light_color", unreal.Color(r=255, g=225, b=190, a=255))
    try:
        c.set_editor_property("cast_shadows", False)
    except Exception:
        pass

    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("benchmark3_hero", (-6500, -7500, 2600), (3200, 3200, 1200), 60.0),
        ("benchmark3_street", (-1300, -1500, 180), (2600, 2600, 750), 72.0),
        ("benchmark3_corner", (500, -1200, 180), (1350, 2800, 550), 68.0),
        ("benchmark3_aerial", (-9000, -11000, 6000), (2500, 3000, 800), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            print("[REFINE] capture", name, exc)
    print("[REFINE] shots", shots)
    ue.save_level()
    return shots


if __name__ == "__main__":
    print(run())

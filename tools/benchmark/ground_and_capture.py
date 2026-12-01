"""Ground the prefabs and recapture from lower, human-scale views."""
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
importlib.reload(ue)
importlib.reload(cap)

LEVEL = "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v3"


def run():
    ok = ue.LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    print("[GROUND] load", ok)
    if not ok:
        return "load failed"
    for a in ue.EAS.get_all_level_actors():
        lab = a.get_actor_label()
        if lab in ("BENCH_Hero_CHA", "BENCH_Tower_CHA"):
            loc = a.get_actor_location()
            a.set_actor_location(unreal.Vector(loc.x, loc.y, 143.0), False, False)
            print("[GROUND] set", lab, "z=143")
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-35, yaw=90, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 7.0)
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
    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("benchmark5_hero", (-5000, -6500, 1000), (3000, 3500, 900), 58.0),
        ("benchmark5_street", (-1800, -2400, 180), (2200, 2300, 700), 70.0),
        ("benchmark5_storefront", (0, -2000, 250), (2000, 1500, 450), 68.0),
        ("benchmark5_aerial", (-9000, -11000, 5000), (3000, 3000, 600), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            print("[GROUND] capture", name, exc)
    print("[GROUND] shots", shots)
    ue.save_level()
    return shots


if __name__ == "__main__":
    print(run())


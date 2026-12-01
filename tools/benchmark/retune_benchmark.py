"""Retune the benchmark daylight and recapture the fixed views."""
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

LEVEL = "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark"


def run():
    ok = ue.LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    print("[RETUNE] load", ok)
    if not ok:
        return "load failed"
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-24, yaw=45, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 7.0)
            c.set_editor_property("temperature", 6200.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=250, b=240, a=255))
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 2.0)
            try:
                c.recapture_sky()
            except Exception:
                pass
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.8)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.5)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.3)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.12)
            a.set_editor_property("settings", s)
    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("benchmark2_hero", (-5200, -6500, 2600), (4200, 4200, 1200), 60.0),
        ("benchmark2_street", (-1600, -900, 180), (3500, 3600, 750), 72.0),
        ("benchmark2_storefront", (200, 2600, 260), (1350, 3000, 520), 68.0),
        ("benchmark2_aerial", (-10000, -12000, 8000), (3000, 3000, 800), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as exc:
            print("[RETUNE] capture", name, exc)
    print("[RETUNE]", shots)
    ue.save_level()
    return shots


if __name__ == "__main__":
    print(run())

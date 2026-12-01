"""Neutral-light beauty capture of the saved CHA prefab probe."""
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

PROBE = "/Game/City/Benchmark/Levels/Lvl_PrefabProbe2"
CITY = ue.LEVEL_PATH


def run():
    ok = ue.LES.load_level(PROBE, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    print("[BEAUTY] load", ok)
    if not ok:
        return "load failed"
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-30, yaw=270, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 5.0)
            c.set_editor_property("temperature", 6500.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=255, b=255, a=255))
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 1.2)
            try:
                c.recapture_sky()
            except Exception:
                pass
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.5)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.0)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.3)
            a.set_editor_property("settings", s)
    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("prefab_beauty_tower", (12000, 15000, 6000), (0, 0, 6000), 50.0),
        ("prefab_beauty_hero", (9000, 13000, 2500), (5000, 0, 1500), 55.0),
        ("prefab_beauty_close", (5000, 8000, 900), (5000, 0, 800), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as e:
            print("[BEAUTY] capture error", name, e)
    print("[BEAUTY] shots", shots)
    ue.save_level()
    ue.LES.load_level(CITY, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    return shots


if __name__ == "__main__":
    print(run())

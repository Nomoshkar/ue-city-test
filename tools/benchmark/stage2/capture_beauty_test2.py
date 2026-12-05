"""Second preview pass: fixed south/corner cameras and far skyline."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.capture as cap
importlib.reload(cap)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def pp_volume():
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            return a
    return None


def set_capture_exposure(pp):
    s = pp.get_editor_property("settings")
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
    s.set_editor_property("override_auto_exposure_min_brightness", True)
    s.set_editor_property("auto_exposure_min_brightness", 0.85)
    s.set_editor_property("override_auto_exposure_max_brightness", True)
    s.set_editor_property("auto_exposure_max_brightness", 0.85)
    s.set_editor_property("auto_exposure_bias", 1.0)
    s.set_editor_property("override_auto_exposure_bias", False)
    pp.set_editor_property("settings", s)


def set_game_exposure(pp):
    s = pp.get_editor_property("settings")
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("auto_exposure_bias", -1.0)
    s.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("settings", s)


pp = pp_volume()
set_capture_exposure(pp)
SHOTS = [
    ("stage2_test_street2", (-10200, 700, 195), (11500, -300, 850), 55.0),
    ("stage2_test_south2", (3915, -1780, 200), (3915, 3200, 1100), 56.0),
    ("stage2_test_corner2", (-3100, -1700, 185), (2600, 1600, 700), 62.0),
    ("stage2_test_aerial2", (-14500, -14500, 9500), (1200, 1200, 600), 58.0),
    ("stage2_test_hero2", (-2650, -1200, 190), (3915, 5200, 1400), 55.0),
]
for name, loc, target, fov in SHOTS:
    try:
        print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)
    except Exception as exc:
        print("ERR", name, repr(exc), flush=True)
set_game_exposure(pp)
print("RESTORED")

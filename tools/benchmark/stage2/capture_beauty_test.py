"""Preview the Stage 2 final beauty camera positions."""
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
    ("stage2_test_hero", (-2650, -1200, 190), (3915, 5200, 1400), 55.0),
    ("stage2_test_street", (-10200, 700, 195), (11500, -300, 850), 55.0),
    ("stage2_test_corner", (-2500, -2500, 185), (1900, 1900, 650), 65.0),
    ("stage2_test_south", (3800, -1270, 195), (3800, 2800, 1050), 58.0),
    ("stage2_test_aerial", (-12000, -12000, 8500), (1000, 1000, 700), 58.0),
    ("stage2_test_rear", (9000, 13000, 2500), (3000, 3500, 900), 58.0),
]
for name, loc, target, fov in SHOTS:
    try:
        print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)
    except Exception as exc:
        print("ERR", name, repr(exc), flush=True)
set_game_exposure(pp)
print("RESTORED")

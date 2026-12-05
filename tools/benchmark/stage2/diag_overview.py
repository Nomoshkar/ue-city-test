"""Block overview, south wall and rear views for Stage 2 review."""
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
    ("st2_block_aerial", (-13500, -13500, 9000), (500, 500, 700), 62.0),
    ("st2_block_aerial_ne", (13500, 13500, 8000), (-500, -500, 700), 62.0),
    ("st2_south_wall", (8500, -3800, 1700), (2500, 3000, 1300), 64.0),
    ("st2_south_corner", (-2000, -4200, 420), (3500, 1200, 900), 62.0),
    ("st2_rear_north", (5000, 9000, 1300), (3500, 4000, 1500), 60.0),
]
for name, loc, target, fov in SHOTS:
    try:
        print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)
    except Exception as exc:
        print("ERR", name, repr(exc), flush=True)

set_game_exposure(pp)
print("RESTORED game exposure")

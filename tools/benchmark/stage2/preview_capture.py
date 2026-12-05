"""Capture quick preview stills using the Stage 1 capture exposure, then restore."""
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
    ("st2_preview_start", (-1800, -1800, 190), (2500, 2500, 600), 60.0),
    ("st2_preview_street", (-300, -1200, 190), (2600, 2000, 450), 58.0),
    ("st2_preview_corner", (900, -200, 190), (2500, 2000, 350), 58.0),
    ("st2_preview_aerial", (-7000, -9000, 4000), (3000, 4000, 600), 55.0),
]
for name, loc, target, fov in SHOTS:
    try:
        print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)
    except Exception as exc:
        print("ERR", name, repr(exc), flush=True)

set_game_exposure(pp)
print("RESTORED game exposure")

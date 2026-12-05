"""Preview the Stage 2 furniture, signals and intersection dressing."""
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
    ("st2_furn_intersection", (-2650, -2650, 330), (1200, 1200, 380), 74.0),
    ("st2_furn_plaza", (-1550, -1550, 280), (-2750, -2750, 120), 62.0),
    ("st2_furn_north_walk", (-5200, 980, 235), (-2600, 1880, 220), 60.0),
    ("st2_furn_shelter", (5700, -350, 240), (4300, -1650, 140), 58.0),
    ("st2_signal_nw", (-200, 800, 400), (-870, 1415, 540), 48.0),
    ("st2_veh_street_east", (2600, -520, 250), (7800, -1150, 150), 62.0),
    ("st2_veh_bus", (3200, -260, 300), (4600, -1300, 170), 58.0),
    ("st2_end_east", (2200, 0, 260), (30000, 0, 400), 52.0),
    ("st2_end_north", (0, 2200, 260), (0, 30000, 400), 52.0),
]
for name, loc, target, fov in SHOTS:
    try:
        print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)
    except Exception as exc:
        print("ERR", name, repr(exc), flush=True)

set_game_exposure(pp)
print("RESTORED game exposure")

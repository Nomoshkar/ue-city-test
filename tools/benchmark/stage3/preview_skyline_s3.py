"""Preview the Stage 3 skyline material and horizon."""

import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.capture as cap
importlib.reload(cap)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def pp():
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            return a
    return None


p = pp()
s = p.get_editor_property("settings")
s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
s.set_editor_property("override_auto_exposure_min_brightness", True)
s.set_editor_property("auto_exposure_min_brightness", 0.85)
s.set_editor_property("override_auto_exposure_max_brightness", True)
s.set_editor_property("auto_exposure_max_brightness", 0.85)
s.set_editor_property("auto_exposure_bias", 1.0)
s.set_editor_property("override_auto_exposure_bias", False)
p.set_editor_property("settings", s)

for name, loc, target, fov in [
    ("s3_test_street", (-10200, 700, 195), (11500, -300, 850), 55.0),
    ("s3_test_aerial", (-14500, -14500, 9500), (1200, 1200, 600), 58.0),
    ("s3_test_end_east", (2200, 0, 260), (30000, 0, 400), 52.0),
]:
    print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)

s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
s.set_editor_property("auto_exposure_bias", -1.0)
s.set_editor_property("override_auto_exposure_bias", True)
p.set_editor_property("settings", s)
print("DONE")

"""Preview two pedestrian-focused hero angles."""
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
    ("s3_test_hero_people_a", (-2800, -3000, 220), (2500, 1800, 700), 62.0),
    ("s3_test_hero_people_b", (-2300, -3200, 200), (3000, 2200, 800), 60.0),
]:
    print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)

s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
s.set_editor_property("auto_exposure_bias", -1.0)
s.set_editor_property("override_auto_exposure_bias", True)
p.set_editor_property("settings", s)
print("DONE")

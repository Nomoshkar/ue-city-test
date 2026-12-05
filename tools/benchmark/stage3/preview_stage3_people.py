"""Preview Stage 3 people, traffic, signals and infill trim."""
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
    ("s3_test_plaza_people", (-3600, -3400, 260), (1200, 1200, 600), 62.0),
    ("s3_test_intersection", (-2800, -1500, 190), (2600, 1600, 700), 62.0),
    ("s3_test_street_cars", (-7000, -1500, 190), (9000, -300, 500), 58.0),
]:
    print("SHOT", cap.capture_view(name, loc, target, 1600, 900, fov), flush=True)

s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
s.set_editor_property("auto_exposure_bias", -1.0)
s.set_editor_property("override_auto_exposure_bias", True)
p.set_editor_property("settings", s)
print("DONE")

"""Environment tuning and corrected modular showcase."""
import sys
import importlib
import math
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.showcase as sh
importlib.reload(ue)
importlib.reload(sh)
EAS = ue.EAS


def tune_environment():
    for a in EAS.get_all_level_actors():
        label = a.get_actor_label()
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-28.0, yaw=45.0, roll=0.0), False)
            c = a.light_component
            c.set_editor_property("intensity", 6.0)
            c.set_editor_property("temperature", 6100.0)
            c.set_editor_property("use_temperature", True)
        elif isinstance(a, unreal.SkyLight):
            a.light_component.set_editor_property("intensity", 1.25)
        elif isinstance(a, unreal.ExponentialHeightFog):
            c = a.component
            c.set_editor_property("fog_density", 0.008)
            c.set_editor_property("fog_height_falloff", 0.25)
            c.set_editor_property("volumetric_fog_distance", 12000.0)
            c.set_editor_property("volumetric_fog_extinction_scale", 0.28)
        elif isinstance(a, unreal.VolumetricCloud):
            EAS.destroy_actor(a)
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.4)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 2.0)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.45)
            s.set_editor_property("override_vignette_intensity", True)
            s.set_editor_property("vignette_intensity", 0.22)
            a.set_editor_property("settings", s)


def fix_showcase():
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label() == "SHOW_Wall":
            a.set_actor_location(unreal.Vector(3800, -2600, 250), False, False)
    # move the glass/props in front of the wall by recreating showcase
    sh.showcase()
    # move the wall behind the new showcase objects
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == "SHOW_Wall":
            a.set_actor_location(unreal.Vector(3800, -2600, 250), False, False)
    tune_environment()
    from unreal_city.capture import capture_view
    path = capture_view("showcase2", (2300, -6000, 700), (3700, -3200, 300), 1600, 900, 80.0)
    ue.save_level()
    return path


if __name__ == "__main__":
    print(tune_environment())
    print(fix_showcase())


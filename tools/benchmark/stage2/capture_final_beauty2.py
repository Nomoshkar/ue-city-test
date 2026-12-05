"""Recapture the five Stage 2 beauty stills at true 2560x1440.

The shared RT_CityCapture asset is capped at 2048 px wide in this project, so
this script creates a transient 2560x1440 render target per shot instead.
"""
import os
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.capture as cap
importlib.reload(cap)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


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


def capture_hires(name, location, target, width=2560, height=1440, fov=55.0):
    world = UES.get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(
        world, int(width), int(height), unreal.TextureRenderTargetFormat.RTF_RGBA8)
    rot = cap.look_at(location, target)
    actor = EAS.spawn_actor_from_class(unreal.SceneCapture2D,
                                       unreal.Vector(*location), rot)
    actor.set_actor_label("Capture_" + name)
    comp = actor.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("fov_angle", float(fov))
    try:
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    except Exception:
        pass
    comp.capture_scene()
    out_dir = os.path.join(unreal.Paths.convert_relative_path_to_full(
        unreal.Paths.project_saved_dir()), "CityCaptures")
    os.makedirs(out_dir, exist_ok=True)
    fname = name if name.lower().endswith(".png") else name + ".png"
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)
    EAS.destroy_actor(actor)
    return os.path.join(out_dir, fname), rt.get_editor_property("size_x"), rt.get_editor_property("size_y")


pp = pp_volume()
set_capture_exposure(pp)
SHOTS = [
    ("stage2_final_hero", (-2650, -1200, 190), (3915, 5200, 1400), 55.0),
    ("stage2_final_street", (-10200, 700, 195), (11500, -300, 850), 55.0),
    ("stage2_final_corner", (-3100, -1700, 185), (2600, 1600, 700), 62.0),
    ("stage2_final_south", (5600, -1400, 210), (3915, 4000, 1150), 58.0),
    ("stage2_final_aerial", (-14500, -14500, 9500), (1200, 1200, 600), 58.0),
]
for name, loc, target, fov in SHOTS:
    try:
        print("SHOT", capture_hires(name, loc, target, 2560, 1440, fov), flush=True)
    except Exception as exc:
        print("ERR", name, repr(exc), flush=True)
set_game_exposure(pp)
unreal.EditorLevelLibrary.save_current_level()
print("RESTORED_AND_SAVED")

"""Unreal-native viewport capture helpers.

Uses a SceneCapture2D + TextureRenderTarget2D and exports a PNG.  This works
in the editor without relying on the active viewport being focused.
"""
import math
import os
import unreal

AT = unreal.AssetToolsHelpers.get_asset_tools()
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
RT_PATH = "/Game/City/Captures/RT_CityCapture"


def _get_render_target(width=1600, height=900):
    rt = unreal.EditorAssetLibrary.load_asset(RT_PATH)
    if rt is None:
        if not unreal.EditorAssetLibrary.does_directory_exist("/Game/City/Captures"):
            unreal.EditorAssetLibrary.make_directory("/Game/City/Captures")
        factory = unreal.TextureRenderTargetFactoryNew()
        rt = AT.create_asset("RT_CityCapture", "/Game/City/Captures",
                             unreal.TextureRenderTarget2D, factory)
    rt.set_editor_property("size_x", int(width))
    rt.set_editor_property("size_y", int(height))
    try:
        rt.set_editor_property("render_target_format", unreal.TextureRenderTargetFormat.RTF_RGBA8)
    except Exception:
        pass
    try:
        rt.set_editor_property("clear_color", unreal.LinearColor(0.02, 0.02, 0.02, 1.0))
    except Exception:
        pass
    unreal.EditorAssetLibrary.save_asset(RT_PATH)
    return rt


def look_at(from_loc, to_loc):
    dx = to_loc[0] - from_loc[0]
    dy = to_loc[1] - from_loc[1]
    dz = to_loc[2] - from_loc[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx * dx + dy * dy)))
    return unreal.Rotator(pitch=pitch, yaw=yaw, roll=0.0)


def capture_view(name, location, target, width=1600, height=900, fov=90.0, destroy_after=True):
    rt = _get_render_target(width, height)
    rot = look_at(location, target)
    cap = EAS.spawn_actor_from_class(
        unreal.SceneCapture2D,
        unreal.Vector(*location),
        rot)
    cap.set_actor_label("Capture_" + name)
    comp = cap.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("fov_angle", float(fov))
    try:
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    except Exception:
        pass
    comp.capture_scene()
    out_dir = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()),
                           "CityCaptures")
    os.makedirs(out_dir, exist_ok=True)
    fname = name if name.lower().endswith(".png") else name + ".png"
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)
    full = os.path.join(out_dir, fname)
    if destroy_after:
        EAS.destroy_actor(cap)
    return full


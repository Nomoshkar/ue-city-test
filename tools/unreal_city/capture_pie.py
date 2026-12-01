"""Capture a PNG from the PIE player camera using a game-world SceneCapture2D."""
import os
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.capture as cap
importlib.reload(cap)


def capture(name="pie_traffic.png", cam_offset=(0, 0, 0)):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if not world:
        return "no game world"
    pawns = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Pawn)
    if not pawns:
        return "no pawn"
    pawn = pawns[0]
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    if cam is None:
        return "no camera component"
    loc = cam.get_world_location()
    rot = cam.get_world_rotation()
    if cam_offset != (0, 0, 0):
        loc = loc + unreal.Vector(*cam_offset)
    rt = unreal.new_object(unreal.TextureRenderTarget2D)
    rt.set_editor_property("size_x", 1600)
    rt.set_editor_property("size_y", 900)
    try:
        rt.set_editor_property("render_target_format", unreal.TextureRenderTargetFormat.RTF_RGBA8)
    except Exception:
        pass
    caps = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.SceneCapture2D)
    if not caps:
        return "no scene capture actor in PIE world"
    sc = caps[0]
    sc.set_actor_location_and_rotation(loc, rot, False, False)
    comp = sc.capture_component2d
    comp.set_editor_property("texture_target", rt)
    try:
        comp.set_editor_property("fov_angle", cam.get_editor_property("field_of_view"))
    except Exception:
        pass
    try:
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    except Exception:
        pass
    comp.capture_scene()
    out_dir = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()),
                           "CityCaptures")
    os.makedirs(out_dir, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, name)
    return os.path.join(out_dir, name)


if __name__ == "__main__":
    print(capture())

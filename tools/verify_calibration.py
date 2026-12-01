import sys, math, os, time
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import importlib
import unreal_city.ue_helpers as ue
importlib.reload(ue)

sm = unreal.EditorAssetLibrary.load_asset("/Game/City/Meshes/Buildings/SM_CalibrationBuilding")
print("SM:", sm)
if sm:
    b = sm.get_bounds()
    print("bounds extent", b.box_extent, "origin", b.origin)
    try:
        print("num sections", sm.get_num_sections(0))
    except Exception as e:
        print("sections err", e)
    try:
        print("materials", [sm.get_material(i) for i in range(4)])
    except Exception as e:
        print("materials err", e)
    try:
        print("collision complexity", ue.SMS.get_collision_complexity(sm))
        print("simple collision count", ue.SMS.get_simple_collision_count(sm))
        print("verts", ue.SMS.get_number_verts(sm))
    except Exception as e:
        print("collision inspect err", e)

actors = ue.EAS.get_all_level_actors()
print("actors", [(a.get_actor_label(), a.get_class().get_name()) for a in actors])

# manual look-at
cam_loc = (-2600.0, -3600.0, 1900.0)
target = (0.0, 0.0, 1200.0)
dx, dy, dz = target[0]-cam_loc[0], target[1]-cam_loc[1], target[2]-cam_loc[2]
yaw = math.degrees(math.atan2(dy, dx))
pitch = math.degrees(math.atan2(dz, math.sqrt(dx*dx + dy*dy)))
rot = unreal.Rotator(pitch, yaw, 0)
print("camera", cam_loc, "rot", rot)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(*cam_loc), rot)
unreal.EditorLevelLibrary.editor_invalidate_viewports()
ue.save_level()
unreal.SystemLibrary.execute_console_command(None, "HighResShot 1440x900")
time.sleep(2.0)
print("screenshot requested")

root = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
for dirpath, dirnames, filenames in os.walk(os.path.join(root, "Screenshots")):
    for f in filenames:
        print("SHOT", os.path.join(dirpath, f))
print("DONE")


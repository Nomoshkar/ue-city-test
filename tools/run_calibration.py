"""First native build: new city level, environment, materials, calibration mesh."""
import sys
import math
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import importlib
import unreal_city.ue_helpers as ue
importlib.reload(ue)

ue.ensure_directories()

# --- new level ---
if not unreal.EditorAssetLibrary.does_asset_exist(ue.LEVEL_PATH):
    ue.new_level(ue.LEVEL_PATH)
else:
    ue.LES.load_level(ue.LEVEL_PATH, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)

# --- simple materials ---
brick = ue.create_material("M_Cal_Brick", (0.28, 0.055, 0.035, 1.0), 0.82, 0.0)
glass = ue.create_material("M_Cal_Glass", (0.02, 0.06, 0.09, 1.0), 0.08, 0.1,
                           emissive_color=(0.08, 0.16, 0.22, 1.0), emissive_strength=0.35)
asphalt = ue.create_material("M_Cal_Asphalt", (0.035, 0.037, 0.04, 1.0), 0.9, 0.0)

# --- environment ---
ue.setup_environment()

# --- temporary asphalt pad ---
pad = ue.spawn_static_mesh("/Engine/BasicShapes/Plane", (0, 0, 0), (0, 0, 0), "TempAsphaltPad",
                           material_override=[asphalt], folder="City/Environment")
pad.set_actor_scale3d(unreal.Vector(220, 220, 1))

# --- native calibration mesh ---
dm = ue.new_dynamic_mesh()
# 10 x 20 x 30m main volume, base at z=0
ue.append_box(dm, (0, 0, 1500), (1000, 2000, 3000), material_id=0)
# marker 2m block on +X
ue.append_box(dm, (600, 0, 100), (200, 200, 200), material_id=1)
# punched windows on the +X face (south-facing in world terms is -Y; this is just a test)
for z in (500, 900, 1300, 1700, 2100, 2500):
    for y in (-600, 0, 600):
        ue.append_box(dm, (502, y, z), (6, 150, 220), material_id=1)
# floor bands
for z in (450, 1450, 2450):
    ue.append_box(dm, (0, 1000, z), (1020, 120, 25), material_id=1)

sm = ue.bake_static_mesh(dm, "SM_CalibrationBuilding", ue.MESH_ROOT + "/Buildings",
                         enable_collision=True,
                         collision_mode=unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
ue.set_static_mesh_materials(sm, [brick, glass])
ue.add_simple_box_collision(sm)
ue.save_asset(sm.get_path_name().split(".")[0])

actor = ue.spawn_static_mesh(sm.get_path_name().split(".")[0], (0, 0, 0), (0, 0, 0),
                             "CalibrationBuilding", folder="City/Debug")

# --- camera + screenshot (non-fatal) ---
try:
    cam_loc = (-2600, -3600, 1900)
    cam_target = (0, 0, 1200)
    rot = ue.look_at_rotation(cam_loc, cam_target)
    ue.set_viewport_camera(cam_loc, (rot.pitch, rot.yaw, rot.roll))
    ue.save_level()
    ue.screenshot("Calibration")
except Exception as exc:
    ue.log("camera/screenshot skipped:", exc)

print("BUILD OK")
print("Level:", ue.LEVEL_PATH)
print("SM bounds:", sm.get_bounds().box_extent, sm.get_bounds().box_origin)
print("Sections:", sm.get_num_sections(0))
for i in range(sm.get_num_sections(0)):
    print("  material", i, sm.get_material(i))
print("Actors:", [a.get_actor_label() for a in ue.EAS.get_all_level_actors()][:30])





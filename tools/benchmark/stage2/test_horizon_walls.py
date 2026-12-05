"""Test City Sample wall meshes as cheap background facades."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
importlib.reload(cap)

EAS = ue.EAS
EAL = unreal.EditorAssetLibrary
FOLDER = "City/Stage2/_Test"
ROOT = "/Game/CitySampleBuildings/Building/"
CANDIDATES = [
    ("NYG_Wall06", ROOT + "NY/G/Kit_Bldg_NYG_L8_A/Mesh/SM_BLDG_NYG_L08_A_Wall_06_N1"),
    ("NYG_Wall08", ROOT + "NY/G/Kit_Bldg_NYG_L8_A/Mesh/SM_BLDG_NYG_L08_A_Wall_08_N1"),
    ("SFB_Wall01", ROOT + "SF/B/Kit_Bldg_SFB_L11_A/Mesh/SM_BLDG_SFB_L11_A_Wall_01_N1"),
    ("CHB_Wall02", ROOT + "CH/B/Kit_Bldg_CHB_L8_A/Mesh/SM_BLDG_CHB_L08_A_Wall_02_N1"),
]


def cleanup():
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ZZTEST_"):
                EAS.destroy_actor(a)
        except Exception:
            pass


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


cleanup()
for i, (label, path) in enumerate(CANDIDATES):
    mesh = EAL.load_asset(path)
    if not mesh:
        print("MISS", label, path)
        continue
    b = mesh.get_bounds()
    print("MESH", label, "origin", [round(v) for v in (b.origin.x, b.origin.y, b.origin.z)],
          "extent", [round(v) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)])
    for j, sm in enumerate(mesh.get_editor_property("static_materials")):
        mi = sm.get_editor_property("material_interface")
        print("   slot", j, mi.get_path_name() if mi else None)
    a = ue.spawn_static_mesh(path, (14000, -6000 + i * 6000, 15), (0, 90, 0),
                             "ZZTEST_" + label, folder=FOLDER)
    print("spawned", label)

pp = pp_volume()
set_capture_exposure(pp)
print("SHOT", cap.capture_view("st2_test_walls", (6500, 0, 900), (14000, 0, 1300), 1600, 900, 60.0))
print("SHOT", cap.capture_view("st2_test_walls_close", (10500, 0, 400), (14000, -6000, 900), 1600, 900, 65.0))
set_game_exposure(pp)
cleanup()
print("DONE")

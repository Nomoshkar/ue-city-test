"""Spawn one row of candidate props, capture, then a row of vehicles, capture, clean up.

Used only to confirm pivot/orientation conventions before the furniture pass.
"""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
importlib.reload(cap)

EAS = ue.EAS
FOLDER = "City/Stage2/_Test"


def cleanup():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ZZTEST_"):
                EAS.destroy_actor(a)
                n += 1
        except Exception:
            pass
    return n


def spawn(mesh, x, y, z, yaw, label, scale=1.0):
    a = ue.spawn_static_mesh(mesh, (x, y, z), (0, yaw, 0), "ZZTEST_" + label, folder=FOLDER)
    if scale != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return a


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


print("cleaned", cleanup())
P = "/Game/City/Meshes/Props/"
furniture = [
    ("TreeA", P + "SM_Tree_A", -2700),
    ("TreeB", P + "SM_Tree_B", -2300),
    ("TreeC", P + "SM_Tree_C", -1900),
    ("Bench", P + "SM_Bench", -1400),
    ("Shelter", P + "SM_BusShelter", -600),
    ("Hydrant", P + "SM_Hydrant", 300),
    ("Trash", P + "SM_TrashCan", 600),
    ("Bollard", P + "SM_Bollard", 850),
    ("Planter", P + "SM_Planter", 1100),
    ("Cafe", P + "SM_CafeTable", 1500),
    ("Dumpster", P + "SM_Dumpster", 2000),
    ("News", P + "SM_NewspaperBox", 2400),
    ("Mailbox", P + "SM_Mailbox", 2650),
]
for label, mesh, x in furniture:
    spawn(mesh, x, 0.0, 0.0, 0.0, label)
print("furniture spawned", len(furniture))

pp = pp_volume()
set_capture_exposure(pp)
print("SHOT", cap.capture_view("st2_test_furniture", (0, -3000, 700), (0, 0, 100), 1600, 900, 80.0))
set_game_exposure(pp)

cleanup()
veh = "/Game/CitySampleVehicles/"
vehicles = [
    ("Car02", veh + "vehicle02_Car/Mesh/SM_vehCar_vehicle02_LOD", -2500, 0),
    ("Car03", veh + "vehicle03_Car/Mesh/SM_vehCar_vehicle03_LOD", -1900, 0),
    ("Car05", veh + "vehicle05_Car/Mesh/SM_vehCar_vehicle05_LOD", -1300, 0),
    ("Car06", veh + "vehicle06_Car/Mesh/SM_vehCar_vehicle06_LOD", -700, 0),
    ("Car12", veh + "vehicle12_Car/Mesh/SM_vehCar_vehicle12_LOD", 0, 0),
    ("Car13", veh + "vehicle13_Car/Mesh/SM_vehCar_vehicle13_LOD", 800, 0),
    ("Van01", veh + "vehicle01_Van/Mesh/SM_vehVan_vehicle01_LOD", 1700, 0),
    ("Van09", veh + "vehicle09_Van/Mesh/SM_vehVan_vehicle09_LOD", 2500, 0),
    ("Bus10", veh + "vehicle10_Bus/Mesh/SM_vehBus_vehicle10_LOD", 0, -600),
]
for label, mesh, x, y in vehicles:
    spawn(mesh, x, y, 0.0, 0.0, label)
print("vehicles spawned", len(vehicles))

set_capture_exposure(pp)
print("SHOT", cap.capture_view("st2_test_vehicles", (0, -3400, 800), (100, -200, 100), 1600, 900, 80.0))
print("SHOT", cap.capture_view("st2_test_vehicles_side", (-700, -1600, 300), (0, 0, 120), 1600, 900, 55.0))
set_game_exposure(pp)

print("cleaned", cleanup())
print("DONE")

"""Test bus paint-slot overrides against the LOD checker pattern."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
importlib.reload(cap)

EAS = ue.EAS
AT = ue.AT
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
BUS = "/Game/CitySampleVehicles/vehicle10_Bus/Mesh/SM_vehBus_vehicle10_LOD"
FOLDER = "City/Stage2/_Test"


def cleanup():
    for a in list(EAS.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith("ZZTEST_"):
                EAS.destroy_actor(a)
        except Exception:
            pass


def paint(name, color):
    path = "/Game/City/Stage2/Materials/" + name
    if EAL.does_asset_exist(path):
        mi = EAL.load_asset(path)
    else:
        mi = AT.create_asset(name, "/Game/City/Stage2/Materials",
                             unreal.MaterialInstanceConstant,
                             unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, EAL.load_asset("/Game/City/Materials/M_City_Surface"))
    MEL.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(*color))
    MEL.set_material_instance_scalar_parameter_value(mi, "Roughness", 0.32)
    MEL.set_material_instance_scalar_parameter_value(mi, "Metallic", 0.55)
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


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
paint_dark = paint("M_VehPaint_Dark", (0.010, 0.014, 0.022, 1.0))
paint_red = paint("M_VehPaint_Red", (0.110, 0.012, 0.010, 1.0))
for i, (x, slots) in enumerate(((-1300, []), (0, [7]), (1300, [1, 2, 3, 7]))):
    a = ue.spawn_static_mesh(BUS, (x, 0, 0), (0, 0, 0), "ZZTEST_Bus%d" % i, folder=FOLDER)
    comp = a.static_mesh_component
    for slot in slots:
        comp.set_material(slot, paint_dark if slot != 7 else paint_red)
    print("bus", i, "slots", slots)

pp = pp_volume()
set_capture_exposure(pp)
print("SHOT", cap.capture_view("st2_test_bus_paint", (0, -1800, 330), (0, 0, 120), 1600, 900, 70.0))
set_game_exposure(pp)
cleanup()
print("DONE")

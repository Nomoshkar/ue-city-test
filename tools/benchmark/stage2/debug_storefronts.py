"""Verify shop MI values, hide-test the main glass group, and take close-ups."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.capture as cap
importlib.reload(cap)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

for name in ("M_ShopGlass_Dark", "M_ShopFrame_Dark", "M_ShopStone_Base"):
    mat = EAL.load_asset("/Game/City/Stage2/Materials/" + name)
    if not mat:
        print("MISS", name)
        continue
    try:
        v = MEL.get_material_instance_vector_parameter_value(mat, "BaseColor")
        print("MI", name, "base", round(v.r, 3), round(v.g, 3), round(v.b, 3),
              "rough", round(MEL.get_material_instance_scalar_parameter_value(mat, "Roughness"), 3),
              "metal", round(MEL.get_material_instance_scalar_parameter_value(mat, "Metallic"), 3))
    except Exception as exc:
        print("MI", name, "ERR", repr(exc))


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


pp = pp_volume()
set_capture_exposure(pp)

actor = None
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "ST2_Store_Glass":
        actor = a
        break

print("SHOT", cap.capture_view("st2_dbg_close", (-4200, 1100, 260), (-4200, 1985, 280), 1600, 900, 55.0))
if actor:
    actor.set_actor_hidden(True)
    print("HIDDEN glass group")
    print("SHOT", cap.capture_view("st2_dbg_noglass", (-4200, 1100, 260), (-4200, 1985, 280), 1600, 900, 55.0))
    actor.set_actor_hidden(False)
    print("RESTORED glass group")

set_game_exposure(pp)
print("RESTORED exposure")

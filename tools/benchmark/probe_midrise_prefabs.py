"""Stage 0: compare two mid-rise CHB/CHD prefabs under neutral daylight."""
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
import unreal_city.capture as cap
importlib.reload(ue)
importlib.reload(cap)

LEVEL = "/Game/City/Benchmark/Levels/Lvl_PrefabProbe3"
CITY = ue.LEVEL_PATH
PREFABS = [
    ("CHB_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHB_Ref_A1_N1"),
    ("CHD_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHD_Ref_A1_N1"),
]


def log(*a):
    print("[MIDPREFAB]", *a)


def run():
    ok = ue.LES.new_level(LEVEL, False)
    log("new_level", ok)
    if not ok:
        return "ABORT: new_level failed; city untouched"

    ue.setup_environment()
    try:
        mat = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/M_Concrete_White")
        floor = ue.spawn_static_mesh("/Engine/BasicShapes/Plane", (0, 0, 0), (0, 0, 0),
                                     "MID_Ground", material_override=[mat],
                                     folder="City/Benchmark/Probe")
        floor.set_actor_scale3d(unreal.Vector(80, 80, 1))
        refmat = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/M_Trim_DarkStone")
        ref = ue.spawn_static_mesh("/Engine/BasicShapes/Cube", (-900, 900, 90), (0, 0, 0),
                                   "MID_1m8_Reference", material_override=[refmat],
                                   folder="City/Benchmark/Probe")
        ref.set_actor_scale3d(unreal.Vector(1.8, 1.8, 1.8))
    except Exception as e:
        log("floor", e)

    out = []
    x = 0.0
    for label, path in PREFABS:
        bp = unreal.EditorAssetLibrary.load_asset(path)
        if not bp:
            out.append(label + " MISSING")
            continue
        try:
            actor = ue.spawn_actor(bp.generated_class(), (x, 0, 0), (0, 0, 0),
                                   "MID_" + label, "City/Benchmark/Probe")
            origin, extent = actor.get_actor_bounds(False)
            actor.set_actor_location(unreal.Vector(x, 0, extent.z - origin.z), False, False)
            origin, extent = actor.get_actor_bounds(False)
            size = (round(extent.x * 2, 1), round(extent.y * 2, 1), round(extent.z * 2, 1))
            sms = actor.get_components_by_class(unreal.StaticMeshComponent)
            out.append(label + " size_cm=" + str(size) + " sm=" + str(len(sms)))
            x += max(6000.0, size[0] + 2000.0)
        except Exception as e:
            out.append(label + " ERROR " + repr(e))

    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-35, yaw=270, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 5.5)
            c.set_editor_property("temperature", 6500.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("light_color", unreal.Color(r=255, g=255, b=255, a=255))
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 1.2)
            try:
                c.recapture_sky()
            except Exception:
                pass
        elif isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.5)
            s.set_editor_property("override_auto_exposure_max_brightness", True)
            s.set_editor_property("auto_exposure_max_brightness", 1.0)
            s.set_editor_property("override_bloom_intensity", True)
            s.set_editor_property("bloom_intensity", 0.35)
            a.set_editor_property("settings", s)

    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("midprefab_overview", (7000, 9000, 3500), (3000, 0, 1200), 55.0),
        ("midprefab_front", (3000, 7000, 1500), (3000, 0, 1000), 55.0),
        ("midprefab_close", (2000, 3000, 650), (0, 0, 600), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as e:
            log("capture error", name, e)
    log("results", out)
    log("shots", shots)
    ue.save_level()
    ue.LES.load_level(CITY, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    return {"results": out, "shots": shots}


if __name__ == "__main__":
    print(run())

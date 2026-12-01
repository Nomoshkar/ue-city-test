"""Stage 0 prefab probe: spawn two packed City Sample buildings and measure them."""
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

LEVEL = "/Game/City/Benchmark/Levels/Lvl_PrefabProbe2"
CITY = ue.LEVEL_PATH
PREFABS = [
    ("CHA_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHA_Ref_N1"),
    ("CHA_Hero", "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/BPP_Bldg_Hero_CHA_A01_N1"),
    ("CHA_Hero_L1", "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/BPP_Bldg_Hero_CHA_A01_Level01_N1"),
]


def log(*a):
    print("[PREFAB]", *a)


def run():
    unreal.EditorAssetLibrary.make_directory("/Game/City/Benchmark/Levels")
    ok = ue.LES.new_level(LEVEL, False)
    log("new_level", ok)
    if not ok:
        return "ABORT: new_level failed; city untouched"

    ue.setup_environment()
    try:
        mat = unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/M_Sidewalk")
        floor = ue.spawn_static_mesh("/Engine/BasicShapes/Plane", (0, 0, 0), (0, 0, 0),
                                     "PREFAB_Ground", material_override=[mat],
                                     folder="City/Benchmark/Probe")
        floor.set_actor_scale3d(unreal.Vector(80, 80, 1))
    except Exception as e:
        log("floor", e)

    spawned = []
    x = 0.0
    for label, path in PREFABS:
        bp = unreal.EditorAssetLibrary.load_asset(path)
        if not bp:
            log("missing", path)
            continue
        try:
            actor = ue.spawn_actor(bp.generated_class(), (x, 0, 0), (0, 0, 0), "PREFAB_" + label, "City/Benchmark/Probe")
        except Exception as e:
            log("spawn error", path, e)
            continue
        actor.set_actor_label("PREFAB_" + label)
        actor.set_folder_path("City/Benchmark/Probe")
        # Put the bottom of the prefab on the ground.
        try:
            origin, extent = actor.get_actor_bounds(False)
            actor.set_actor_location(unreal.Vector(x, 0, extent.z - origin.z), False, False)
            origin, extent = actor.get_actor_bounds(False)
            size = (round(extent.x * 2, 1), round(extent.y * 2, 1), round(extent.z * 2, 1))
            comps = actor.get_components_by_class(unreal.StaticMeshComponent)
            hism = actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
            log(label, "size_cm", size, "static_mesh_comps", len(comps), "hism_comps", len(hism),
                "origin", (round(origin.x, 1), round(origin.y, 1), round(origin.z, 1)))
            spawned.append((label, actor, size))
        except Exception as e:
            log("bounds error", label, e)
        x += 5000.0

    # Front-lit environment.
    for a in ue.EAS.get_all_level_actors():
        if isinstance(a, unreal.DirectionalLight):
            a.set_actor_rotation(unreal.Rotator(pitch=-35, yaw=270, roll=0), False)
            c = a.light_component
            c.set_editor_property("intensity", 12.0)
            c.set_editor_property("temperature", 5600.0)
            c.set_editor_property("use_temperature", True)
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            c.set_editor_property("intensity", 2.0)
            try:
                c.recapture_sky()
            except Exception:
                pass

    ue.save_level()
    shots = []
    for name, loc, target, fov in [
        ("prefab_overview", (7000, 6000, 3000), (3000, 0, 1200), 60.0),
        ("prefab_front", (3000, 5000, 1800), (3000, 0, 1000), 60.0),
        ("prefab_close", (1500, 2500, 700), (0, 0, 600), 55.0),
    ]:
        try:
            shots.append(cap.capture_view(name, loc, target, 1600, 900, fov))
        except Exception as e:
            log("capture error", name, e)
    log("shots", shots)
    ue.save_level()
    ue.LES.load_level(CITY, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    return {"spawned": [(s[0], s[2]) for s in spawned], "shots": shots}


if __name__ == "__main__":
    print(run())


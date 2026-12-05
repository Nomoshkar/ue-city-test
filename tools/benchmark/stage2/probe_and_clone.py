"""Clone Stage 1 into Stage 2 and inventory relevant installed assets.

This script never saves or modifies Lvl_CitySandbox or the Stage 1 benchmark.
"""
import json
import os
import unreal

SOURCE = "/Game/City/Benchmark/Levels/Lvl_StreetCorner_Benchmark_v4"
LEVEL = "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2"
OUT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\probe_result.json"
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def names_under(root, predicate):
    return sorted({p.split(".")[0] for p in EAL.list_assets(root, recursive=True, include_folder=False)
                   if predicate(p)})


def main():
    if not EAL.does_asset_exist(SOURCE):
        raise RuntimeError("Stage 1 source is missing: " + SOURCE)
    if not EAL.does_directory_exist("/Game/City/Stage2/Levels"):
        EAL.make_directory("/Game/City/Stage2/Levels")
    if not EAL.does_asset_exist(LEVEL):
        if not EAL.duplicate_asset(SOURCE, LEVEL):
            raise RuntimeError("Could not duplicate Stage 1 benchmark")
    # A duplicated map is dirty in memory; save only the new Stage 2 asset.
    EAL.save_asset(LEVEL, only_if_is_dirty=False)
    if not LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD):
        raise RuntimeError("Could not load cloned Stage 2 level")

    actors = []
    for a in EAS.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith("BENCH_") or label in ("ROAD_Base", "Sun", "SkyLight", "PostProcess"):
            origin, extent = a.get_actor_bounds(False)
            loc = a.get_actor_location()
            rot = a.get_actor_rotation()
            actors.append({
                "label": label,
                "class": a.get_class().get_name(),
                "location_cm": [round(v, 2) for v in (loc.x, loc.y, loc.z)],
                "rotation_deg": [round(rot.pitch, 2), round(rot.yaw, 2), round(rot.roll, 2)],
                "bounds_origin_cm": [round(v, 2) for v in (origin.x, origin.y, origin.z)],
                "bounds_extent_cm": [round(v, 2) for v in (extent.x, extent.y, extent.z)],
            })

    building_prefabs = names_under(
        "/Game/CitySampleBuildings/Building/Library",
        lambda p: "/LevelInstance/BPP_" in p)
    street_props = names_under(
        "/Game/Deko_MatrixDemo",
        lambda p: any(k in p.lower() for k in (
            "traffic", "signal", "streetlight", "street_light", "light_", "lamp",
            "bench", "trash", "bin", "sign", "hydrant", "utility", "power",
            "awning", "store", "shop", "door", "planter", "tree", "bollard",
            "mailbox", "news", "busstop", "bus_stop", "parking", "meter",
            "electric", "phone", "ac_", "hvac", "curb", "ramp")))
    vehicle_meshes = names_under(
        "/Game/CitySampleVehicles",
        lambda p: "/SM_veh" in p and ("_LOD" in p or p.lower().endswith("_lod")))

    data = {
        "source": SOURCE,
        "stage2_level": LEVEL,
        "loaded_world": unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name(),
        "actor_count": len(EAS.get_all_level_actors()),
        "baseline_actors": actors,
        "building_prefabs": building_prefabs,
        "street_props": street_props,
        "vehicle_meshes": vehicle_meshes,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print("STAGE2 CLONE READY", LEVEL)
    print("Actors:", len(EAS.get_all_level_actors()), "Building prefabs:", len(building_prefabs),
          "Street props:", len(street_props), "Vehicles:", len(vehicle_meshes))
    print("Inventory:", OUT)


if __name__ == "__main__":
    main()

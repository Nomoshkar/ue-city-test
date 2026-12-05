"""Measure candidate City Sample prefab assemblies in the Stage 2 level."""
import json
import os
import unreal

LEVEL = "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2"
OUT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\building_measurements.json"
ROOT = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
CANDIDATES = [
    ("CHB", "BPP_CHB_Ref_A1_N1", "BPP_CHB_Ref_A1_Level01_N1"),
    ("CHC", "BPP_CHC_Ref_A1_N1", None),
    ("CHD", "BPP_CHD_Ref_A1_N1", "BPP_CHD_Ref_A1_Level01_N1"),
    ("CHE", "BPP_CHE_Ref_A1_N1", "BPP_CHE_Ref_A1_Level01_N1"),
    ("CHF", "BPP_CHF_Ref_A1_N1", "BPP_CHF_Ref_A1_Level01_N1"),
    ("CHH", "BPP_CHH_Ref_A1_N1", "BPP_CHH_Ref_A1_Level01_N1"),
    ("CHI", "BPP_CHI_Ref_A1_N1", "BPP_CHI_Ref_A1l_Level01_N1"),
    ("SFA", "BPP_SFA_Ref_N1", "BPP_SFA_Ref_Level01_N1"),
    ("SFB", "BPP_SFB_Ref_N1", "BPP_SFB_Ref_Level01_N1"),
    ("SFC", "BPP_SFC_Ref_N1", "BPP_SFC_Ref_Level01_N1"),
    ("NYG", "BPP_NYG_Ref_N1", None),
    ("NYH", "BPP_NYH_Ref_N1", None),
]
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def info(actor):
    origin, extent = actor.get_actor_bounds(False)
    comps = list(actor.get_components_by_class(unreal.InstancedStaticMeshComponent))
    materials = set()
    instances = 0
    meshes = set()
    for comp in comps:
        instances += comp.get_instance_count()
        mesh = comp.get_editor_property("static_mesh")
        if mesh:
            meshes.add(mesh.get_name())
        for i in range(comp.get_num_materials()):
            mat = comp.get_material(i)
            if mat:
                materials.add(mat.get_name())
    return {
        "bounds_origin_cm": [round(v, 2) for v in (origin.x, origin.y, origin.z)],
        "bounds_extent_cm": [round(v, 2) for v in (extent.x, extent.y, extent.z)],
        "size_cm": [round(v * 2, 2) for v in (extent.x, extent.y, extent.z)],
        "instanced_components": len(comps),
        "instances": instances,
        "unique_meshes": len(meshes),
        "materials": sorted(materials),
    }


def main():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0] != LEVEL:
        LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    results = []
    for index, (key, main_name, base_name) in enumerate(CANDIDATES):
        actors = []
        try:
            loc = unreal.Vector(50000 + index * 20000, 50000, 0)
            main_bp = EAL.load_asset(ROOT + main_name)
            if not main_bp:
                raise RuntimeError("Missing main prefab")
            main = EAS.spawn_actor_from_class(main_bp.generated_class(), loc, unreal.Rotator())
            actors.append(main)
            entry = {"key": key, "main": ROOT + main_name, "main_info": info(main)}
            if base_name:
                base_bp = EAL.load_asset(ROOT + base_name)
                if base_bp:
                    base = EAS.spawn_actor_from_class(base_bp.generated_class(), loc, unreal.Rotator())
                    actors.append(base)
                    entry["base"] = ROOT + base_name
                    entry["base_info"] = info(base)
            results.append(entry)
            print("MEASURED", key, entry["main_info"]["size_cm"], flush=True)
        except Exception as exc:
            results.append({"key": key, "error": repr(exc)})
            print("ERROR", key, repr(exc), flush=True)
        finally:
            for actor in actors:
                EAS.destroy_actor(actor)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WROTE", OUT)


if __name__ == "__main__":
    main()

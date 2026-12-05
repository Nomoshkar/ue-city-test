"""Measure visible ISM geometry for selected City Sample building assemblies."""
import json
import unreal

LEVEL = "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2"
OUT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\low_visible_building_bounds.json"
ROOT = ""
HERO_ROOT = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/"
REF_ROOT = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
CANDIDATES = [
    ("Low_SFD_Long", HERO_ROOT + "BPP_Bldg_Hero_Low_SFD_Long_N1", HERO_ROOT + "BPP_Bldg_Hero_Low_SFD_Long_Level01_N1"),
    ("Hero_CHH", HERO_ROOT + "BPP_Bldg_Hero_CHH_N1", None),
    ("NYAA", REF_ROOT + "BPP_NYAA_Ref_N1", None),
    ("NYAB", REF_ROOT + "BPP_NYAB_Ref_N1", None),
    ("NYAC", REF_ROOT + "BPP_NYAC_Ref_N1", None),
    ("NYAD", REF_ROOT + "BPP_NYAD_Ref_N1", None),
    ("NYAE", REF_ROOT + "BPP_NYAE_Ref_N1", None),
    ("NYAF", REF_ROOT + "BPP_NYAF_Ref_N1", None),
]
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def visible_bounds(actor):
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    instances = 0
    components = 0
    for comp in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh or comp.get_instance_count() == 0:
            continue
        components += 1
        b = mesh.get_bounds()
        c = b.origin
        e = b.box_extent
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            instances += 1
            for sx in (-1.0, 1.0):
                for sy in (-1.0, 1.0):
                    for sz in (-1.0, 1.0):
                        p = t.transform_location(unreal.Vector(c.x + sx * e.x, c.y + sy * e.y, c.z + sz * e.z))
                        for axis, value in enumerate((p.x, p.y, p.z)):
                            lo[axis] = min(lo[axis], value)
                            hi[axis] = max(hi[axis], value)
    if instances == 0:
        return None
    return {
        "min_cm": [round(v, 2) for v in lo],
        "max_cm": [round(v, 2) for v in hi],
        "size_cm": [round(hi[i] - lo[i], 2) for i in range(3)],
        "components": components,
        "instances": instances,
    }


def main():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().split(".")[0] != LEVEL:
        LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    results = []
    for key, main_name, base_name in CANDIDATES:
        actors = []
        try:
            main_bp = EAL.load_asset(ROOT + main_name)
            main = EAS.spawn_actor_from_class(main_bp.generated_class(), unreal.Vector(), unreal.Rotator())
            actors.append(main)
            entry = {"key": key, "main": ROOT + main_name, "main_bounds": visible_bounds(main)}
            if base_name:
                base_bp = EAL.load_asset(ROOT + base_name)
                base = EAS.spawn_actor_from_class(base_bp.generated_class(), unreal.Vector(), unreal.Rotator())
                actors.append(base)
                entry["base"] = ROOT + base_name
                entry["base_bounds"] = visible_bounds(base)
            print("VISIBLE", key, entry, flush=True)
            results.append(entry)
        except Exception as exc:
            print("ERROR", key, repr(exc), flush=True)
            results.append({"key": key, "error": repr(exc)})
        finally:
            for actor in actors:
                EAS.destroy_actor(actor)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WROTE", OUT)


if __name__ == "__main__":
    main()

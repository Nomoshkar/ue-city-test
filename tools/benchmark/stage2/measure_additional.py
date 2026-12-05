"""Measure additional candidate prefabs for Stage 2 infill and variety."""
import json
import unreal

OUT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\additional_bounds.json"
REF = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
HERO = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/"
CANDIDATES = [
    ("NYG", REF + "BPP_NYG_Ref_N1", None),
    ("NYH", REF + "BPP_NYH_Ref_N1", None),
    ("CHC", REF + "BPP_CHC_Ref_A1_N1", None),
    ("CHE", REF + "BPP_CHE_Ref_A1_N1", REF + "BPP_CHE_Ref_A1_Level01_N1"),
    ("CHF", REF + "BPP_CHF_Ref_A1_N1", REF + "BPP_CHF_Ref_A1_Level01_N1"),
    ("CHH", REF + "BPP_CHH_Ref_A1_N1", REF + "BPP_CHH_Ref_A1_Level01_N1"),
    ("SFD", REF + "BPP_SFD_Ref_N1", None),
    ("SFE", REF + "BPP_SFE_Ref_N1", None),
    ("SFJ", REF + "BPP_SFJ_Ref_N1", None),
    ("NYG_Tri", HERO + "BPP_Bldg_Hero_Mid_NYG_Triangle_B01_N1", HERO + "BPP_Bldg_Hero_Mid_NYG_Triangle_B01_Level01_N1"),
    ("SFA_Tri", HERO + "BPP_Bldg_Hero_Mid_SFA_Triangle_N1", HERO + "BPP_Bldg_Hero_Mid_SFA_Triangle_Level01_N1"),
    ("SFE_C01", HERO + "BPP_Bldg_Hero_Mid_SFE_C01_N1", HERO + "BPP_Bldg_Hero_Mid_SFE_C01_Level01_N1"),
]
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary


def visible_bounds(actor):
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    n = 0
    for comp in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh or comp.get_instance_count() == 0:
            continue
        b = mesh.get_bounds()
        c, e = b.origin, b.box_extent
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            n += 1
            for sx in (-1.0, 1.0):
                for sy in (-1.0, 1.0):
                    for sz in (-1.0, 1.0):
                        p = t.transform_location(unreal.Vector(c.x + sx * e.x, c.y + sy * e.y, c.z + sz * e.z))
                        for axis, value in enumerate((p.x, p.y, p.z)):
                            lo[axis] = min(lo[axis], value)
                            hi[axis] = max(hi[axis], value)
    if n == 0:
        return None
    return {"min_cm": [round(v, 1) for v in lo], "max_cm": [round(v, 1) for v in hi],
            "size_cm": [round(hi[i] - lo[i], 1) for i in range(3)], "instances": n}


results = []
for key, main_path, base_path in CANDIDATES:
    actors = []
    entry = {"key": key, "main": main_path}
    try:
        bp = EAL.load_asset(main_path)
        if not bp:
            entry["error"] = "missing"
        else:
            a = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(), unreal.Rotator())
            actors.append(a)
            entry["main_bounds"] = visible_bounds(a)
            if base_path:
                bbp = EAL.load_asset(base_path)
                if bbp:
                    b = EAS.spawn_actor_from_class(bbp.generated_class(), unreal.Vector(), unreal.Rotator())
                    actors.append(b)
                    entry["base"] = base_path
                    entry["base_bounds"] = visible_bounds(b)
        print("ADD", key, entry.get("main_bounds", {}).get("size_cm") if entry.get("main_bounds") else entry.get("error"), flush=True)
    except Exception as exc:
        entry["error"] = repr(exc)
        print("ERR", key, repr(exc), flush=True)
    finally:
        for a in actors:
            EAS.destroy_actor(a)
    results.append(entry)

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(results, fh, indent=2)
print("WROTE", OUT)

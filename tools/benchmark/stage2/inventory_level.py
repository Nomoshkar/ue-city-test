"""Dump the current level actors (compact) for Stage 2 planning."""
import json
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

rows = []
from collections import Counter
counts = Counter()
for a in EAS.get_all_level_actors():
    cls = a.__class__.__name__
    counts[cls] += 1
    label = a.get_actor_label()
    try:
        folder = str(a.get_folder_path())
    except Exception:
        folder = ""
    if folder in ("City/Benchmark/Markings",):
        continue
    loc = a.get_actor_location()
    rows.append({
        "label": label,
        "class": cls,
        "folder": folder,
        "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
        "instances": (
            sum(c.get_instance_count() for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent))
            if a.get_components_by_class(unreal.InstancedStaticMeshComponent) else 0
        ),
    })

out = {"counts": dict(counts), "total": sum(counts.values()), "actors": sorted(rows, key=lambda r: (r["folder"], r["label"]))}
path = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\level_inventory.json"
with open(path, "w") as fh:
    json.dump(out, fh, indent=1)
print(json.dumps({"counts": dict(counts), "total": out["total"], "file": path}, indent=1))
for r in out["actors"]:
    print(r["label"], "|", r["class"], "|", r["folder"], "|", r["loc"], "| inst", r["instances"])

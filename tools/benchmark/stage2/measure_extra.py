"""Measure additional project-authored props used for Stage 2 dressing."""
import json
import unreal

OUT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\prop_bounds_extra.json"
P = "/Game/City/Meshes/Props/"
PATHS = [
    P + "SM_Manhole", P + "SM_StormDrain", P + "SM_NewspaperBox", P + "SM_Mailbox",
    P + "SM_BusShelter", P + "SM_CafeTable", P + "SM_Dumpster",
    P + "SM_Tree_A", P + "SM_Tree_B", P + "SM_Tree_C", P + "SM_TreePit",
    P + "SM_RoadPaint_White", P + "SM_CrosswalkStripe", P + "SM_RoadArrow",
]
EAL = unreal.EditorAssetLibrary
out = []
for path in PATHS:
    mesh = EAL.load_asset(path)
    if not mesh:
        out.append({"path": path, "missing": True})
        continue
    b = mesh.get_bounds()
    out.append({
        "path": path,
        "name": mesh.get_name(),
        "origin": [round(v, 2) for v in (b.origin.x, b.origin.y, b.origin.z)],
        "extent": [round(v, 2) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)],
        "size": [round(v * 2, 2) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)],
        "materials": [m.get_name() if m else None for m in [mesh.get_material(i) for i in range(mesh.get_num_sections(0))]],
    })
    print("PROP", out[-1]["name"], out[-1].get("size"), flush=True)

# confirm supporting assets
for p in ["/Game/City/Blueprints/BP_CityInstanceGroup", "/Game/City/Blueprints/BP_TrafficSignal"]:
    print("EXISTS", p, EAL.does_asset_exist(p), flush=True)
print("MAT", EAL.does_asset_exist("/Game/City/Materials/Instances/M_Metal_Dark"),
      EAL.does_asset_exist("/Game/City/Materials/Instances/M_Glass_Clear"),
      EAL.does_asset_exist("/Game/City/Materials/Instances/M_Leaves"), flush=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2)
print("WROTE", OUT)

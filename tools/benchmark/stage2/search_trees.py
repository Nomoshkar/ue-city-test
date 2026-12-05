"""Search installed content for realistic tree/bush meshes."""
import unreal

EAL = unreal.EditorAssetLibrary
for root in ("/Game/Deko_MatrixDemo", "/Game/CitySampleBuildings", "/Game/CitySampleVegetation"):
    if not EAL.does_directory_exist(root):
        print("SKIP", root)
        continue
    hits = 0
    for p in EAL.list_assets(root, recursive=True, include_folder=False):
        name = p.split("/")[-1].split(".")[0]
        low = name.lower()
        if ("tree" in low or "bush" in low or "shrub" in low) and low.startswith("sm_"):
            print("HIT", p)
            hits += 1
            if hits > 40:
                break
    print("ROOT", root, "hits", hits)

"""Search City Sample libraries for NYA ground-floor / Level01 assets."""
import unreal

EAL = unreal.EditorAssetLibrary
roots = [
    "/Game/CitySampleBuildings/Building",
]
needles = ("NYA", "Level01")
for root in roots:
    assets = EAL.list_assets(root, recursive=True, include_folder=False)
    print("ROOT", root, "assets", len(assets))
    for p in assets:
        name = p.split("/")[-1].split(".")[0]
        if "NYA" in name.upper() and ("LEVEL01" in name.upper() or "BASE" in name.upper() or "L1" in name.upper()):
            print("HIT", p)
        elif "NYA" in name.upper() and "BPP" in name:
            print("BP", p)

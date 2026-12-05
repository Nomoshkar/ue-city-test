import unreal
EAL = unreal.EditorAssetLibrary
for root in ("/Game/CitySampleBuildings", "/Game/Deko_MatrixDemo", "/Game/CitySampleVehicles", "/Game"):
    n = 0
    for p in EAL.list_assets(root, recursive=True, include_folder=False):
        low = p.lower()
        if any(k in low for k in ("pedestrian", "crowd", "human", "character", "mannequin")):
            print("A", p)
            n += 1
            if n > 80:
                break
    print("ROOT", root, n)

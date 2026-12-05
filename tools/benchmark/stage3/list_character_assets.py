import unreal
EAL = unreal.EditorAssetLibrary
for p in EAL.list_assets("/Game", recursive=True, include_folder=False):
    low = p.lower()
    if any(k in low for k in ("pedestrian", "crowd", "human", "character")):
        print("P", p)

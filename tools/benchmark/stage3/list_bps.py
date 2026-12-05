import unreal
for p in unreal.EditorAssetLibrary.list_assets("/Game/City/Blueprints", recursive=False, include_folder=False):
    print("ASSET", p)
for p in ("/Game/City/Blueprints/BP_Pedestrian", "/Game/City/Blueprints/BP_Pedestrian.BP_Pedestrian"):
    print("CHECK", p, unreal.EditorAssetLibrary.does_asset_exist(p), unreal.EditorAssetLibrary.load_asset(p))

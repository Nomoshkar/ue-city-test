import unreal
EAL = unreal.EditorAssetLibrary
for p in ("/Game/City/Blueprints", "/Game/City/Blueprints/BP_TrafficVehicleFinal",
          "/Game/City/Blueprints/BP_TrafficRoute", "/Game/City/Stage3/Blueprints/BP_TrafficVehicle_S3",
          "/Game/City/Blueprints/BP_Pedestrian"):
    print("P", p, "dir", EAL.does_directory_exist(p), "asset", EAL.does_asset_exist(p))
print("LIST", EAL.list_assets("/Game/City", recursive=True, include_folder=False)[:20])

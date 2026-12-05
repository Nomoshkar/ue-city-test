import unreal

EAL = unreal.EditorAssetLibrary
want = {"SM_BLDG_NYG_L08_A_Wall_06_N1", "SM_BLDG_NYG_L08_A_Wall_08_N1",
        "SM_BLDG_SFB_L11_A_Wall_01_N1", "SM_BLDG_CHB_L08_A_Wall_02_N1"}
for path in EAL.list_assets("/Game/CitySampleBuildings", recursive=True, include_folder=False):
    name = path.split("/")[-1].split(".")[0]
    if name in want:
        print("PATH", path)

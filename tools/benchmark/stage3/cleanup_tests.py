import unreal
for n in (1,2,3,4):
    p = "/Game/City/Stage3/Blueprints/BP_TestHide%d" % n
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        unreal.EditorAssetLibrary.delete_asset(p)
        print("DELETED", p)

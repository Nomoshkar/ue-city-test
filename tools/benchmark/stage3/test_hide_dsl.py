import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
CODE1 = "(event `EventTick` (`DeltaSeconds`)\n  (`Rendering|SetActorHiddenInGame` :bNewHidden false))"
CODE2 = "(event `EventTick` (`DeltaSeconds`)\n  (`Rendering|SetActorHiddenInGame` :self self :bNewHidden false))"
CODE3 = "(event `EventTick` (`DeltaSeconds`)\n  (bind hide false)\n  (`Rendering|SetActorHiddenInGame` hide))"
for i, code in enumerate((CODE1, CODE2, CODE3), 1):
    path = "/Game/City/Stage3/Blueprints/BP_TestHide%d" % i
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    bp = bg.create_bp("BP_TestHide%d" % i, unreal.Actor, folder="/Game/City/Stage3/Blueprints")
    try:
        bg.write_graph(bp, code)
        bg.compile_bp(bp)
        print("OK", i)
    except Exception as exc:
        print("ERR", i, repr(exc))
    bg.save(bp)

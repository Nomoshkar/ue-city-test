import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
CODE = """(event `EventTick` (`DeltaSeconds`)
  (bind visible (== 1 1))
  (bind hide (not visible))
  (`Rendering|SetActorHiddenInGame` :bNewHidden hide))"""
path = "/Game/City/Stage3/Blueprints/BP_TestHide4"
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)
bp = bg.create_bp("BP_TestHide4", unreal.Actor, folder="/Game/City/Stage3/Blueprints")
try:
    bg.write_graph(bp, CODE)
    bg.compile_bp(bp)
    print("OK4")
except Exception as exc:
    print("ERR4", repr(exc))
bg.save(bp)

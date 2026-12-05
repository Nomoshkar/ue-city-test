import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Stage3/Blueprints/BP_SignalPhaseLamp_S3")
print("BP", bp)
try:
    print("PINVIS", bg.pins(bp, "Rendering|SetActorHiddenInGame"))
except Exception as exc:
    print("PINERR", repr(exc))
print("TYPES", bg.find_types(bp, "SetActorHiddenInGame"))

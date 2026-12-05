import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Stage3/Blueprints/BP_SignalPhaseLamp_S3")
for q in ("SetVisibility", "GetComponentbyClass"):
    try:
        print("PIN", q, bg.pins(bp, "Rendering|SetVisibility" if q == "SetVisibility" else "Actor|GetComponentbyClass"))
    except Exception as exc:
        print("PINERR", q, repr(exc))

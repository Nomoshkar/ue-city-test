import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Stage3/Blueprints/BP_TempConsole")
print("PINS", bg.pins(bp, "Development|ExecuteConsoleCommand"))

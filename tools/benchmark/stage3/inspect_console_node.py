import sys, unreal
sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
bp = bg.create_bp("BP_TempConsole", unreal.Actor, folder="/Game/City/Stage3/Blueprints")
print("TYPES", bg.find_types(bp, "ExecuteConsoleCommand"))
try:
    print("PINS", bg.pins(bp, "SystemLibrary|ExecuteConsoleCommand"))
except Exception as exc:
    print("PINERR", repr(exc))

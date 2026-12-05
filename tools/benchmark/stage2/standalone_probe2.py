import unreal
print("AUTO", [n for n in dir(unreal.AutomationLibrary) if "screen" in n.lower() or "captur" in n.lower()])
print("MOD", [n for n in dir(unreal) if "engine" in n.lower() and n.startswith("get")])
for expr in (
    "unreal.GameplayStatics.get_game_instance(None)",
    "unreal.GameplayStatics.get_player_controller(None, 0)",
    "unreal.GameplayStatics.get_player_pawn(None, 0)",
):
    try:
        print("TRY", expr, eval(expr))
    except Exception as exc:
        print("TRYERR", expr, repr(exc))
try:
    gi = unreal.GameplayStatics.get_game_instance(None)
    print("GI", gi)
    if gi:
        print("GIWORLD", unreal.SystemLibrary.get_world(gi))
except Exception as exc:
    print("GIERR", repr(exc))
print("AUTODOC", unreal.AutomationLibrary.take_high_res_screenshot.__doc__)

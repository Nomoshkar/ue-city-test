import unreal
print("FUNCS", [n for n in dir(unreal) if "tick" in n.lower() or "timer" in n.lower()])
print("SLATE", hasattr(unreal, "register_slate_post_tick_callback"))
if hasattr(unreal, "register_slate_post_tick_callback"):
    print(unreal.register_slate_post_tick_callback.__doc__)
print("INPUT", [n for n in dir(unreal.InputCoreTypes) if "key" in n.lower()][:20])

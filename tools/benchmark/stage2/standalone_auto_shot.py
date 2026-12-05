import unreal
try:
    t = unreal.AutomationLibrary.take_high_res_screenshot(2560, 1440, "stage2_test.png")
    print("TASK", t)
except Exception as exc:
    print("ERR", repr(exc))

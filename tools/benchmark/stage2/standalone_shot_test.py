import unreal

for cmd in ("r.ScreenPercentage 100", "r.DynamicRes.OperationMode 0", "r.VSync 0",
            "t.MaxFPS 0", "stat unit", "stat fps"):
    unreal.SystemLibrary.execute_console_command(None, cmd)
print("SP", unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"))
unreal.SystemLibrary.execute_console_command(None, "HighResShot 2560x1440")
print("SHOT")

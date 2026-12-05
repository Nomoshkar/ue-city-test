"""Probe the standalone game node: py-command world access and cvar reads."""
import unreal

unreal.SystemLibrary.execute_console_command(
    None, "py import unreal; pc = unreal.GameplayStatics.get_player_controller(None, 0); print('PYPC', pc)")
unreal.SystemLibrary.execute_console_command(None, "py import unreal; w = unreal.SystemLibrary.get_engine() if hasattr(unreal.SystemLibrary, 'get_engine') else None; print('PYENG', w)")
unreal.SystemLibrary.execute_console_command(None, "r.ScreenPercentage")
unreal.SystemLibrary.execute_console_command(None, "rhi.SyncInterval")
print("probes sent")

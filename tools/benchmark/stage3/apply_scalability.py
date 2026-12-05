"""Apply a Stage 3 scalability preset to the live game world.

Change MODE and run through tools/ue_remote.py while the standalone game is
running.  For editor previews use the editor world; for measurements use the
game world.
"""
import json
import os
import unreal

MODE = "performance_upscaled"
PRESETS = os.path.join(r"F:\Projects\Git\ue-city-test\tools\benchmark\stage3",
                       "scalability_presets.json")

world = unreal.load_asset("/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3")
if not world:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
pc = unreal.GameplayStatics.get_player_controller(world, 0)
data = json.load(open(PRESETS, encoding="utf-8"))[MODE]
for cmd in data["commands"]:
    unreal.SystemLibrary.execute_console_command(world, cmd, pc)
print("APPLIED", MODE, "screen", data["screen_percentage"],
      "internal", data["internal_resolution_at_1440p_output"])

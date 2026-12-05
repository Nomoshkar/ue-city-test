"""Clone the validated Stage 2 level into Stage 3 without touching Stage 2."""
import unreal

SOURCE = "/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2"
LEVEL = "/Game/City/Stage3/Levels/Lvl_DowntownBlock_Stage3"
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

if not EAL.does_asset_exist(SOURCE):
    raise RuntimeError("Stage 2 source missing")
if not EAL.does_directory_exist("/Game/City/Stage3/Levels"):
    EAL.make_directory("/Game/City/Stage3/Levels")
if not EAL.does_asset_exist(LEVEL):
    if not EAL.duplicate_asset(SOURCE, LEVEL):
        raise RuntimeError("Could not duplicate Stage 2 into Stage 3")
    print("DUPLICATED")
else:
    print("STAGE3 ALREADY EXISTS")
EAL.save_asset(LEVEL, only_if_is_dirty=False)
if not LES.load_level(LEVEL, unreal.LevelEditorUnsavedChangesPolicy.DISCARD):
    raise RuntimeError("Could not load Stage 3 clone")
print("STAGE3 READY", LEVEL, "actors", len(EAS.get_all_level_actors()))

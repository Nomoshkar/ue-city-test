import unreal
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
src = "/Game/City/Levels/Lvl_CitySandbox"
dst = "/Game/City/Web/Levels/Lvl_CitySandbox_Web"
if not EAL.does_directory_exist("/Game/City/Web/Levels"):
    EAL.make_directory("/Game/City/Web/Levels")
if not EAL.does_asset_exist(dst):
    if not EAL.duplicate_asset(src, dst):
        raise RuntimeError("clone failed")
    print("CLONED")
else:
    print("EXISTS")
EAL.save_asset(dst, only_if_is_dirty=False)
if not LES.load_level(dst, unreal.LevelEditorUnsavedChangesPolicy.DISCARD):
    raise RuntimeError("load failed")
removed = 0
for a in list(EAS.get_all_level_actors()):
    if a.get_actor_label() == "CITY_Sign_Controls":
        EAS.destroy_actor(a)
        removed += 1
unreal.EditorLevelLibrary.save_current_level()
print("WEBMAP", dst, "removed", removed, "actors", len(EAS.get_all_level_actors()))

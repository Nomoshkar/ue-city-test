"""Assign the Stage 3 skyline material to the Stage 3 HISM batches."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
mat = EAL.load_asset("/Game/City/Stage3/Materials/M_Skyline_Windows_S3")
if not mat:
    raise RuntimeError("Stage 3 skyline material missing")
changed = 0
for a in EAS.get_all_level_actors():
    if a.get_actor_label() not in ("ST2_Horizon_Buildings", "ST2_Roof_Infill"):
        continue
    hism = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    if not hism:
        continue
    hism.set_material(0, mat)
    changed += 1
    print("ASSIGNED", a.get_actor_label(), hism.get_instance_count())
unreal.EditorLevelLibrary.save_current_level()
print("SAVED", changed)

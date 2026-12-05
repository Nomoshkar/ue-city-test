"""Create a tiny Stage 3 runtime config actor and place it in the level."""
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
BP_PATH = "/Game/City/Stage3/Blueprints/BP_Stage3RuntimeConfig"
FOLDER = "City/Stage3/Runtime"
CODE = r'''
(event `EventBeginPlay`
  (bind pc (`Game|GetPlayerController` 0))
  (`Development|ExecuteConsoleCommand`
    :Command "r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1024"
    :SpecificPlayer pc))
'''


def run():
    if EAL.does_asset_exist(BP_PATH):
        bp = EAL.load_asset(BP_PATH)
    else:
        bp = bg.create_bp("BP_Stage3RuntimeConfig", unreal.Actor,
                          folder="/Game/City/Stage3/Blueprints")
    try:
        bg.write_graph(bp, CODE)
        bg.compile_bp(bp)
        print("GRAPH_OK")
    except Exception as exc:
        print("GRAPH_ERR", repr(exc))
    bg.save(bp)
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label() == "S3_RuntimeConfig":
            EAS.destroy_actor(a)
    actor = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0),
                                       unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
    actor.set_actor_label("S3_RuntimeConfig")
    actor.set_folder_path(FOLDER)
    unreal.EditorLevelLibrary.save_current_level()
    print("[S3C] placed", actor.get_actor_label(), "SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())

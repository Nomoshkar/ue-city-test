"""Stage 3 pedestrian Blueprint copy with a retrying waypoint timer.

The original BP_Pedestrian moves only once at BeginPlay.  With runtime navmesh
generation that first move can happen before navigation exists, leaving the
pawn idle forever.  This copy re-picks a random PedWaypoint every 4 seconds.
"""
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
SRC = "/Game/City/Blueprints/BP_Pedestrian"
BP = "/Game/City/Stage3/Blueprints/BP_Pedestrian_S3"
FOLDER = "City/Stage3/Pedestrians"
PEDS = [
    (-2100.0, -2450.0, 107.15),
    (-2550.0, -1950.0, 107.15),
    (-1900.0, -3050.0, 107.15),
    (-3050.0, -2400.0, 107.15),
    (-1500.0, -2200.0, 107.15),
]

CODE = r'''
(event `EventBeginPlay`
  (bind mv (`Variables|Character|GetCharacterMovement`))
  (`Variables|/Script/Engine.CharacterMovementComponent|SetMaxWalkSpeed` :self mv :MaxWalkSpeed (`Math|Random|RandomFloatinRange` 75.0 155.0))
  (`Utilities|Time|SetTimerbyFunctionName` :Object self :FunctionName "ChooseTarget" :Time 4.0 :bLooping true))

(event `Custom|ChooseTarget`
  (bind points (`Actor|GetAllActorswithTag` :Tag "PedWaypoint"))
  (bind p (`Utilities|Array|RandomArrayItem` points))
  (bind loc (`Transformation|GetActorLocation` p))
  (`AI|Navigation|SimpleMovetoLocation` :Controller (`Pawn|GetController` self) :Goal loc))
'''


def remove_peds():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("S3_Ped_"):
            EAS.destroy_actor(a)
            n += 1
    return n


def run():
    if not EAL.does_asset_exist(BP):
        if not EAL.duplicate_asset(SRC, BP):
            raise RuntimeError("could not duplicate pedestrian BP")
    bp = EAL.load_asset(BP)
    if not bp:
        raise RuntimeError("pedestrian BP missing")
    try:
        bg.write_graph(bp, CODE)
        bg.compile_bp(bp)
        print("GRAPH_OK")
    except Exception as exc:
        print("GRAPH_ERR", repr(exc))
    bg.save(bp)
    try:
        cdo = bg.cdo(bp)
        print("CDO_AUTO", cdo.get_editor_property("auto_possess_ai"))
        print("CDO_MESH", cdo.get_editor_property("mesh").get_editor_property("skeletal_mesh_asset"))
    except Exception as exc:
        print("CDO_ERR", repr(exc))

    removed = remove_peds()
    made = 0
    for i, loc in enumerate(PEDS):
        ped = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(*loc),
                                         unreal.Rotator(pitch=0.0, yaw=45.0 * i, roll=0.0))
        ped.set_actor_label("S3_Ped_%02d" % i)
        ped.set_folder_path(FOLDER)
        made += 1
    unreal.EditorLevelLibrary.save_current_level()
    print("[S3P] removed", removed, "peds", made, "SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())

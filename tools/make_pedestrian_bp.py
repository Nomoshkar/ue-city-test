"""Create the NavMesh pedestrian Blueprint."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
importlib.reload(bg)


def run():
    bp = bg.create_bp("BP_Pedestrian", unreal.Character)
    bg.add_var(bp, "Target", None, object_class=unreal.Actor)
    bg.add_var(bp, "Idle", "bool")
    bg.add_var(bp, "IdleUntil", "float")
    bg.compile_bp(bp)
    code = r'''
(event `EventBeginPlay`
  (bind mv (`Variables|Character|GetCharacterMovement`))
  (`Variables|/Script/Engine.CharacterMovementComponent|SetMaxWalkSpeed` :self mv :MaxWalkSpeed (`Math|Random|RandomFloatinRange` 75.0 155.0))
  (`Utilities|Time|SetTimerbyFunctionName` :Object self :FunctionName "CheckState" :Time 0.5 :bLooping true)
  (bind points (`Actor|GetAllActorswithTag` :Tag "PedWaypoint")
    (:`then`
      (bind p (`Utilities|Array|RandomArrayItem` points))
      (`Variables|Default|SetTarget` p)
      (bind loc (`Transformation|GetActorLocation` p))
      (`AI|Navigation|SimpleMovetoLocation` :Controller (`Pawn|GetController` self) :Goal loc)
      (`Variables|Default|SetIdle` false))))

(event `Custom|CheckState`
  (bind now (`Utilities|Time|GetGameTimeinSeconds`))
  (if (`Variables|Default|GetIdle`)
    (if (> now (`Variables|Default|GetIdleUntil`))
      (bind points (`Actor|GetAllActorswithTag` :Tag "PedWaypoint")
        (:`then`
          (bind p (`Utilities|Array|RandomArrayItem` points))
          (`Variables|Default|SetTarget` p)
          (bind loc (`Transformation|GetActorLocation` p))
          (`AI|Navigation|SimpleMovetoLocation` :Controller (`Pawn|GetController` self) :Goal loc)
          (`Variables|Default|SetIdle` false)
          (return)))
      (else (return)))
    (else
      (bind target (`Variables|Default|GetTarget`))
      (bind dist (`Transformation|GetDistanceTo` :OtherActor target))
      (if (< dist 180.0)
        (bind mv (`Variables|Character|GetCharacterMovement`))
        (`Components|Movement|StopMovementImmediately` :self mv)
        (`Variables|Default|SetIdle` true)
        (`Variables|Default|SetIdleUntil` (+ now (`Math|Random|RandomFloatinRange` 2.0 6.0)))
        (return)
        (else (return))))))
'''
    try:
        bg.write_graph(bp, code)
        bg.compile_bp(bp)
        result = "pedestrian bp OK"
    except Exception as e:
        result = "pedestrian graph ERR " + repr(e)
    bg.save(bp)
    # CDO setup
    try:
        cdo = bg.cdo(bp)
        cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
        cdo.set_editor_property("ai_controller_class", unreal.AIController)
        mesh = cdo.get_editor_property("mesh")
        mesh.set_editor_property("skeletal_mesh_asset", unreal.EditorAssetLibrary.load_asset(
            "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple"))
        abp = unreal.EditorAssetLibrary.load_asset(
            "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
        mesh.set_editor_property("anim_class", abp.generated_class())
        mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -89))
        mesh.set_editor_property("relative_rotation", unreal.Rotator(pitch=0, yaw=270, roll=0))
        cm = cdo.get_editor_property("character_movement")
        cm.set_editor_property("use_rvo_avoidance", True)
        cm.set_editor_property("orient_rotation_to_movement", True)
        cm.set_editor_property("max_walk_speed", 110.0)
        bg.compile_bp(bp)
        bg.save(bp)
        result += " | CDO ok"
    except Exception as e:
        result += " | CDO ERR " + repr(e)
    return result


if __name__ == "__main__":
    print(run())



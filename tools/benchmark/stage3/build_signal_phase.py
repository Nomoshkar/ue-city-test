"""Create the Stage 3 signal phase lamp and replace the static lenses.

The lamp is a single emissive sphere with a tiny Tick graph.  Twelve instances
are placed over the four signal heads; each one hides/shows itself on the same
31 s cycle used by the traffic Blueprint.  The original static lens components
are hidden so the phase is authoritative.
"""
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
BP_PATH = "/Game/City/Stage3/Blueprints/BP_SignalPhaseLamp_S3"
FOLDER = "City/Stage3/Signals"
MAT = {
    0: "/Game/City/Materials/Instances/M_Signal_RedOn",
    1: "/Game/City/Materials/Instances/M_Signal_YellowOn",
    2: "/Game/City/Materials/Instances/M_Signal_GreenOn",
}
SPHERE = "/Engine/BasicShapes/Sphere"

CODE = r'''
(event `EventTick` (`DeltaSeconds`)
  (bind t (`Math|Float|%(Float)` (`Utilities|Time|GetGameTimeinSeconds`) 31.0))
  (bind ewG (< t 12.0))
  (bind ewY (and (>= t 12.0) (< t 15.0)))
  (bind nsG (and (>= t 16.5) (< t 26.5)))
  (bind nsY (and (>= t 26.5) (< t 29.5)))
  (bind axis (`Variables|Default|GetAxis`))
  (bind color (`Variables|Default|GetColorIndex`))
  (bind isGreen (select (== axis 0) ewG nsG))
  (bind isYellow (select (== axis 0) ewY nsY))
  (bind isRed (select (== axis 0)
                   (and (not ewG) (not ewY))
                   (and (not nsG) (not nsY))))
  (bind visible (select (== color 0)
                   isRed
                   (select (== color 1) isYellow isGreen)))
  (bind comp (`Actor|GetComponentbyClass` :ComponentClass "/Script/Engine.StaticMeshComponent"))
  (`Rendering|SetVisibility` :self comp :bNewVisibility visible :bPropagateToChildren false))
'''


def build_bp():
    if EAL.does_asset_exist(BP_PATH):
        EAL.delete_asset(BP_PATH)
    if not EAL.does_directory_exist("/Game/City/Stage3/Blueprints"):
        EAL.make_directory("/Game/City/Stage3/Blueprints")
    bp = bg.create_bp("BP_SignalPhaseLamp_S3", unreal.Actor,
                      folder="/Game/City/Stage3/Blueprints")
    bg.add_component(bp, "Lamp", unreal.StaticMeshComponent)
    bg.add_var(bp, "Axis", "int")
    bg.add_var(bp, "ColorIndex", "int")
    bg.compile_bp(bp)
    for name in ("Axis", "ColorIndex"):
        try:
            unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, name, True)
        except Exception as exc:
            print("EDITABLE_ERR", name, repr(exc))
    bg.compile_bp(bp)
    try:
        bg.write_graph(bp, CODE)
        bg.compile_bp(bp)
        print("GRAPH_OK")
    except Exception as exc:
        print("GRAPH_ERR", repr(exc))
    bg.save(bp)
    return bp


def remove_lamps():
    n = 0
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("S3_SignalLamp_"):
            EAS.destroy_actor(a)
            n += 1
    return n


def run():
    bp = build_bp()
    removed = remove_lamps()
    made = 0
    for signal in list(EAS.get_all_level_actors()):
        label = signal.get_actor_label()
        if not label.startswith("ST2_Signal_"):
            continue
        phase = 0 if label.endswith(("_NW", "_SE")) else 1
        for comp in signal.get_components_by_class(unreal.StaticMeshComponent):
            cname = comp.get_name()
            if cname.startswith("RedLens"):
                color = 0
            elif cname.startswith("YellowLens"):
                color = 1
            elif cname.startswith("GreenLens"):
                color = 2
            else:
                continue
            comp.set_visibility(False, False)
            loc = comp.get_world_location()
            scale = comp.get_world_scale()
            lamp = EAS.spawn_actor_from_class(bp.generated_class(), loc,
                                              unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
            lamp.set_actor_label("S3_SignalLamp_%s_%d" % (label.replace("ST2_Signal_", ""), color))
            lamp.set_folder_path(FOLDER)
            lamp.set_actor_scale3d(scale)
            mesh = lamp.get_component_by_class(unreal.StaticMeshComponent)
            mesh.set_static_mesh(EAL.load_asset(SPHERE))
            mesh.set_material(0, EAL.load_asset(MAT[color]))
            mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            try:
                mesh.set_cast_shadow(False)
            except Exception:
                pass
            lamp.set_editor_property("axis", phase)
            lamp.set_editor_property("color_index", color)
            # t=0 initial state: EW green, NS red; yellow hidden.
            initial_visible = (phase == 0 and color == 2) or (phase == 1 and color == 0)
            mesh.set_visibility(initial_visible, False)
            lamp.set_actor_hidden(False)
            made += 1
    unreal.EditorLevelLibrary.save_current_level()
    print("[S3L] removed", removed, "made", made, "SAVED")
    return "OK"


if __name__ == "__main__":
    print(run())

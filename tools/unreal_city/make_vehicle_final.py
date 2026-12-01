"""Create the final traffic vehicle BP cleanly and spawn the ten vehicles."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
import unreal_city.ue_helpers as ue
import unreal_city.place_traffic as pt
importlib.reload(bg)
importlib.reload(ue)
importlib.reload(pt)
EAS = ue.EAS
M = lambda n: unreal.EditorAssetLibrary.load_asset(ue.MAT_ROOT + "/Instances/" + n)

CODE = r'''
(event `EventBeginPlay`
  (`Variables|Default|SetSpeed` 0.0)
  (bind route (`Variables|Default|GetRoute`))
  (bind comp (`Actor|GetComponentbyClass` :self route :ComponentClass "/Script/Engine.SplineComponent"))
  (bind spl (`Utilities|Casting|CastToSplineComponent` comp)
    (:`then`
      (`Variables|Default|SetSpline` spl)
      (bind d (`Variables|Default|GetDistance`))
      (bind loc (`Spline|GetLocationatDistanceAlongSpline` :self spl :Distance d :CoordinateSpace "World"))
      (bind rot (`Spline|GetRotationatDistanceAlongSpline` :self spl :Distance d :CoordinateSpace "World"))
      (`Transformation|SetActorLocationAndRotation` :NewLocation loc :NewRotation rot :bSweep false :bTeleport false))
    (:`CastFailed`)))

(event `EventTick` (`DeltaSeconds`)
  (bind dt DeltaSeconds)
  (bind t (`Math|Float|%(Float)` (`Utilities|Time|GetGameTimeinSeconds`) 31.0))
  (bind ewG (< t 12.0))
  (bind ewY (and (>= t 12.0) (< t 15.0)))
  (bind nsG (and (>= t 16.5) (< t 26.5)))
  (bind nsY (and (>= t 26.5) (< t 29.5)))
  (bind dist (`Variables|Default|GetDistance`))
  (bind desired (`Variables|Default|GetDesiredSpeed`))
  (bind g1 (`Variables|Default|GetGate1`))
  (bind g2 (`Variables|Default|GetGate2`))
  (bind g3 (`Variables|Default|GetGate3`))
  (bind c1 (and (> g1 dist) (< g1 9999999.0)))
  (bind n1 (select c1 g1 9999999.0))
  (bind a1 (select c1 (`Variables|Default|GetAxis1`) 0))
  (bind c2 (and (> g2 dist) (< g2 n1)))
  (bind n2 (select c2 g2 n1))
  (bind a2 (select c2 (`Variables|Default|GetAxis2`) a1))
  (bind c3 (and (> g3 dist) (< g3 n2)))
  (bind n3 (select c3 g3 n2))
  (bind a3 (select c3 (`Variables|Default|GetAxis3`) a2))
  (bind green (select (== a3 0) ewG nsG))
  (bind distTo (- n3 dist))
  (bind stopDist (- n3 500.0))
  (bind raw (* (- stopDist dist) 1.4))
  (bind rawPos (`Math|Float|Max(Float)` raw 0.0))
  (bind rawCap (`Math|Float|Min(Float)` rawPos desired))
  (bind sigTarget (select (and (not green) (and (> distTo 0.0) (< distTo 2500.0))) rawCap desired))
  (bind player (`Game|GetPlayerCharacter` 0))
  (bind pd (`Transformation|GetDistanceTo` :OtherActor player))
  (bind dp (`Transformation|GetDotProductTo` :OtherActor player))
  (bind avoid (and (< pd 1000.0) (> dp 0.0)))
  (bind target (select avoid 0.0 sigTarget))
  (`Variables|Default|SetTargetSpeed` target)
  (bind speed (`Variables|Default|GetSpeed`))
  (bind newSpeed (`Math|Interpolation|FInterpTo` :Current speed :Target target :DeltaTime dt :InterpSpeed 3.0))
  (`Variables|Default|SetSpeed` newSpeed)
  (bind newDist (+ dist (* newSpeed dt)))
  (bind spl (`Variables|Default|GetSpline`))
  (bind splLen (`Spline|GetSplineLength` :self spl))
  (bind finalDist (select (> newDist splLen) 0.0 newDist))
  (`Variables|Default|SetDistance` finalDist)
  (bind loc (`Spline|GetLocationatDistanceAlongSpline` :self spl :Distance finalDist :CoordinateSpace "World"))
  (bind rot (`Spline|GetRotationatDistanceAlongSpline` :self spl :Distance finalDist :CoordinateSpace "World"))
  (`Transformation|SetActorLocationAndRotation` :NewLocation loc :NewRotation rot :bSweep true :bTeleport false))
'''


def run():
    bp = bg.create_bp("BP_TrafficVehicleFinal", unreal.Actor)
    bg.add_component(bp, "Mesh", unreal.StaticMeshComponent)
    bg.add_var(bp, "Route", None, object_class=unreal.Actor)
    bg.add_var(bp, "Spline", None, object_class=unreal.SplineComponent)
    for n in ("Distance", "Speed", "DesiredSpeed", "Gate1", "Gate2", "Gate3", "NextGate", "TargetSpeed"):
        bg.add_var(bp, n, "float")
    for n in ("Axis1", "Axis2", "Axis3", "NextAxis"):
        bg.add_var(bp, n, "int")
    bg.compile_bp(bp)
    for n in ("Route", "Distance", "DesiredSpeed", "Gate1", "Gate2", "Gate3", "Axis1", "Axis2", "Axis3"):
        try:
            unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, n, True)
        except Exception:
            pass
    bg.compile_bp(bp)
    try:
        bg.write_graph(bp, CODE)
        bg.compile_bp(bp)
        status = "final vehicle bp OK"
    except Exception as e:
        status = "final vehicle graph ERR " + repr(e)
    bg.save(bp)

    routes = {a.get_actor_label().replace("CITY_Route_", ""): a
              for a in EAS.get_all_level_actors() if a.get_actor_label().startswith("CITY_Route_")}
    for a in list(EAS.get_all_level_actors()):
        if a.get_actor_label().startswith("CITY_Vehicle_"):
            EAS.destroy_actor(a)
    made = 0
    for spec in pt.ROUTES:
        route = routes.get(spec["name"])
        if not route:
            continue
        car = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        car.set_actor_label("CITY_Vehicle_" + spec["name"])
        car.set_folder_path("City/Traffic/Vehicles")
        mesh = car.get_component_by_class(unreal.StaticMeshComponent)
        mesh.set_static_mesh(unreal.EditorAssetLibrary.load_asset("/Game/City/Meshes/Vehicles/" + spec["car"]))
        mesh.set_material(0, M(spec["paint"]))
        vals = {"route": route, "distance": float(spec["start"]), "speed": 0.0,
                "desired_speed": float(spec["speed"]),
                "gate1": 9999999.0, "gate2": 9999999.0, "gate3": 9999999.0,
                "axis1": 0, "axis2": 0, "axis3": 0}
        for i, (gx, gy, axis) in enumerate(spec["gates"][:3]):
            vals["gate" + str(i + 1)] = pt.gate_distance(spec["points"], (gx, gy))
            vals["axis" + str(i + 1)] = int(axis)
        for k, v in vals.items():
            try:
                car.set_editor_property(k, v)
            except Exception as e:
                print("set", spec["name"], k, e)
        made += 1
    ue.save_level()
    return status + " | vehicles " + str(made)


if __name__ == "__main__":
    print(run())

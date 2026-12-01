"""Resolve vehicle splines through a serialized route-actor reference."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
import unreal_city.ue_helpers as ue
importlib.reload(bg)
importlib.reload(ue)
EAS = ue.EAS


def run():
    bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Blueprints/BP_TrafficVehicle")
    if not bp:
        return "vehicle BP missing"
    # Add Route if it does not exist yet.
    try:
        bg.add_var(bp, "Route", None, object_class=unreal.Actor)
    except Exception:
        pass
    try:
        unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, "Route", True)
    except Exception as e:
        print("route editable", e)
    bg.compile_bp(bp)
    code = r'''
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
    try:
        bg.write_graph(bp, code)
        bg.compile_bp(bp)
        result = "vehicle route graph OK"
    except Exception as e:
        result = "vehicle route graph ERR " + repr(e)
    bg.save(bp)
    # assign route actors to vehicles
    routes = {}
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("CITY_Route_"):
            routes[a.get_actor_label().replace("CITY_Route_", "")] = a
    assigned = 0
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("CITY_Vehicle_"):
            name = a.get_actor_label().replace("CITY_Vehicle_", "")
            if name in routes:
                try:
                    a.set_editor_property("route", routes[name])
                    assigned += 1
                except Exception as e:
                    print("assign", name, e)
    ue.save_level()
    return result + " | routes assigned " + str(assigned)


if __name__ == "__main__":
    print(run())

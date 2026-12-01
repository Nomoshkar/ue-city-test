"""Create the traffic-signal Blueprint with three glowing lens components."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
importlib.reload(bg)


def run():
    bp = bg.create_bp("BP_TrafficSignal", unreal.Actor)
    bg.add_component(bp, "Body", unreal.StaticMeshComponent)
    bg.add_component(bp, "RedLens", unreal.StaticMeshComponent)
    bg.add_component(bp, "YellowLens", unreal.StaticMeshComponent)
    bg.add_component(bp, "GreenLens", unreal.StaticMeshComponent)
    bg.add_var(bp, "Axis", "int")
    bg.compile_bp(bp)
    code = r'''
(event `EventTick` (`DeltaSeconds`)
  (bind t (`Math|Float|%(Float)` (`Utilities|Time|GetGameTimeinSeconds`) 31.0))
  (bind isEW (== (`Variables|Default|GetAxis`) 0))
  (bind ewG (< t 12.0))
  (bind ewY (and (>= t 12.0) (< t 15.0)))
  (bind nsG (and (>= t 16.5) (< t 26.5)))
  (bind nsY (and (>= t 26.5) (< t 29.5)))
  (bind red (select isEW (not (or ewG ewY)) (not (or nsG nsY))))
  (bind green (select isEW ewG nsG))
  (bind yellow (select isEW ewY nsY))
  (`Rendering|SetVisibility` (`Variables|Default|GetRedLens`) red false)
  (`Rendering|SetVisibility` (`Variables|Default|GetYellowLens`) yellow false)
  (`Rendering|SetVisibility` (`Variables|Default|GetGreenLens`) green false))
'''
    try:
        bg.write_graph(bp, code)
        bg.compile_bp(bp)
        result = "signal bp OK"
    except Exception as e:
        result = "signal graph ERR " + repr(e)
    bg.save(bp)
    return result


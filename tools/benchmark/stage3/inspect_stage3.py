"""Inspect live editor, reusable BPs, and graph node options for Stage 3."""
import sys
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAL = unreal.EditorAssetLibrary

print("WORLD", UES.get_editor_world().get_name())
print("ACTORS", len(EAS.get_all_level_actors()))
for a in EAS.get_all_level_actors():
    label = a.get_actor_label()
    if label.startswith(("ST2_", "CITY_", "BENCH_")):
        pass
print("SIGNAL", [a.get_actor_label() for a in EAS.get_all_level_actors()
                 if a.get_actor_label().startswith("ST2_Signal_")])
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "ST2_Signal_NW":
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            loc = c.get_world_location()
            print("SIGCOMP", c.get_name(), round(loc.x), round(loc.y), round(loc.z))

for path in ("/Game/City/Blueprints/BP_TrafficVehicleFinal",
             "/Game/City/Blueprints/BP_TrafficVehicle",
             "/Game/City/Blueprints/BP_TrafficRoute",
             "/Game/City/Blueprints/BP_Pedestrian",
             "/Game/City/Blueprints/BP_TrafficSignal"):
    print("ASSET", path, EAL.does_asset_exist(path))

bp = EAL.load_asset("/Game/City/Blueprints/BP_TrafficVehicleFinal")
if bp:
    for query in ("SetActorHidden", "SetVisibility", "Hidden", "SetActorLocation"):
        try:
            print("TYPES", query, bg.find_types(bp, query)[:20])
        except Exception as exc:
            print("TYPESERR", query, repr(exc))
print("NAV", hasattr(unreal, "NavMeshBoundsVolume"), hasattr(unreal, "NavMeshBoundsVolume"))

"""List low-module components with mesh names and local Y/Z placement."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
REF = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
KEYS = ["NYAA", "NYAB", "NYAD", "NYAF"]
for key in KEYS:
    bp = unreal.EditorAssetLibrary.load_asset(REF + "BPP_%s_Ref_N1" % key)
    a = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(), unreal.Rotator())
    print("==", key)
    rows = []
    for comp in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh or comp.get_instance_count() == 0:
            continue
        ys = []
        zs = []
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            ys.append(t.translation.y)
            zs.append(t.translation.z)
        rows.append((min(zs), max(zs), min(ys), max(ys), comp.get_instance_count(), mesh.get_name()))
    rows.sort()
    for r in rows:
        print("  z=%7.1f..%7.1f y=%8.1f..%8.1f n=%4d %s" % r)
    EAS.destroy_actor(a)

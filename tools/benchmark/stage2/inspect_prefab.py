"""Inspect a prefab's ISM components to infer facade orientation."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PATH = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_NYAA_Ref_N1"
bp = unreal.EditorAssetLibrary.load_asset(PATH)
a = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(), unreal.Rotator())
print("ACTOR", a.get_actor_label(), a.get_actor_location())
for comp in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
    mesh = comp.get_editor_property("static_mesh")
    if not mesh:
        continue
    b = mesh.get_bounds()
    # instance centroid / y range to see which side detail sits on
    lo = [1e18] * 3
    hi = [-1e18] * 3
    for i in range(comp.get_instance_count()):
        t = comp.get_instance_transform(i, True)
        p = t.translation
        lo[0] = min(lo[0], p.x); hi[0] = max(hi[0], p.x)
        lo[1] = min(lo[1], p.y); hi[1] = max(hi[1], p.y)
        lo[2] = min(lo[2], p.z); hi[2] = max(hi[2], p.z)
    print("COMP", comp.get_name(), "| mesh", mesh.get_name(), "| n", comp.get_instance_count(),
          "| pivot_y", round(b.origin.y, 1), "| inst_y", [round(v, 1) for v in (lo[1], hi[1])],
          "| inst_z", [round(v, 1) for v in (lo[2], hi[2])])
EAS.destroy_actor(a)

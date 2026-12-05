"""Inspect first awning/sign instance transforms and mesh bounds."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
for label in ("ST2_Awning_A01", "ST2_Sign_Wall_A"):
    actor = None
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == label:
            actor = a
            break
    comp = actor.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    mesh = comp.get_editor_property("static_mesh")
    b = mesh.get_bounds()
    print(label, "mesh", mesh.get_name(),
          "origin", [round(v, 1) for v in (b.origin.x, b.origin.y, b.origin.z)],
          "extent", [round(v, 1) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)])
    for i in range(3):
        t = comp.get_instance_transform(i, True)
        loc = t.translation
        rot = t.rotation.rotator()
        scl = t.scale3d
        print("  inst", i, "loc", [round(v, 1) for v in (loc.x, loc.y, loc.z)],
              "rot", [round(v, 1) for v in (rot.pitch, rot.yaw, rot.roll)],
              "scale", [round(v, 2) for v in (scl.x, scl.y, scl.z)])
    print("  comp scale", comp.get_component_scale3d())

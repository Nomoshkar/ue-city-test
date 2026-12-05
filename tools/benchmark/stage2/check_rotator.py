"""Check Rotator constructor semantics and the awning quaternion."""
import unreal

r = unreal.Rotator(0.0, 180.0, 0.0)
print("ctor(0,180,0) -> pitch %.1f yaw %.1f roll %.1f" % (r.pitch, r.yaw, r.roll))
r2 = unreal.Rotator(pitch=0.0, yaw=270.0, roll=0.0)
print("kw(0,270,0) -> pitch %.1f yaw %.1f roll %.1f" % (r2.pitch, r2.yaw, r2.roll))
q = r2.quaternion()
r3 = q.rotator()
print("quat roundtrip -> pitch %.1f yaw %.1f roll %.1f" % (r3.pitch, r3.yaw, r3.roll))
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "ST2_Awning_A01":
        comp = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        t = comp.get_instance_transform(0, True)
        q = t.rotation
        rr = q.rotator()
        print("inst rot quat xyz/w", round(q.x, 3), round(q.y, 3), round(q.z, 3), round(q.w, 3))
        print("inst rot -> pitch %.1f yaw %.1f roll %.1f" % (rr.pitch, rr.yaw, rr.roll))
        for v in ((0, 0, 0), (0, 100, 0), (0, 0, 100)):
            p = t.transform_location(unreal.Vector(*v))
            print("  local", v, "->", [round(x, 1) for x in (p.x, p.y, p.z)])
        break

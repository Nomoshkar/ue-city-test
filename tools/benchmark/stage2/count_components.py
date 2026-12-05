"""Report component/instance counts and material diversity for Stage 2 actors."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows = []
uniq = set()
for a in EAS.get_all_level_actors():
    label = a.get_actor_label()
    if not label.startswith("ST2_"):
        continue
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    if not comps:
        continue
    inst = sum(c.get_instance_count() for c in comps)
    for c in comps:
        m = c.get_editor_property("static_mesh")
        if m:
            mats = tuple((c.get_material(i).get_path_name() if c.get_material(i) else "")
                         for i in range(len(m.get_editor_property("static_materials"))))
            uniq.add((m.get_path_name(), mats))
    rows.append((label, len(comps), inst))
rows.sort(key=lambda r: -r[1])
for r in rows[:40]:
    print("ACT %-34s comps %4d inst %5d" % r)
print("UNIQUE mesh+material sets", len(uniq))
print("TOTAL components", sum(r[1] for r in rows), "instances", sum(r[2] for r in rows))

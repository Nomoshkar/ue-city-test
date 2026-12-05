"""Report Stage 2 storefront group actors: hidden flags, transforms, world Z range."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def bounds(actor):
    lo = [1e18] * 3
    hi = [-1e18] * 3
    comps = actor.get_components_by_class(unreal.InstancedStaticMeshComponent)
    for comp in comps:
        mesh = comp.get_editor_property("static_mesh")
        if not mesh:
            continue
        b = mesh.get_bounds()
        c, e = b.origin, b.box_extent
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        p = t.transform_location(unreal.Vector(c.x + sx * e.x, c.y + sy * e.y,
                                                               c.z + sz * e.z))
                        for k, v in enumerate((p.x, p.y, p.z)):
                            lo[k] = min(lo[k], v)
                            hi[k] = max(hi[k], v)
    return lo, hi


for a in EAS.get_all_level_actors():
    label = a.get_actor_label()
    if not label.startswith("ST2_Awning") and not label.startswith("ST2_Sign_Wall_A"):
        continue
    lo, hi = bounds(a)
    comp = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    mesh = comp.get_editor_property("static_mesh") if comp else None
    print(label, "inst", comp.get_instance_count() if comp else -1,
          "mesh", mesh.get_name() if mesh else None,
          "z", round(lo[2], 1), round(hi[2], 1),
          "y", round(lo[1], 1), round(hi[1], 1))

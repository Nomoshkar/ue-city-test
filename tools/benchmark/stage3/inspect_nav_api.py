import unreal
print("NAVFUNCS", [n for n in dir(unreal.NavigationSystemV1) if any(k in n.lower() for k in ("build","nav","runtime","generation"))][:50])
print("RGEN", [n for n in dir(unreal.RuntimeGenerationType) if not n.startswith("_")])
print("VOLPROPS", [n for n in dir(unreal.NavMeshBoundsVolume) if not n.startswith("_")][:30])
for n in ("runtime_generation", "runtime_generation_type", "b_force_rebuild_on_load"):
    try:
        print("PROP", n, getattr(unreal.RecastNavMesh, n))
    except Exception as exc:
        print("PROPERR", n, repr(exc))

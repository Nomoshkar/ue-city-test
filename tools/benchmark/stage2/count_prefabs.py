"""Report component / instance counts for candidate Stage 2 prefabs."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
REF = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
HERO = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/"
PATHS = [
    ("NYAA", REF + "BPP_NYAA_Ref_N1"),
    ("NYAB", REF + "BPP_NYAB_Ref_N1"),
    ("NYAC", REF + "BPP_NYAC_Ref_N1"),
    ("NYAD", REF + "BPP_NYAD_Ref_N1"),
    ("NYAE", REF + "BPP_NYAE_Ref_N1"),
    ("NYAF", REF + "BPP_NYAF_Ref_N1"),
    ("NYH", REF + "BPP_NYH_Ref_N1"),
    ("CHB", REF + "BPP_CHB_Ref_A1_N1"),
    ("CHI", REF + "BPP_CHI_Ref_A1_N1"),
    ("CHB_base", REF + "BPP_CHB_Ref_A1_Level01_N1"),
    ("CHI_base", REF + "BPP_CHI_Ref_A1l_Level01_N1"),
]
for key, path in PATHS:
    bp = unreal.EditorAssetLibrary.load_asset(path)
    if not bp:
        print("MISS", key)
        continue
    a = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(), unreal.Rotator())
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    n = 0
    c = 0
    tris = 0
    for comp in comps:
        mesh = comp.get_editor_property("static_mesh")
        if not mesh:
            continue
        c += 1
        n += comp.get_instance_count()
        try:
            tris += mesh.get_num_triangles(0) * comp.get_instance_count()
        except Exception:
            pass
    print("COUNT %-9s comps=%3d instances=%6d tris=%9d" % (key, c, n, tris))
    EAS.destroy_actor(a)

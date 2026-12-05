"""Infer the detailed facade side of candidate prefabs from mesh names."""
import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
REF = "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/"
HERO = "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/"
PATHS = [
    ("NYAA", REF + "BPP_NYAA_Ref_N1"),
    ("NYAF", REF + "BPP_NYAF_Ref_N1"),
    ("CHI", REF + "BPP_CHI_Ref_A1_N1"),
    ("CHB", REF + "BPP_CHB_Ref_A1_N1"),
    ("SFA", REF + "BPP_SFA_Ref_N1"),
    ("SFB", REF + "BPP_SFB_Ref_N1"),
    ("SFJ", REF + "BPP_SFJ_Ref_N1"),
    ("NYH", REF + "BPP_NYH_Ref_N1"),
    ("NYG_Square", HERO + "BPP_Bldg_Hero_NYG_Modern_Square_A01_N1"),
    ("CHC", REF + "BPP_CHC_Ref_A1_N1"),
    ("CHE", REF + "BPP_CHE_Ref_A1_N1"),
    ("CHH", REF + "BPP_CHH_Ref_A1_N1"),
    ("SFD", REF + "BPP_SFD_Ref_N1"),
    ("SFE", REF + "BPP_SFE_Ref_N1"),
    ("CHD", REF + "BPP_CHD_Ref_A1_N1"),
]
KEYS = ("entrance", "store", "shop", "awning", "sign", "door", "window", "garage", "lobby")

for key, path in PATHS:
    bp = unreal.EditorAssetLibrary.load_asset(path)
    if not bp:
        print("MISS", key)
        continue
    a = EAS.spawn_actor_from_class(bp.generated_class(), unreal.Vector(), unreal.Rotator())
    print("==", key)
    agg = []
    for comp in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh or comp.get_instance_count() == 0:
            continue
        name = mesh.get_name().lower()
        if not any(k in name for k in KEYS):
            continue
        c = mesh.get_bounds().origin
        ys = []
        xs = []
        zs = []
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            p = t.transform_location(c)
            xs.append(p.x)
            ys.append(p.y)
            zs.append(p.z)
        agg.append((min(ys), max(ys), sum(ys) / len(ys), min(zs), max(zs), mesh.get_name()))
    agg.sort(key=lambda r: r[2])
    for row in agg:
        print("  ymin=%7.1f ymax=%7.1f yavg=%7.1f z=%6.1f..%6.1f %s" % row)
    EAS.destroy_actor(a)

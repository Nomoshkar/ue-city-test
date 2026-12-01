"""Measure a set of packed City Sample building prefabs without keeping the gallery."""
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
importlib.reload(ue)

LEVEL = "/Game/City/Benchmark/Levels/Lvl_PrefabGallery"
CITY = ue.LEVEL_PATH

PREFABS = [
    ("CHB_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHB_Ref_A1_N1"),
    ("CHC_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHC_Ref_A1_N1"),
    ("CHD_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHD_Ref_A1_N1"),
    ("CHE_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHE_Ref_A1_N1"),
    ("CHF_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHF_Ref_A1_N1"),
    ("CHH_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHH_Ref_A1_N1"),
    ("CHI_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_CHI_Ref_A1_N1"),
    ("NYG_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_NYG_Ref_N1"),
    ("NYH_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_NYH_Ref_N1"),
    ("SFB_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_SFB_Ref_N1"),
    ("SFC_Ref", "/Game/CitySampleBuildings/Building/Library/Kit_Ref_Bldg/LevelInstance/BPP_SFC_Ref_N1"),
    ("CHG_Mid", "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/BPP_Bldg_Hero_Mid_CHG_Long_A01_N1"),
    ("NYG_Tri", "/Game/CitySampleBuildings/Building/Library/Kit_Hero_Bldg/LevelInstance/BPP_Bldg_Hero_Mid_NYG_Triangle_B01_N1"),
]


def run():
    ok = ue.LES.new_level(LEVEL, False)
    print("[MEASURE] new_level", ok)
    if not ok:
        return "ABORT: new_level failed; city untouched"
    out = []
    x = 0.0
    for label, path in PREFABS:
        bp = unreal.EditorAssetLibrary.load_asset(path)
        if not bp:
            out.append(label + " MISSING " + path)
            continue
        try:
            actor = ue.spawn_actor(bp.generated_class(), (x, 0, 0), (0, 0, 0),
                                   "MEASURE_" + label, "City/Benchmark/Measure")
            origin, extent = actor.get_actor_bounds(False)
            actor.set_actor_location(unreal.Vector(x, 0, extent.z - origin.z), False, False)
            origin, extent = actor.get_actor_bounds(False)
            sms = actor.get_components_by_class(unreal.StaticMeshComponent)
            hism = actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
            out.append(label + " size_cm=" + str((round(extent.x * 2, 1), round(extent.y * 2, 1), round(extent.z * 2, 1))) +
                       " sm=" + str(len(sms)) + " hism=" + str(len(hism)))
        except Exception as e:
            out.append(label + " ERROR " + repr(e))
        x += 6000.0
    print("[MEASURE]\n" + "\n".join(out))
    ue.LES.load_level(CITY, unreal.LevelEditorUnsavedChangesPolicy.DISCARD)
    return out


if __name__ == "__main__":
    print(run())

"""Measure bounds of selected Stage 2 prop and vehicle meshes."""
import json
import unreal

OUT = r"F:\Projects\Git\ue-city-test\tools\benchmark\stage2\prop_bounds.json"
PH = "/Game/City/Benchmark/Imported/PolyHaven/Props"
DEKO = "/Game/Deko_MatrixDemo/City/Meshes"
CITY = "/Game/City/Meshes"
VEH = "/Game/CitySampleVehicles"
PATHS = [
    PH + "/tree_small_02_4k/StaticMeshes/tree_small_02_4k",
    PH + "/street_lamp_01_4k/StaticMeshes/street_lamp_01_4k",
    PH + "/fire_hydrant_4k/StaticMeshes/fire_hydrant",
    PH + "/metal_trash_can_4k/StaticMeshes/metal_trash_can",
    PH + "/modular_street_seating_4k/StaticMeshes/seat",
    PH + "/modular_street_seating_4k/StaticMeshes/seat_back",
    CITY + "/Props/SM_TrafficSignal",
    CITY + "/Props/SM_Bench",
    CITY + "/Props/SM_Streetlight",
    CITY + "/Props/SM_TrashCan",
    CITY + "/Props/SM_Hydrant",
    CITY + "/Props/SM_ParkingMeter",
    CITY + "/Props/SM_Bollard",
    CITY + "/Props/SM_Planter",
    CITY + "/Props/SM_Grate",
    DEKO + "/SM_BLDG_Prop_BA_Awning_A01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Awning_B01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Awning_C01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Awning_D01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Awning_E01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Sign_A01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Sign_B01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Sign_C01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Sign_D01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Sign_E01_N1",
    DEKO + "/SM_BLDG_Prop_BA_Banner_A01_N1",
    DEKO + "/SM_BLDG_Prop_BA_ATM_A01_N1",
    DEKO + "/SM_StandingSignAd_A01_N1",
    DEKO + "/SM_StandingSignAd_B02_N1",
    DEKO + "/SM_CTY_StreetSign_A01_N1",
    DEKO + "/SM_CTY_StreetSign_C01_N1",
    DEKO + "/SM_CTY_StreetSign_E01_N1",
    DEKO + "/SM_BLDG_Prop_Sign_Parking_A01_N1",
    DEKO + "/SM_BLDG_Prop_Lamp_Wall_A01_N1",
    DEKO + "/SM_BLDG_Prop_Lamp_Wall_B01_N1",
    DEKO + "/SM_BLDG_Prop_AC_Window_A01_N1",
    DEKO + "/SM_BLDG_Prop_AC_Window_A02_N1",
    DEKO + "/SM_BLDG_Prop_FirehoseConn_Outlet_A01_N1",
    DEKO + "/SM_Fence_ChainLink_A01_N1",
    DEKO + "/SM_BLDG_Prop_Clock_Corner_A01_N1",
    VEH + "/vehicle02_Car/Mesh/SM_vehCar_vehicle02_LOD",
    VEH + "/vehicle03_Car/Mesh/SM_vehCar_vehicle03_LOD",
    VEH + "/vehicle05_Car/Mesh/SM_vehCar_vehicle05_LOD",
    VEH + "/vehicle06_Car/Mesh/SM_vehCar_vehicle06_LOD",
    VEH + "/vehicle12_Car/Mesh/SM_vehCar_vehicle12_LOD",
    VEH + "/vehicle13_Car/Mesh/SM_vehCar_vehicle13_LOD",
    VEH + "/vehicle01_Van/Mesh/SM_vehVan_vehicle01_LOD",
    VEH + "/vehicle09_Van/Mesh/SM_vehVan_vehicle09_LOD",
    VEH + "/vehicle10_Bus/Mesh/SM_vehBus_vehicle10_LOD",
]
EAL = unreal.EditorAssetLibrary
out = []
for path in PATHS:
    mesh = EAL.load_asset(path)
    if not mesh:
        out.append({"path": path, "missing": True})
        continue
    b = mesh.get_bounds()
    out.append({
        "path": path,
        "name": mesh.get_name(),
        "origin": [round(v, 2) for v in (b.origin.x, b.origin.y, b.origin.z)],
        "extent": [round(v, 2) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)],
        "size": [round(v * 2, 2) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)],
        "materials": [m.get_name() if m else None for m in [mesh.get_material(i) for i in range(mesh.get_num_sections(0))]],
    })
    print("PROP", out[-1]["name"], out[-1].get("size"), flush=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print("WROTE", OUT)


if __name__ == "__main__":
    pass

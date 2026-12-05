"""List vehicle meshes, material slots and candidate paint materials."""
import unreal

EAL = unreal.EditorAssetLibrary
for root in ("/Game/CitySampleVehicles/vehicle10_Bus", "/Game/CitySampleVehicles/vehicle02_Car"):
    print("ROOT", root)
    for p in EAL.list_assets(root, recursive=True, include_folder=False):
        if any(k in p for k in ("SM_", "MI_", "M_")):
            print("  ", p)

mesh = EAL.load_asset("/Game/CitySampleVehicles/vehicle10_Bus/Mesh/SM_vehBus_vehicle10_LOD")
if mesh:
    print("BUS slots", len(mesh.get_editor_property("static_materials")))
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        mi = sm.get_editor_property("material_interface")
        print("  slot", i, mi.get_path_name() if mi else None)
mesh = EAL.load_asset("/Game/CitySampleVehicles/vehicle02_Car/Mesh/SM_vehCar_vehicle02_LOD")
if mesh:
    print("CAR slots", len(mesh.get_editor_property("static_materials")))
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        mi = sm.get_editor_property("material_interface")
        print("  slot", i, mi.get_path_name() if mi else None)

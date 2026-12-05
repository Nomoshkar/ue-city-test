"""Inspect SM_Streetlight and SM_Bench material slots."""
import unreal

EAL = unreal.EditorAssetLibrary
for name in ("SM_Streetlight", "SM_Bench", "SM_BusShelter", "SM_Planter", "SM_TrashCan",
             "SM_ParkingMeter"):
    mesh = EAL.load_asset("/Game/City/Meshes/Props/" + name)
    if not mesh:
        print("MISS", name)
        continue
    print("MESH", name, "slots", len(mesh.get_editor_property("static_materials")))
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        mi = sm.get_editor_property("material_interface")
        print("   ", i, mi.get_path_name() if mi else None)

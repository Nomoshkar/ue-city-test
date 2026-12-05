"""Print the bus and car LOD mesh material slots and paint material parameters."""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
for path in ("/Game/CitySampleVehicles/vehicle10_Bus/Mesh/SM_vehBus_vehicle10_LOD",
             "/Game/CitySampleVehicles/vehicle02_Car/Mesh/SM_vehCar_vehicle02_LOD"):
    mesh = EAL.load_asset(path)
    print("MESH", path.split("/")[-1])
    sms = mesh.get_editor_property("static_materials")
    print("  slots", len(sms))
    for i, sm in enumerate(sms):
        mi = sm.get_editor_property("material_interface")
        print("   ", i, mi.get_name() if mi else None)

for name in ("MI_vehbus_vehicle10_0", "MI_vehbus_vehicle10_1", "MI_vehbus_vehicle10_2",
             "MI_vehbus_vehicle10_4"):
    mat = EAL.load_asset("/Game/CitySampleVehicles/vehicle10_Bus/Material/MI/" + name)
    if not mat:
        continue
    vals = []
    for p in ("BaseColor", "Roughness", "Metallic", "PaintColor", "Color"):
        try:
            v = MEL.get_material_instance_vector_parameter_value(mat, p)
            vals.append("%s=(%.2f,%.2f,%.2f)" % (p, v.r, v.g, v.b))
        except Exception:
            pass
    print("MI", name, "parent", mat.get_editor_property("parent").get_name(), " | ".join(vals))

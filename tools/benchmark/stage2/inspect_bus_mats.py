"""Map bus LOD material slots to parents and parameters."""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
root = "/Game/CitySampleVehicles/vehicle10_Bus/Material/MI/MI_vehbus_vehicle10_%d"
for i in range(23):
    mat = EAL.load_asset(root % i)
    if not mat:
        continue
    parent = mat.get_editor_property("parent")
    try:
        vecs = list(MEL.get_material_instance_vector_parameter_names(mat))
    except Exception:
        vecs = []
    try:
        texs = list(MEL.get_material_instance_texture_parameter_names(mat))
    except Exception:
        texs = []
    print("SLOT %2d %-28s parent=%-28s vec=%s tex=%d" % (
        i, mat.get_name(), parent.get_name() if parent else "?", [str(v) for v in vecs], len(texs)))

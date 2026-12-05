"""Print parameter values and blend mode for the project glass materials."""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
for name in ("M_Glass_Office", "M_Glass_Storefront", "M_Glass_Clear", "M_Glass_Green"):
    path = "/Game/City/Materials/Instances/" + name
    mat = EAL.load_asset(path)
    if not mat:
        print("MISS", name)
        continue
    parent = mat.get_editor_property("parent")
    print("MAT", name, "parent", parent.get_name() if parent else None,
          "blend", parent.get_editor_property("blend_mode") if parent else None)
    for p in ("Roughness", "Metallic", "EmissiveStrength"):
        try:
            print("   ", p, MEL.get_material_instance_scalar_parameter_value(mat, p))
        except Exception as exc:
            print("   ", p, "ERR", repr(exc))
    for p in ("BaseColor", "EmissiveColor"):
        try:
            v = MEL.get_material_instance_vector_parameter_value(mat, p)
            print("   ", p, [round(v.x, 3), round(v.y, 3), round(v.z, 3), round(v.w, 3)])
        except Exception as exc:
            print("   ", p, "ERR", repr(exc))

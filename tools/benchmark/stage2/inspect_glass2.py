"""Print glass / lit-window MI parameters using LinearColor r/g/b/a."""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
for name in ("M_Glass_Office", "M_Glass_Storefront", "M_Glass_Clear", "M_Glass_Green",
             "M_WindowLit_Warm", "M_Metal_Black", "M_Trim_DarkStone", "M_City_Surface"):
    path = "/Game/City/Materials/Instances/" + name
    mat = EAL.load_asset(path)
    if not mat:
        path = "/Game/City/Materials/" + name
        mat = EAL.load_asset(path)
    if not mat:
        print("MISS", name)
        continue
    print("MAT", name, mat.get_class().get_name())
    if isinstance(mat, unreal.MaterialInstanceConstant):
        for p in ("Roughness", "Metallic", "EmissiveStrength"):
            try:
                print("   ", p, round(MEL.get_material_instance_scalar_parameter_value(mat, p), 4))
            except Exception:
                pass
        for p in ("BaseColor", "EmissiveColor"):
            try:
                v = MEL.get_material_instance_vector_parameter_value(mat, p)
                print("   ", p, [round(v.r, 3), round(v.g, 3), round(v.b, 3), round(v.a, 3)])
            except Exception:
                pass

"""Print trim/metal/glass MI values for the storefront palette."""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
for name in ("M_Trim_DarkStone", "M_Metal_Black", "M_WindowLit_Warm", "M_Glass_Green",
             "M_Glass_Clear", "M_ShopGlass_Bronze", "M_ShopLit_Warm", "M_ShopLit_Cool"):
    path = "/Game/City/Materials/Instances/" + name
    if not EAL.does_asset_exist(path):
        path = "/Game/City/Stage2/Materials/" + name
    mat = EAL.load_asset(path)
    if not mat:
        print("MISS", name)
        continue
    vals = []
    for p in ("Roughness", "Metallic", "EmissiveStrength"):
        try:
            vals.append("%s=%.2f" % (p, MEL.get_material_instance_scalar_parameter_value(mat, p)))
        except Exception:
            pass
    for p in ("BaseColor", "EmissiveColor"):
        try:
            v = MEL.get_material_instance_vector_parameter_value(mat, p)
            vals.append("%s=(%.3f,%.3f,%.3f)" % (p, v.r, v.g, v.b))
        except Exception:
            pass
    print("MAT", name, " | ".join(vals))

"""List material slots for Deko signage meshes."""
import unreal

EAL = unreal.EditorAssetLibrary
DEKO = "/Game/Deko_MatrixDemo/City/Meshes/"
for name in ("SM_BLDG_Prop_BA_Sign_A01_N1", "SM_BLDG_Prop_BA_Sign_B01_N1",
             "SM_BLDG_Prop_BA_Sign_C01_N1", "SM_BLDG_Prop_BA_Sign_D01_N1",
             "SM_BLDG_Prop_BA_Sign_E01_N1", "SM_BLDG_Prop_BA_Awning_A01_N1"):
    mesh = EAL.load_asset(DEKO + name)
    if not mesh:
        print("MISS", name)
        continue
    print("MESH", name)
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        mi = sm.get_editor_property("material_interface")
        print("  slot", i, mi.get_path_name() if mi else None)

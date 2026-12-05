"""List glass/window material instances and their scalar/vector parameters."""
import unreal

EAL = unreal.EditorAssetLibrary
for folder in ("/Game/City/Materials/Instances", "/Game/City/Materials"):
    print("FOLDER", folder)
    for path in EAL.list_assets(folder, recursive=False, include_folder=False):
        name = path.split("/")[-1].split(".")[0]
        if any(k in name.lower() for k in ("glass", "window", "trim", "metal", "concrete", "stone")):
            mat = EAL.load_asset(path)
            print("MAT", name, mat.get_class().get_name() if mat else "?")
            if mat and isinstance(mat, unreal.MaterialInstanceConstant):
                try:
                    scalars = unreal.MaterialEditingLibrary.get_scalar_parameter_names(mat)
                    vectors = unreal.MaterialEditingLibrary.get_vector_parameter_names(mat)
                    print("   scalars", list(scalars))
                    print("   vectors", list(vectors))
                except Exception as exc:
                    print("   params err", repr(exc))

"""Find tiling facade/window textures for a procedural skyline material."""
import unreal

EAL = unreal.EditorAssetLibrary
roots = ["/Game/CitySampleBuildings", "/Game/Deko_MatrixDemo", "/Game/City"]
for root in roots:
    if not EAL.does_directory_exist(root):
        continue
    print("ROOT", root)
    n = 0
    for path in EAL.list_assets(root, recursive=True, include_folder=False):
        obj = EAL.load_asset(path)
        if not isinstance(obj, unreal.Texture2D):
            continue
        name = obj.get_name()
        low = name.lower()
        if any(k in low for k in ("window", "facade", "bldg", "building", "wall", "glass", "trim", "ornament")):
            print("TEX", path)
            n += 1
            if n > 60:
                break
    print("ROOT", root, "count", n)

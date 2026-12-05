"""List large static meshes in installed building/kit content."""
import unreal

EAL = unreal.EditorAssetLibrary
roots = ["/Game/CitySampleBuildings", "/Game/Deko_MatrixDemo"]
for root in roots:
    if not EAL.does_directory_exist(root):
        print("SKIP", root)
        continue
    print("ROOT", root)
    n = 0
    for path in EAL.list_assets(root, recursive=True, include_folder=False):
        try:
            obj = EAL.load_asset(path)
        except Exception:
            continue
        if not isinstance(obj, unreal.StaticMesh):
            continue
        b = obj.get_bounds()
        e = b.box_extent
        size = (e.x * 2, e.y * 2, e.z * 2)
        if max(size) < 1500:
            continue
        name = obj.get_name()
        low = name.lower()
        if any(k in low for k in ("bldg", "building", "tower", "facade", "wall", "block", "skyscr")):
            print("MESH %-52s size=%s" % (name, [round(v) for v in size]))
            n += 1
            if n > 80:
                break
    print("ROOT", root, "listed", n)

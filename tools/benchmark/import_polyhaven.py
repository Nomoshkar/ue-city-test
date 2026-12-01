"""Import the downloaded Poly Haven glTF props and HDR into the benchmark content."""
import os
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
importlib.reload(ue)

SOURCE = r"F:\Projects\Unreal Projects\CitySandbox\SourceAssets\Benchmark\PolyHaven"
DEST_PROPS = "/Game/City/Benchmark/Imported/PolyHaven/Props"
DEST_LIGHT = "/Game/City/Benchmark/Imported/PolyHaven/Lighting"


def log(*a):
    print("[PHIMPORT]", *a)


def import_one(filename, destination):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", filename)
    task.set_editor_property("destination_path", destination)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = [str(p) for p in task.get_editor_property("imported_object_paths")]
    log("imported", filename, "->", paths)
    return paths


def run():
    for d in (DEST_PROPS, DEST_LIGHT):
        if not unreal.EditorAssetLibrary.does_directory_exist(d):
            unreal.EditorAssetLibrary.make_directory(d)
    if not os.path.isdir(SOURCE):
        return "source missing: " + SOURCE
    results = {}
    for root, dirs, files in os.walk(SOURCE):
        for f in files:
            lower = f.lower()
            full = os.path.join(root, f)
            if lower.endswith(".gltf"):
                results[f] = import_one(full, DEST_PROPS)
            elif lower.endswith(".hdr") or lower.endswith(".exr"):
                results[f] = import_one(full, DEST_LIGHT)
    return results


if __name__ == "__main__":
    print(run())

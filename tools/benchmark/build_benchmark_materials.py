"""Build benchmark PBR materials from Poly Haven textures."""
import os
import sys
import importlib
import unreal

TOOLS = r"F:\Projects\Git\ue-city-test\tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import unreal_city.ue_helpers as ue
importlib.reload(ue)

SOURCE = r"F:\Projects\Unreal Projects\CitySandbox\SourceAssets\Benchmark\PolyHaven\textures"
TEX_ROOT = "/Game/City/Benchmark/Imported/PolyHaven/Textures"
MAT_ROOT = "/Game/City/Benchmark/Materials"
MEL = unreal.MaterialEditingLibrary
MAT = unreal.MaterialProperty


def log(*a):
    print("[MAT]", *a)


def import_texture(full, dest):
    if not unreal.EditorAssetLibrary.does_directory_exist(dest):
        unreal.EditorAssetLibrary.make_directory(dest)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", full)
    task.set_editor_property("destination_path", dest)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = [str(p) for p in task.get_editor_property("imported_object_paths")]
    if not paths:
        return None
    tex = unreal.EditorAssetLibrary.load_asset(paths[0])
    name = os.path.basename(full).lower()
    try:
        if "_nor_" in name:
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif "_rough_" in name or "_ao_" in name:
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
        else:
            tex.set_editor_property("srgb", True)
        unreal.EditorAssetLibrary.save_asset(tex.get_path_name().split(".")[0])
    except Exception as exc:
        log("texture settings", full, exc)
    return tex


def new_material(name):
    path = MAT_ROOT + "/" + name
    ue.delete_asset(path)
    if not unreal.EditorAssetLibrary.does_directory_exist(MAT_ROOT):
        unreal.EditorAssetLibrary.make_directory(MAT_ROOT)
    mat = ue.AT.create_asset(name, MAT_ROOT, unreal.Material, unreal.MaterialFactoryNew())
    return mat


def add_scalar(mat, name, value, x, y):
    e = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(value))
    return e


def add_tex(mat, name, sampler, x, y):
    e = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    e.set_editor_property("parameter_name", name)
    try:
        e.set_editor_property("sampler_type", sampler)
    except Exception:
        pass
    return e


def build_surface_master():
    mat = new_material("M_Bench_Surface")
    world = MEL.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1400, -600)
    mask = MEL.create_material_expression(mat, unreal.MaterialExpressionComponentMask, -1200, -600)
    mask.set_editor_property("r", True)
    mask.set_editor_property("g", True)
    mask.set_editor_property("b", False)
    mask.set_editor_property("a", False)
    tiling = add_scalar(mat, "Tiling", 0.25, -1200, -420)
    mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1000, -600)
    MEL.connect_material_expressions(world, "", mask, "")
    MEL.connect_material_expressions(mask, "", mul, "A")
    MEL.connect_material_expressions(tiling, "", mul, "B")

    base = add_tex(mat, "BaseColorTex", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -750, -700)
    normal = add_tex(mat, "NormalTex", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -750, -420)
    rough = add_tex(mat, "RoughnessTex", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -750, -140)
    ao = add_tex(mat, "AOTex", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -750, 140)
    for node in (base, normal, rough, ao):
        MEL.connect_material_expressions(mul, "", node, "UVs")

    MEL.connect_material_property(base, "RGB", MAT.MP_BASE_COLOR)
    MEL.connect_material_property(normal, "RGB", MAT.MP_NORMAL)
    MEL.connect_material_property(rough, "R", MAT.MP_ROUGHNESS)
    MEL.connect_material_property(ao, "R", MAT.MP_AMBIENT_OCCLUSION)
    MEL.recompile_material(mat)
    ue.save_asset(MAT_ROOT + "/M_Bench_Surface")
    return mat


def build_paint_master():
    mat = new_material("M_Bench_Paint")
    col = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -200)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.7, 0.7, 0.7, 1.0))
    rough = add_scalar(mat, "Roughness", 0.65, -600, 60)
    MEL.connect_material_property(col, "", MAT.MP_BASE_COLOR)
    MEL.connect_material_property(rough, "", MAT.MP_ROUGHNESS)
    MEL.recompile_material(mat)
    ue.save_asset(MAT_ROOT + "/M_Bench_Paint")
    return mat


def make_mi(name, parent, tex_params=None, scalar_params=None, vector_params=None):
    path = MAT_ROOT + "/" + name
    ue.delete_asset(path)
    factory = unreal.MaterialInstanceConstantFactoryNew()
    mi = ue.AT.create_asset(name, MAT_ROOT, unreal.MaterialInstanceConstant, factory)
    MEL.set_material_instance_parent(mi, parent)
    for k, v in (tex_params or {}).items():
        MEL.set_material_instance_texture_parameter_value(mi, k, v)
    for k, v in (scalar_params or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vector_params or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, v)
    MEL.update_material_instance(mi)
    ue.save_asset(path)
    return mi


def run():
    if not os.path.isdir(SOURCE):
        return "source missing"
    tex = {}
    for root, dirs, files in os.walk(SOURCE):
        for f in files:
            if f.lower().endswith((".jpg", ".png")):
                asset_dir = TEX_ROOT + "/" + os.path.basename(os.path.dirname(os.path.join(root, f)))
                t = import_texture(os.path.join(root, f), asset_dir)
                if t:
                    tex[f] = t
    log("textures", len(tex))
    master = build_surface_master()
    paint = build_paint_master()

    def find(prefix):
        for k, v in tex.items():
            if k.startswith(prefix):
                return v
        return None

    asphalt_diff = find("asphalt_02_diff")
    asphalt_nor = find("asphalt_02_nor_gl")
    asphalt_rough = find("asphalt_02_rough")
    asphalt_ao = find("asphalt_02_ao")
    concrete_diff = find("concrete_floor_worn_001_diff")
    concrete_nor = find("concrete_floor_worn_001_nor_gl")
    concrete_rough = find("concrete_floor_worn_001_rough")
    concrete_ao = find("concrete_floor_worn_001_ao")

    made = []
    if asphalt_diff and asphalt_nor and asphalt_rough and asphalt_ao:
        made.append(make_mi("MI_Bench_Asphalt", master,
                            {"BaseColorTex": asphalt_diff, "NormalTex": asphalt_nor,
                             "RoughnessTex": asphalt_rough, "AOTex": asphalt_ao},
                            {"Tiling": 0.25}).get_name())
    if concrete_diff and concrete_nor and concrete_rough and concrete_ao:
        made.append(make_mi("MI_Bench_Sidewalk", master,
                            {"BaseColorTex": concrete_diff, "NormalTex": concrete_nor,
                             "RoughnessTex": concrete_rough, "AOTex": concrete_ao},
                            {"Tiling": 0.25}).get_name())
    made.append(make_mi("MI_Bench_Paint_White", paint, vector_params={"Color": unreal.LinearColor(0.72, 0.72, 0.68, 1.0)}, scalar_params={"Roughness": 0.6}).get_name())
    made.append(make_mi("MI_Bench_Paint_Yellow", paint, vector_params={"Color": unreal.LinearColor(0.72, 0.52, 0.05, 1.0)}, scalar_params={"Roughness": 0.6}).get_name())
    made.append(make_mi("MI_Bench_Paint_Dark", paint, vector_params={"Color": unreal.LinearColor(0.03, 0.03, 0.035, 1.0)}, scalar_params={"Roughness": 0.8}).get_name())
    return "textures=" + str(len(tex)) + " materials=" + str(made)


if __name__ == "__main__":
    print(run())


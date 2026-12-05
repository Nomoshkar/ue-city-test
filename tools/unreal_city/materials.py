"""Unreal-native material library for the City Sandbox.

A small number of master materials (surface, noise surface, foliage, glass,
unlit emissive) with material instances for all city surfaces.  This keeps
shader permutations and memory low for both Windows and a future WebGPU build.
"""
import unreal
import importlib
import sys

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
importlib.reload(ue)

MEL = unreal.MaterialEditingLibrary
MAT = unreal.MaterialProperty
ROOT = ue.MAT_ROOT

_surface_master = None
_noise_master = None
_foliage_master = None
_emissive_master = None


def _new_material(name):
    path = ROOT + "/" + name
    ue.delete_asset(path)
    mat = ue.AT.create_asset(name, ROOT, unreal.Material, unreal.MaterialFactoryNew())
    return mat


def _param(mat, cls, name, x, y, default):
    e = MEL.create_material_expression(mat, cls, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", default)
    return e


def _build_surface(name, noise=False, two_sided=False):
    mat = _new_material(name)
    mat.set_editor_property("two_sided", two_sided)

    color = _param(mat, unreal.MaterialExpressionVectorParameter, "BaseColor", -1000, -300,
                   unreal.LinearColor(0.35, 0.35, 0.35, 1.0))
    rough = _param(mat, unreal.MaterialExpressionScalarParameter, "Roughness", -1000, -60, 0.55)
    metal = _param(mat, unreal.MaterialExpressionScalarParameter, "Metallic", -1000, 80, 0.0)
    ecol = _param(mat, unreal.MaterialExpressionVectorParameter, "EmissiveColor", -1000, 240,
                  unreal.LinearColor(1.0, 0.7, 0.35, 1.0))
    estr = _param(mat, unreal.MaterialExpressionScalarParameter, "EmissiveStrength", -1000, 420, 0.0)

    if noise:
        world = MEL.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1450, -600)
        noise_node = MEL.create_material_expression(mat, unreal.MaterialExpressionNoise, -1200, -600)
        try:
            MEL.connect_material_expressions(world, "", noise_node, "Position")
        except Exception:
            pass
        try:
            noise_node.set_editor_property("scale", 0.01)
        except Exception:
            pass
        try:
            noise_node.set_editor_property("quality", 1)
        except Exception:
            pass
        lo = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, -800, -700)
        lo.set_editor_property("r", 0.90)
        hi = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, -800, -560)
        hi.set_editor_property("r", 1.10)
        lerp = MEL.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -600, -600)
        MEL.connect_material_expressions(lo, "", lerp, "A")
        MEL.connect_material_expressions(hi, "", lerp, "B")
        MEL.connect_material_expressions(noise_node, "", lerp, "Alpha")
        mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -360, -430)
        MEL.connect_material_expressions(color, "", mul, "A")
        MEL.connect_material_expressions(lerp, "", mul, "B")
        MEL.connect_material_property(mul, "", MAT.MP_BASE_COLOR)
    else:
        MEL.connect_material_property(color, "", MAT.MP_BASE_COLOR)

    MEL.connect_material_property(rough, "", MAT.MP_ROUGHNESS)
    MEL.connect_material_property(metal, "", MAT.MP_METALLIC)

    emul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -700, 330)
    MEL.connect_material_expressions(ecol, "", emul, "A")
    MEL.connect_material_expressions(estr, "", emul, "B")
    MEL.connect_material_property(emul, "", MAT.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat)
    ue.save_asset(ROOT + "/" + name)
    return mat


def _build_emissive():
    mat = _new_material("M_City_Emissive")
    try:
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    except Exception:
        pass
    ecol = _param(mat, unreal.MaterialExpressionVectorParameter, "EmissiveColor", -800, -200,
                  unreal.LinearColor(1.0, 0.2, 0.1, 1.0))
    estr = _param(mat, unreal.MaterialExpressionScalarParameter, "EmissiveStrength", -800, 40, 20.0)
    mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, -500, -80)
    MEL.connect_material_expressions(ecol, "", mul, "A")
    MEL.connect_material_expressions(estr, "", mul, "B")
    MEL.connect_material_property(mul, "", MAT.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat)
    ue.save_asset(ROOT + "/M_City_Emissive")
    return mat


def build_masters():
    global _surface_master, _noise_master, _foliage_master, _emissive_master
    _surface_master = _build_surface("M_City_Surface")
    _noise_master = _build_surface("M_City_SurfaceNoise", noise=True)
    _foliage_master = _build_surface("M_City_Foliage", noise=True, two_sided=True)
    _emissive_master = _build_emissive()
    return "masters built"


def mi(name, parent, color, roughness=0.55, metallic=0.0,
       emissive_color=None, emissive_strength=None, folder=ROOT + "/Instances"):
    return ue.create_material_instance(
        name, parent, base_color=color, roughness=roughness, metallic=metallic,
        emissive_color=emissive_color, emissive_strength=emissive_strength, folder=folder)


def build_instances():
    if _surface_master is None:
        build_masters()
    S = _surface_master
    N = _noise_master
    F = _foliage_master
    E = _emissive_master
    made = []

    def add(name, parent, color, rough, metal, em=None, es=None):
        mi(name, parent, color, rough, metal, em, es)
        made.append(name)

    # --- building surfaces (world-space variation) ---
    add("M_Brick_Red", N, (0.34, 0.045, 0.032, 1), 0.84, 0.0)
    add("M_Brick_Brown", N, (0.19, 0.055, 0.032, 1), 0.86, 0.0)
    add("M_Brick_DarkRed", N, (0.15, 0.028, 0.022, 1), 0.88, 0.0)
    add("M_Limestone_Cream", N, (0.66, 0.60, 0.47, 1), 0.68, 0.0)
    add("M_Limestone_Gray", N, (0.43, 0.44, 0.43, 1), 0.72, 0.0)
    add("M_Stone_Sand", N, (0.50, 0.41, 0.29, 1), 0.76, 0.0)
    add("M_Concrete_Warm", N, (0.36, 0.35, 0.32, 1), 0.80, 0.0)
    add("M_Concrete_Gray", N, (0.31, 0.32, 0.33, 1), 0.82, 0.0)
    add("M_Concrete_White", N, (0.40, 0.40, 0.38, 1), 0.74, 0.0)
    add("M_Brick_Tan", N, (0.34, 0.22, 0.13, 1), 0.86, 0.0)
    add("M_Terracotta", N, (0.38, 0.15, 0.08, 1), 0.82, 0.0)
    add("M_Painted_Green", N, (0.06, 0.15, 0.10, 1), 0.62, 0.0)
    add("M_Painted_Navy", N, (0.03, 0.06, 0.12, 1), 0.55, 0.0)

    # --- trim / metal / roof ---
    add("M_Trim_LightStone", S, (0.68, 0.64, 0.54, 1), 0.62, 0.0)
    add("M_Trim_DarkStone", S, (0.18, 0.19, 0.19, 1), 0.65, 0.0)
    add("M_Metal_Black", S, (0.022, 0.024, 0.027, 1), 0.32, 1.0)
    add("M_Metal_Dark", S, (0.045, 0.050, 0.058, 1), 0.38, 0.9)
    add("M_Metal_Bronze", S, (0.16, 0.095, 0.045, 1), 0.38, 1.0)
    add("M_Metal_Green", S, (0.035, 0.10, 0.065, 1), 0.45, 0.8)
    add("M_Chrome", S, (0.6, 0.62, 0.65, 1), 0.08, 1.0)
    add("M_Roof_Dark", S, (0.045, 0.048, 0.052, 1), 0.9, 0.0)
    add("M_Roof_Gravel", N, (0.18, 0.17, 0.15, 1), 0.95, 0.0)
    add("M_Copper_Patina", N, (0.10, 0.30, 0.24, 1), 0.65, 0.3)

    # --- glass and windows ---
    add("M_Glass_Office", S, (0.035, 0.095, 0.155, 1), 0.035, 0.35)
    add("M_Glass_Green", S, (0.025, 0.110, 0.095, 1), 0.035, 0.30)
    add("M_Glass_Storefront", S, (0.020, 0.050, 0.070, 1), 0.05, 0.20)
    add("M_Glass_Clear", S, (0.10, 0.16, 0.20, 1), 0.03, 0.10)
    add("M_WindowLit_Warm", S, (0.08, 0.06, 0.035, 1), 0.35, 0.0,
        (1.0, 0.58, 0.26, 1), 6.0)
    add("M_WindowLit_Cool", S, (0.03, 0.05, 0.07, 1), 0.3, 0.0,
        (0.40, 0.62, 1.0, 1), 4.0)
    add("M_WindowLit_Office", S, (0.04, 0.055, 0.07, 1), 0.25, 0.0,
        (0.75, 0.86, 1.0, 1), 7.0)

    # --- ground / paint ---
    add("M_Asphalt", N, (0.045, 0.047, 0.051, 1), 0.92, 0.0)
    add("M_Asphalt_Light", N, (0.040, 0.042, 0.045, 1), 0.92, 0.0)
    add("M_Sidewalk", N, (0.20, 0.20, 0.195, 1), 0.88, 0.0)
    add("M_Sidewalk_Dark", N, (0.12, 0.12, 0.12, 1), 0.90, 0.0)
    add("M_Curb", N, (0.28, 0.28, 0.27, 1), 0.84, 0.0)
    add("M_RoadPaint_White", S, (0.72, 0.72, 0.68, 1), 0.62, 0.0)
    add("M_RoadPaint_Yellow", S, (0.72, 0.52, 0.05, 1), 0.62, 0.0)
    add("M_Grass", F, (0.055, 0.155, 0.035, 1), 0.9, 0.0)
    add("M_Grass_Dark", F, (0.030, 0.080, 0.020, 1), 0.92, 0.0)
    add("M_Water", S, (0.015, 0.045, 0.065, 1), 0.05, 0.0,
        (0.01, 0.04, 0.06, 1), 0.25)

    # --- props / nature ---
    add("M_Wood_Bench", S, (0.20, 0.11, 0.055, 1), 0.7, 0.0)
    add("M_Bark", N, (0.10, 0.065, 0.04, 1), 0.95, 0.0)
    add("M_Leaves", F, (0.040, 0.155, 0.020, 1), 0.84, 0.0)
    add("M_Leaves_Autumn", F, (0.20, 0.075, 0.015, 1), 0.88, 0.0)
    add("M_Soil", N, (0.075, 0.045, 0.025, 1), 1.0, 0.0)
    add("M_Dumpster_Green", S, (0.035, 0.09, 0.05, 1), 0.5, 0.5)
    add("M_Hydrant_Red", S, (0.55, 0.02, 0.015, 1), 0.4, 0.2)
    add("M_Fabric_Red", S, (0.36, 0.025, 0.02, 1), 0.92, 0.0)
    add("M_Fabric_Green", S, (0.02, 0.16, 0.07, 1), 0.92, 0.0)
    add("M_Fabric_Blue", S, (0.02, 0.06, 0.18, 1), 0.92, 0.0)
    add("M_Fabric_Cream", S, (0.55, 0.48, 0.35, 1), 0.92, 0.0)
    add("M_Paint_Taxi", S, (0.85, 0.52, 0.015, 1), 0.24, 0.5)
    add("M_Paint_Red", S, (0.42, 0.015, 0.012, 1), 0.22, 0.55)
    add("M_Paint_Blue", S, (0.015, 0.09, 0.28, 1), 0.22, 0.55)
    add("M_Paint_White", S, (0.65, 0.65, 0.63, 1), 0.2, 0.45)
    add("M_Paint_Black", S, (0.018, 0.018, 0.02, 1), 0.18, 0.6)
    add("M_Paint_Silver", S, (0.38, 0.40, 0.42, 1), 0.2, 0.8)
    add("M_Tire", S, (0.012, 0.012, 0.012, 1), 0.9, 0.0)
    add("M_Headlight", S, (0.8, 0.8, 0.7, 1), 0.2, 0.0,
        (1.0, 0.92, 0.7, 1), 2.0)
    add("M_Taillight", S, (0.4, 0.01, 0.01, 1), 0.2, 0.0,
        (1.0, 0.02, 0.01, 1), 2.0)

    # --- unlit emissive lenses and lamps ---
    for nm, col in [("M_Signal_RedOff", (0.12, 0.005, 0.003, 1)),
                    ("M_Signal_YellowOff", (0.12, 0.06, 0.005, 1)),
                    ("M_Signal_GreenOff", (0.003, 0.07, 0.025, 1)),
                    ("M_Signal_RedOn", (1.0, 0.015, 0.01, 1)),
                    ("M_Signal_YellowOn", (1.0, 0.55, 0.01, 1)),
                    ("M_Signal_GreenOn", (0.02, 1.0, 0.25, 1)),
                    ("M_Lamp_Warm", (1.0, 0.72, 0.38, 1)),
                    ("M_Lamp_White", (0.9, 0.95, 1.0, 1))]:
        strength = 0.25 if nm.endswith("Off") else 18.0
        mi(nm, E, col, 0.0, 0.0, col, strength)
        made.append(nm)

    return "instances: " + str(len(made))


def refresh_instances():
    """Update existing material-instance parameters in place, preserving references."""
    updates = {
        "M_Brick_Red": ((0.34, 0.045, 0.032, 1), 0.84, 0.0),
        "M_Brick_Brown": ((0.19, 0.055, 0.032, 1), 0.86, 0.0),
        "M_Brick_DarkRed": ((0.15, 0.028, 0.022, 1), 0.88, 0.0),
        "M_Limestone_Cream": ((0.66, 0.60, 0.47, 1), 0.68, 0.0),
        "M_Limestone_Gray": ((0.43, 0.44, 0.43, 1), 0.72, 0.0),
        "M_Stone_Sand": ((0.50, 0.41, 0.29, 1), 0.76, 0.0),
        "M_Concrete_Warm": ((0.36, 0.35, 0.32, 1), 0.80, 0.0),
        "M_Concrete_Gray": ((0.31, 0.32, 0.33, 1), 0.82, 0.0),
        "M_Concrete_White": ((0.55, 0.55, 0.52, 1), 0.70, 0.0),
        "M_Trim_LightStone": ((0.68, 0.64, 0.54, 1), 0.62, 0.0),
        "M_Trim_DarkStone": ((0.18, 0.19, 0.19, 1), 0.65, 0.0),
        "M_Metal_Black": ((0.022, 0.024, 0.027, 1), 0.32, 1.0),
        "M_Metal_Dark": ((0.045, 0.050, 0.058, 1), 0.38, 0.9),
        "M_Glass_Office": ((0.035, 0.095, 0.155, 1), 0.035, 0.35),
        "M_Glass_Green": ((0.025, 0.110, 0.095, 1), 0.035, 0.30),
        "M_Glass_Storefront": ((0.020, 0.050, 0.070, 1), 0.05, 0.20),
        "M_Glass_Clear": ((0.10, 0.16, 0.20, 1), 0.03, 0.10),
        "M_Asphalt": ((0.090, 0.092, 0.096, 1), 0.91, 0.0),
        "M_Sidewalk": ((0.40, 0.40, 0.39, 1), 0.86, 0.0),
        "M_Sidewalk_Dark": ((0.24, 0.24, 0.23, 1), 0.90, 0.0),
        "M_Curb": ((0.46, 0.46, 0.44, 1), 0.82, 0.0),
        "M_Grass": ((0.055, 0.155, 0.035, 1), 0.90, 0.0),
        "M_Leaves": ((0.055, 0.19, 0.030, 1), 0.82, 0.0),
        "M_Roof_Dark": ((0.045, 0.048, 0.052, 1), 0.90, 0.0),
    }
    for name, (color, rough, metal) in updates.items():
        path = ue.MAT_ROOT + "/Instances/" + name
        mi_asset = unreal.EditorAssetLibrary.load_asset(path)
        if not mi_asset:
            continue
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
            mi_asset, "BaseColor", unreal.LinearColor(*color))
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi_asset, "Roughness", float(rough))
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(
            mi_asset, "Metallic", float(metal))
        unreal.MaterialEditingLibrary.update_material_instance(mi_asset)
        unreal.EditorAssetLibrary.save_asset(path)
    return "instances refreshed: " + str(len(updates))


if __name__ == "__main__":
    print(build_masters())
    print(build_instances())

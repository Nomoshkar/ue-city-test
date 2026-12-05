"""Author a procedural window-grid material for the Stage 2 skyline boxes.

The material draws a 4.0 m x 3.5 m window grid on every vertical face of a
box using world position, lights a deterministic subset of the windows warm,
and leaves roofs and mullions dark.  No textures are used.
"""
import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
PATH = "/Game/City/Stage2/Materials/M_Skyline_Windows"


def expr(mat, cls, x, y, **props):
    e = MEL.create_material_expression(mat, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def const(mat, value, x, y):
    return expr(mat, unreal.MaterialExpressionConstant, x, y, r=float(value))


def mask(mat, src, out_name, r=False, g=False, b=False, a=False, x=0, y=0):
    m = expr(mat, unreal.MaterialExpressionComponentMask, x, y, R=r, G=g, B=b, A=a)
    MEL.connect_material_expressions(src, out_name, m, "")
    return m


def build():
    if EAL.does_asset_exist(PATH):
        EAL.delete_asset(PATH)
    mat = AT.create_asset("M_Skyline_Windows", "/Game/City/Stage2/Materials",
                          unreal.Material, unreal.MaterialFactoryNew())
    MEL = unreal.MaterialEditingLibrary

    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -2200, 0)
    wn = expr(mat, unreal.MaterialExpressionVertexNormalWS, -2200, 300)

    px = mask(mat, wp, "", r=True, x=-2000, y=-100)
    py = mask(mat, wp, "", g=True, x=-2000, y=100)
    pz = mask(mat, wp, "", b=True, x=-2000, y=300)
    nx = mask(mat, wn, "", r=True, x=-2000, y=500)
    nz = mask(mat, wn, "", b=True, x=-2000, y=700)

    abs_nx = expr(mat, unreal.MaterialExpressionAbs, -1800, 500)
    MEL.connect_material_expressions(nx, "", abs_nx, "")

    # h = lerp(px, py, abs(nx)): horizontal coordinate of the wall
    lerp_h = expr(mat, unreal.MaterialExpressionLinearInterpolate, -1600, 0)
    MEL.connect_material_expressions(px, "", lerp_h, "A")
    MEL.connect_material_expressions(py, "", lerp_h, "B")
    MEL.connect_material_expressions(abs_nx, "", lerp_h, "Alpha")

    c400 = const(mat, 400.0, -1800, -400)
    c350 = const(mat, 350.0, -1800, -300)
    hu = expr(mat, unreal.MaterialExpressionDivide, -1400, -100)
    MEL.connect_material_expressions(lerp_h, "", hu, "A")
    MEL.connect_material_expressions(c400, "", hu, "B")
    hv = expr(mat, unreal.MaterialExpressionDivide, -1400, 100)
    MEL.connect_material_expressions(pz, "", hv, "A")
    MEL.connect_material_expressions(c350, "", hv, "B")

    fu = expr(mat, unreal.MaterialExpressionFrac, -1200, -100)
    MEL.connect_material_expressions(hu, "", fu, "")
    fv = expr(mat, unreal.MaterialExpressionFrac, -1200, 100)
    MEL.connect_material_expressions(hv, "", fv, "")

    c05 = const(mat, 0.5, -1200, -300)
    cu = expr(mat, unreal.MaterialExpressionSubtract, -1000, -100)
    MEL.connect_material_expressions(fu, "", cu, "A")
    MEL.connect_material_expressions(c05, "", cu, "B")
    au = expr(mat, unreal.MaterialExpressionAbs, -850, -100)
    MEL.connect_material_expressions(cu, "", au, "")

    cv = expr(mat, unreal.MaterialExpressionSubtract, -1000, 100)
    MEL.connect_material_expressions(fv, "", cv, "A")
    MEL.connect_material_expressions(c05, "", cv, "B")
    av = expr(mat, unreal.MaterialExpressionAbs, -850, 100)
    MEL.connect_material_expressions(cv, "", av, "")

    cw = const(mat, 0.29, -1000, -250)
    ch = const(mat, 0.26, -1000, 250)
    # step(Y,X) is 1 when X >= Y; invert it for a window band.
    su = expr(mat, unreal.MaterialExpressionStep, -850, -100)
    MEL.connect_material_expressions(cw, "", su, "Y")
    MEL.connect_material_expressions(au, "", su, "X")
    mu = expr(mat, unreal.MaterialExpressionOneMinus, -700, -100)
    MEL.connect_material_expressions(su, "", mu, "")
    sv = expr(mat, unreal.MaterialExpressionStep, -850, 100)
    MEL.connect_material_expressions(ch, "", sv, "Y")
    MEL.connect_material_expressions(av, "", sv, "X")
    mv = expr(mat, unreal.MaterialExpressionOneMinus, -700, 100)
    MEL.connect_material_expressions(sv, "", mv, "")

    abs_nz = expr(mat, unreal.MaterialExpressionAbs, -1600, 700)
    MEL.connect_material_expressions(nz, "", abs_nz, "")
    half = const(mat, 0.5, -1400, 750)
    facade_step = expr(mat, unreal.MaterialExpressionStep, -1200, 700)
    MEL.connect_material_expressions(half, "", facade_step, "Y")
    MEL.connect_material_expressions(abs_nz, "", facade_step, "X")
    facade = expr(mat, unreal.MaterialExpressionOneMinus, -1050, 700)
    MEL.connect_material_expressions(facade_step, "", facade, "")

    m1 = expr(mat, unreal.MaterialExpressionMultiply, -500, 0)
    MEL.connect_material_expressions(mu, "", m1, "A")
    MEL.connect_material_expressions(mv, "", m1, "B")
    winmask = expr(mat, unreal.MaterialExpressionMultiply, -350, 100)
    MEL.connect_material_expressions(m1, "", winmask, "A")
    MEL.connect_material_expressions(facade, "", winmask, "B")

    # deterministic per-cell random value
    floor_u = expr(mat, unreal.MaterialExpressionFloor, -1200, -450)
    MEL.connect_material_expressions(hu, "", floor_u, "")
    floor_v = expr(mat, unreal.MaterialExpressionFloor, -1200, -350)
    MEL.connect_material_expressions(hv, "", floor_v, "")
    k1 = const(mat, 12.9898, -1000, -500)
    k2 = const(mat, 78.233, -1000, -400)
    a1 = expr(mat, unreal.MaterialExpressionMultiply, -850, -500)
    MEL.connect_material_expressions(floor_u, "", a1, "A")
    MEL.connect_material_expressions(k1, "", a1, "B")
    a2 = expr(mat, unreal.MaterialExpressionMultiply, -850, -400)
    MEL.connect_material_expressions(floor_v, "", a2, "A")
    MEL.connect_material_expressions(k2, "", a2, "B")
    a3 = expr(mat, unreal.MaterialExpressionAdd, -700, -450)
    MEL.connect_material_expressions(a1, "", a3, "A")
    MEL.connect_material_expressions(a2, "", a3, "B")
    sn = expr(mat, unreal.MaterialExpressionSine, -550, -450)
    MEL.connect_material_expressions(a3, "", sn, "")
    k3 = const(mat, 43758.5453, -550, -600)
    a4 = expr(mat, unreal.MaterialExpressionMultiply, -400, -450)
    MEL.connect_material_expressions(sn, "", a4, "A")
    MEL.connect_material_expressions(k3, "", a4, "B")
    rnd = expr(mat, unreal.MaterialExpressionFrac, -250, -450)
    MEL.connect_material_expressions(a4, "", rnd, "")

    lit_th = const(mat, 0.62, -250, -600)
    lit = expr(mat, unreal.MaterialExpressionStep, -100, -500)
    MEL.connect_material_expressions(lit_th, "", lit, "Y")
    MEL.connect_material_expressions(rnd, "", lit, "X")

    floor0 = const(mat, 0.55, -100, -300)
    span = const(mat, 0.70, -100, -200)
    glow0 = expr(mat, unreal.MaterialExpressionMultiply, 50, -300)
    MEL.connect_material_expressions(rnd, "", glow0, "A")
    MEL.connect_material_expressions(span, "", glow0, "B")
    glow = expr(mat, unreal.MaterialExpressionAdd, 200, -250)
    MEL.connect_material_expressions(floor0, "", glow, "A")
    MEL.connect_material_expressions(glow0, "", glow, "B")
    litmask = expr(mat, unreal.MaterialExpressionMultiply, 200, -450)
    MEL.connect_material_expressions(winmask, "", litmask, "A")
    MEL.connect_material_expressions(lit, "", litmask, "B")
    winlit = expr(mat, unreal.MaterialExpressionMultiply, 350, -100)
    MEL.connect_material_expressions(litmask, "", winlit, "A")
    MEL.connect_material_expressions(glow, "", winlit, "B")
    strength = const(mat, 2.2, 350, -300)
    emit = expr(mat, unreal.MaterialExpressionMultiply, 500, -200)
    MEL.connect_material_expressions(winlit, "", emit, "A")
    MEL.connect_material_expressions(strength, "", emit, "B")

    warm = expr(mat, unreal.MaterialExpressionConstant3Vector, 350, -500,
                constant=unreal.LinearColor(1.0, 0.72, 0.42, 1.0))
    emissive = expr(mat, unreal.MaterialExpressionMultiply, 650, -300)
    MEL.connect_material_expressions(warm, "", emissive, "A")
    MEL.connect_material_expressions(emit, "", emissive, "B")

    base = expr(mat, unreal.MaterialExpressionConstant3Vector, 350, 150,
                constant=unreal.LinearColor(0.020, 0.024, 0.032, 1.0))
    rough = const(mat, 0.62, 350, 350)
    metal = const(mat, 0.15, 350, 450)

    MEL.connect_material_property(emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat)
    print("BUILT", mat.get_path_name())
    return mat


if __name__ == "__main__":
    build()

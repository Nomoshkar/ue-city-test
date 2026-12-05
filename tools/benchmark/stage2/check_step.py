import unreal

MEL = unreal.MaterialEditingLibrary
print("OneMinus", hasattr(unreal, "MaterialExpressionOneMinus"))
print("Step inputs", [str(n) for n in MEL.get_material_expression_input_names(
    unreal.MaterialExpressionStep())] if hasattr(MEL, "get_material_expression_input_names") else "n/a")
print("If inputs", [str(n) for n in MEL.get_material_expression_input_names(
    unreal.MaterialExpressionIf())] if hasattr(MEL, "get_material_expression_input_names") else "n/a")
print("Step props", [p for p in dir(unreal.MaterialExpressionStep) if not p.startswith("_")][:60])

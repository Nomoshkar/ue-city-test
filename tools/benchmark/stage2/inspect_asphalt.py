"""Inspect the benchmark asphalt material textures/parameters."""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
mat = EAL.load_asset("/Game/City/Benchmark/Materials/MI_Bench_Asphalt")
print("parent", mat.get_editor_property("parent").get_path_name())
print("textures", [str(t) for t in MEL.get_material_instance_texture_parameter_names(mat)])
for t in MEL.get_material_instance_texture_parameter_names(mat):
    v = MEL.get_material_instance_texture_parameter_value(mat, t)
    print("  tex", t, "=", v.get_path_name() if v else None)
print("vectors", [str(v) for v in MEL.get_material_instance_vector_parameter_names(mat)])
for v in MEL.get_material_instance_vector_parameter_names(mat):
    val = MEL.get_material_instance_vector_parameter_value(mat, v)
    print("  vec", v, "=", round(val.r, 2), round(val.g, 2), round(val.b, 2))
print("scalars", [str(s) for s in MEL.get_material_instance_scalar_parameter_names(mat)])

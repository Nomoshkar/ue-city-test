import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.bpgen as bg
importlib.reload(bg)


def run():
    opts = unreal.BlueprintAddVariableOptions()
    ct = opts.get_editor_property("container_type")
    info = "container_type=" + str(type(ct)) + " " + str(ct)
    bp = bg.create_bp("BP_TestMaterial", unreal.Actor)
    bg.add_component(bp, "Mesh", unreal.StaticMeshComponent)
    bg.add_var(bp, "TestMat", None, object_class=unreal.MaterialInterface)
    bg.add_var(bp, "Counter", "int")
    info += " | setmat_pins=" + str(bg.pins(bp, "Components|StaticMesh|SetMaterial"))
    code = '''
(event `EventBeginPlay`
  (`Components|StaticMesh|SetMaterial`
    :Target (`Variables|Default|GetMesh`)
    :MaterialIndex 0
    :Material (`Variables|Default|GetTestMat`))
  (`Variables|Default|SetCounter` 7))
'''
    try:
        bg.write_graph(bp, code)
        bg.compile_bp(bp)
        info += " | graph OK"
    except Exception as e:
        info += " | graph ERR " + repr(e)
    bg.save(bp)
    return info

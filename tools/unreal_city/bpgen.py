"""Blueprint creation and Graph-DSL helper for the city gameplay systems."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
from editor_toolset.toolsets import blueprint_dsl
importlib.reload(ue)

SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
EAS = ue.EAS


def create_bp(name, parent, folder=ue.BP_ROOT):
    path = folder + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", parent)
    bp = ue.AT.create_asset(name, folder, unreal.Blueprint, factory)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    return bp


def add_component(bp, name, comp_class):
    handles = SDS.k2_gather_subobject_data_for_blueprint(bp)
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", handles[0])
    params.set_editor_property("new_class", comp_class.static_class())
    params.set_editor_property("blueprint_context", bp)
    h, fail = SDS.add_new_subobject(params)
    SDS.rename_subobject(h, name)
    return h


def add_var(bp, name, type_name, object_class=None, container=None):
    opts = unreal.BlueprintAddVariableOptions()
    if container is not None:
        try:
            opts.set_editor_property("container_type", container)
        except Exception:
            pass
    if object_class is not None:
        unreal.BlueprintToolset.add_object_variable(bp, name, object_class, opts)
    else:
        unreal.BlueprintToolset.add_variable(bp, name, type_name, opts)


def _node_info(node):
    return unreal.BlueprintToolset.get_node_infos([node])[0]


def write_graph(bp, code, force=True):
    graph = unreal.BlueprintEditorLibrary.find_event_graph(bp)
    t = blueprint_dsl.Transpiler(
        graph,
        unreal.BlueprintToolset.create_node,
        unreal.BlueprintToolset.connect_pins,
        _node_info,
        unreal.BlueprintToolset.set_pin_value,
        lambda g: unreal.BlueprintToolset.find_nodes(g),
        delete_node_fn=unreal.BlueprintToolset.delete_node,
        find_node_types_fn=lambda f: unreal.BlueprintToolset.find_node_types(graph, f, None),
        add_comment_box_fn=lambda g, text, nodes=None, rect=None, padding=50:
            unreal.BlueprintToolset.add_comment_box(g, text, nodes, rect, padding),
        set_node_note_fn=unreal.BlueprintToolset.set_node_note,
        set_node_note_pinned_fn=unreal.BlueprintToolset.set_node_note_pinned,
        remove_comment_box_fn=unreal.BlueprintToolset.remove_comment_box,
    )
    t.transpile(code, '')
    return t


def compile_bp(bp):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    return bp


def cdo(bp):
    return unreal.get_default_object(bp.generated_class())


def set_cdo(bp, **props):
    obj = cdo(bp)
    for k, v in props.items():
        try:
            obj.set_editor_property(k, v)
        except Exception as exc:
            print("CDO set", k, "failed", exc)
    compile_bp(bp)


def find_types(bp, query):
    graph = unreal.BlueprintEditorLibrary.find_event_graph(bp)
    res = unreal.BlueprintToolset.find_node_types(graph, query, None)
    return [str(x) for x in list(res)] if res else []


def pins(bp, type_id):
    graph = unreal.BlueprintEditorLibrary.find_event_graph(bp)
    try:
        return unreal.BlueprintToolset.get_node_type_pins(graph, type_id)
    except Exception as exc:
        return "ERR " + repr(exc) + " | doc=" + str(unreal.BlueprintToolset.get_node_type_pins.__doc__)


def save(bp):
    compile_bp(bp)
    unreal.EditorAssetLibrary.save_asset(bp.get_path_name().split(".")[0])


import unreal

rt = unreal.EditorAssetLibrary.load_asset("/Game/City/Captures/RT_CityCapture")
print("RT", rt)
for prop in ("size_x", "size_y", "render_target_format", "clear_color", "filter"):
    try:
        print(prop, rt.get_editor_property(prop))
    except Exception as exc:
        print("ERR", prop, repr(exc))
rt.set_editor_property("size_x", 2560)
rt.set_editor_property("size_y", 1440)
print("AFTER", rt.get_editor_property("size_x"), rt.get_editor_property("size_y"))
unreal.EditorAssetLibrary.save_loaded_asset(rt)
print("SAVED")

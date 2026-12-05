import unreal

for maker in ("new_object",):
    try:
        rt = unreal.new_object(unreal.TextureRenderTarget2D)
        rt.set_editor_property("size_x", 2560)
        rt.set_editor_property("size_y", 1440)
        print("NEW", rt.get_editor_property("size_x"), rt.get_editor_property("size_y"))
    except Exception as exc:
        print("NEWERR", repr(exc))

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
try:
    rt = unreal.RenderingLibrary.create_render_target2d(world, 2560, 1440,
                                                        unreal.TextureRenderTargetFormat.RTF_RGBA8)
    print("CREATE", rt, rt.get_editor_property("size_x"), rt.get_editor_property("size_y"))
except Exception as exc:
    print("CREATEERR", repr(exc))

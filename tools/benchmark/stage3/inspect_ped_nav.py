import unreal
print("NAVCLASS", hasattr(unreal, "NavMeshBoundsVolume"), hasattr(unreal, "RecastNavMesh"))
print("RGEN", [n for n in dir(unreal) if "RuntimeGeneration" in n or "Navigation" in n][:40])
bp = unreal.EditorAssetLibrary.load_asset("/Game/City/Blueprints/BP_Pedestrian")
print("BP", bp)
if bp:
    try:
        cdo = unreal.get_default_object(bp.generated_class())
        print("CDO", cdo)
        print("MESH", cdo.get_editor_property("mesh"))
        print("AUTO", cdo.get_editor_property("auto_possess_ai"))
    except Exception as exc:
        print("ERR", repr(exc))

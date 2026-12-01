"""Player start, game mode, navigation bounds and a spawn-point plaque."""
import sys
import importlib
import unreal

sys.path.insert(0, r"F:\Projects\Git\ue-city-test\tools")
import unreal_city.ue_helpers as ue
importlib.reload(ue)
EAS = ue.EAS
LES = ue.LES

SPAWN = (-1400.0, -1100.0, 120.0)
SPAWN_YAW = 35.0


def setup_player_and_nav():
    for a in list(EAS.get_all_level_actors()):
        label = a.get_actor_label()
        if label.startswith("CITY_PlayerStart") or label.startswith("CITY_Nav"):
            EAS.destroy_actor(a)
    ps = EAS.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(*SPAWN),
                                    unreal.Rotator(pitch=0, yaw=SPAWN_YAW, roll=0))
    ps.set_actor_label("CITY_PlayerStart")
    ps.set_folder_path("City/Gameplay")

    nav = EAS.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 500),
                                     unreal.Rotator(0, 0, 0))
    nav.set_actor_label("CITY_NavBounds")
    nav.set_folder_path("City/Gameplay")
    nav.set_actor_scale3d(unreal.Vector(120.0, 95.0, 10.0))

    # The navigation system usually creates a RecastNavMesh with the bounds volume.
    recast = None
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.RecastNavMesh):
            recast = a
            break
    if recast is None:
        recast = EAS.spawn_actor_from_class(unreal.RecastNavMesh, unreal.Vector(0, 0, 0),
                                            unreal.Rotator(0, 0, 0))
        recast.set_actor_label("CITY_RecastNavMesh")
        recast.set_folder_path("City/Gameplay")
    try:
        recast.set_editor_property("bFixedTilePoolSize", True)
        recast.set_editor_property("tile_pool_size", 4096)
    except Exception:
        pass
    try:
        recast.set_editor_property("runtime_generation", unreal.RuntimeNavGenerationMethod.STATIC)
    except Exception:
        pass

    # World settings: use the template third-person game mode.
    gm_bp = unreal.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode")
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.WorldSettings) and gm_bp:
            try:
                a.set_editor_property("default_game_mode", gm_bp.generated_class())
            except Exception as exc:
                print("game mode override", exc)

    # Controls plaque at spawn, facing the player.
    try:
        plaque = EAS.spawn_actor_from_class(unreal.TextRenderActor,
                                            unreal.Vector(SPAWN[0] + 260, SPAWN[1] - 30, 260),
                                            unreal.Rotator(pitch=0, yaw=-90, roll=0))
        plaque.set_actor_label("CITY_Sign_Controls")
        plaque.set_folder_path("City/Signs")
        comp = plaque.text_render
        comp.set_editor_property("text", "CITY SANDBOX\nWASD  MOVE\nSHIFT  SPRINT\nSPACE  JUMP\nMOUSE  LOOK")
        comp.set_editor_property("world_size", 28.0)
        comp.set_editor_property("text_render_color", unreal.Color(255, 235, 190, 255))
        comp.set_editor_property("horizontal_alignment", unreal.HorizontalTextAligment.EHTA_LEFT)
    except Exception as exc:
        print("plaque", exc)

    ue.save_level()
    # Build navigation after saving the volume.
    try:
        unreal.SystemLibrary.execute_console_command(None, "RebuildNavigation")
    except Exception as exc:
        print("nav build", exc)
    return "player and nav setup"


if __name__ == "__main__":
    print(setup_player_and_nav())

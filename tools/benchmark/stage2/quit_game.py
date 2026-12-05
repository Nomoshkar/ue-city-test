import unreal
try:
    unreal.SystemLibrary.quit_game()
    print("QUIT_GAME")
except Exception as exc:
    print("ERR", repr(exc))

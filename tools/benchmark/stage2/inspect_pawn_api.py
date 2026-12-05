import unreal
world = unreal.load_asset("/Game/City/Stage2/Levels/Lvl_DowntownBlock_Stage2")
pawn = unreal.GameplayStatics.get_player_pawn(world,0)
print("PAWN", pawn)
for n in dir(pawn):
    if any(k in n.lower() for k in ("movement","jump","velocity","fall")):
        print("P", n)
try:
    print("CM", pawn.character_movement)
except Exception as exc:
    print("CMERR", repr(exc))

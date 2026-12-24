"""Vale's families are not borrowed for strangers (the author, 24 December 2026: "important npcs we can't use. You're using Garet's sister here")."""
from pathlib import Path
SCENES=Path(__file__).resolve().parents[2]/'games/tbs/src/scene'
HOME=('vale','sol_sanctum','cottage_rooms_a')
PEOPLE=('SPRITE_WOMAN_WITH_ORANGE_PONYTAIL','SPRITE_MAN_IN_TEAL_SHIRT','SPRITE_MAN_IN_GREEN_SHIRT','SPRITE_WOMAN_IN_GREEN_HEADSCARF','SPRITE_WOMAN_WITH_PINK_HAIR')


def test_vale_people_stay_in_vale():
    out=[(p.name,s) for p in SCENES.iterdir() if p.is_file() and not p.name.startswith(HOME) for s in PEOPLE if s in p.read_text(errors='ignore')]
    assert out==[]

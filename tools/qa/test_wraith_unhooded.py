"""The end of the Wraith's fight: her hood falls, she turns from Ivan and says her last word, with no portrait."""
import re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; G = R/'games/tbs'; S = (G/'src/scene/umbral_rift.c').read_text(); PO = (G/'text/en.po').read_text()
def test_only_after_the_fight_is_won():
    w = S[S.index('static s32 UmbralRift_KarisVictoryReturn(void) {'):]; w = w[:w.index('\n}')]; assert '||' not in w and 'sequenceResult == 1' in w and 'FLAG_DARK_RIFT_KARIS_FOUGHT' in w
def test_her_words_are_as_written_and_in_order():
    b = S[S.index('static void UmbralRift_KarisAftermath(void) {'):]; b = b[:b.index('\n}')]
    assert re.findall(r'MsgDarkRiftKaris0(04|15|16)', b) == ['04', '15', '16'] and re.search(r'msgid "11188"\nmsgstr "Dad\.\.\.\{end_wait\}"', PO)
    assert b.index('Karis015') < b.index('UNHOODED_HOOD_FALLS') < b.index('UNHOODED_EYES_SHUT') < b.index('Karis016') < b.index('FlickerOut(ACTOR_RITUAL_UNHOODED') < b.index('SetFar(FLAG' if 'SetFar(FLAG' in b else 'GameFlag_Set(FLAG_DARK_RIFT_KARIS_BEATEN)')
    assert 'Karis016, ACTOR_RITUAL_UNHOODED' in b and b.rindex('Actor_SetPosition(ACTOR_IVAN, 0, 0)') > b.index('Karis021')
def test_no_mugshot():
    """The author, 23 December: her last word is shown without a portrait."""
    assert 'WRAITH_UNHOODED' not in (G/'src/window/window/messages.c').read_text() and not (G/'src/graphics/ui/icons/icon_74.png').exists()
    from PIL import Image
    assert Image.open(G/'src/graphics/sprite/spr_596.png').size == (32, 32*33)

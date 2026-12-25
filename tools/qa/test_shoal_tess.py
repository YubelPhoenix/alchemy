"""The lamp woman's hut: Lethe as Tess, the family who hid her, and Pim's doll (the author, 25 December 2026; docs/nereth-places-and-story.md)."""
import re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; t = lambda p: (R/'games/tbs'/p).read_text(); S = t('src/scene/shoal_tess.inc'); Z = t('src/scene/zealandia.c'); PO = t('text/en.po')
said = lambda k: re.sub(r'"\n"|\\n', ' ', re.search(rf'msgctxt "{k}"\nmsgid "\d+"\nmsgstr ((?:"[^\n]*"\n?)+)', PO)[1]).strip('" \n').replace('{end_wait}', '').strip()

def test_nobody_says_who_she_is():
    """not before Namaris: neither her name nor whose soldiers they are"""
    mine = [said(k) for k in re.findall(r'msgctxt "(Msg(?:Tess|Taken)\w+)"', PO)]; assert len(mine) == 33
    assert not any(re.search(r'Lethe|Vaelen|Achlys|Nemesis|Azuki', m) for m in mine)

def test_the_family_is_only_taken_later():
    """after the Lamp Moth, on coming in from the road, once she has been met, and never while Sarah is at the market"""
    i = S.index('static void Shoal_TessInitialize'); rule = S[i:S.index('GameFlag_Set(FLAG_SHOAL_TAKEN)', i)]
    assert all(w in rule for w in ('entrance == 1', 'FLAG_SHOAL_TESS_MET', 'FLAG_TRENCH_MOTH_WON', '!sarahIsHere')) and S.count('GameFlag_Set(FLAG_SHOAL_TAKEN)') == 1

def test_ivan_only_owns_up_to_what_he_heard():
    assert 'GameFlag_Get(FLAG_SHOAL_TESS_READ) ? MsgTakenIvanHeard : MsgTakenIvanNot' in S and 'GameFlag_Get(FLAG_SHOAL_TESS_ASKED) ? MsgTakenIsaac : MsgTakenIsaacNot' in S

def test_the_seller_and_the_cart_man_stay():
    assert 'PutAway(SHOAL_WOMAN)' in S and 'PutAway(SHOAL_BOY)' in S and 'PutAway(SHOAL_CART_MAN)' not in S and 'IF_FLAG_SET(FLAG_SHOAL_TAKEN_SEEN), MSGNO(MsgTakenCartLamps)' in Z

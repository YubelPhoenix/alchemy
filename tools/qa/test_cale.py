"""Cale is found in Lalivero, and goes home once; what he and Sarah say fits what each can know."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src'
LALI, BLEAK, LOWER, PO = (S/'scene/lalivero_interiors.c').read_text(), (S/'scene/bleakwatch.inc').read_text(), (S/'scene/lower_world.c').read_text(), (ROOT/'games/tbs/text/en.po').read_text()
fn = lambda t, name: t[t.index(f'static void {name}(void) {{'):].split('\n}\n')[0]
def text(m): return re.sub(r'\{\w+\}|\\n|"|\s+', ' ', re.search(rf'msgctxt "{m}"\nmsgid "\d+"\nmsgstr (.*?)\n(?:\n|$)', PO+'\n', re.S)[1])

def test_he_is_known_only_after_bleakwatch_has_been_told():
    f = fn(LALI, 'LaliveroInteriors_TalkToCale')
    assert f.index('!GameFlag_Get(FLAG_BLEAK_TOLD)') < f.index('MsgCaleIsaacAsk') < f.index('GameFlag_Set(FLAG_CALE_FOUND)')
    assert 'Wen' not in text('MsgCaleWaits') and 'Bleakwatch' not in text('MsgCaleWaits')

def test_sarah_is_there_only_when_she_brought_the_scholar_down():
    init = LALI[LALI.index('s32 Scene_Initialize(void)'):]
    assert '!GameFlag_Get(FLAG_TOWER_SARAH_MET))\n      Actor_SetPosition(ACTOR_SANCTUM_SARAH' in init
    assert all('SARAH_SAYS(ACTOR_SANCTUM_SARAH, '+m in LALI for m in ('MsgCaleSarahAnyone', 'MsgCaleSarahSomebody', 'MsgCaleSarahGoes'))
    assert not re.search(r'sister|daughter|niece', ' '.join(text(m) for m in set(re.findall(r'MsgCaleSarah\w+|MsgSarahFound\w+|MsgSarahWaits', LALI))))      # what Sheba is to her stays unsaid

def test_he_comes_home_once():
    assert 'if (GameFlag_Get(FLAG_CALE_FOUND) && GameFlag_Get(FLAG_BLEAK_TOLD) && gSaveBlock.entrance == 3) Task_Add(Bleak_HomeTask' in BLEAK
    assert 'if (BLEAK_ROOMS_ARE_HERE) Bleak_RoomsInitialize();' in LOWER and 'GameFlag_Set(FLAG_CALE_HOME)' in fn(BLEAK, 'Bleak_CaleHome')
    for m in ('MsgAfterMindMaud', 'MsgAfterMindWen'): assert BLEAK.index(m.replace('MsgAfter', 'MsgHomeAfter')) < BLEAK.index(m)             # the first line that applies is the one said

def test_everybody_walks_on_open_floor():
    g = [[int(c.split(':')[1], 16) for c in r.split()] for r in (S/'map/fab_bleakwatch_rooms/map.txt').read_text().split('\n')[1:] if r]
    walks = re.findall(r'Actor_WalkTo\((\w+), (\d+), (\d+)\)', fn(BLEAK, 'Bleak_CaleHome')); at = {'BLEAK_WEN': (424, 104), 'BLEAK_MAUD': (392, 74), 'BLEAK_CALE': (344, 166), 'ACTOR_PARTY_LEADER': (336, 146)}
    for who, x, z in walks:
        x, z = int(x), int(z); a, b = at[who]
        for k in range(21): assert g[int(b+(z-b)*k/20)//16][int(a+(x-a)*k/20)//16] < 40, (who, x, z)
        at[who] = (x, z)

def test_all_the_words_are_there():
    for m in set(re.findall(r'Msg(?:Cale|Home|Sarah(?:Waits|Found)|HealerCale)\w*', LALI+BLEAK)): assert f'msgctxt "{m}"' in PO, m

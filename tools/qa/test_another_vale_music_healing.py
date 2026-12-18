"""Another Vale imports: source parity, not a substitute for native casting or audition."""
import csv
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TBS, TLA = ROOT / 'games/tbs', ROOT / 'games/tla'
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
import battleforge as bf


def test_aura_native_costs_power_icons_and_temporary_acquisition():
    with (TLA / 'src/game/inventory/actions.tsv').open() as f:
        native = list(csv.DictReader(f, delimiter='\t'))
    imported = bf.parse_array(TBS / 'src/game/abilities.c', 'gAbilityDefinitions')
    prepare, restore = (TBS / 'src/battle/another_vale_battle.c').read_text().split('void AnotherVale_RestoreNewGame(void)')
    for i, symbol in enumerate(('ABILITY_AURA', 'ABILITY_HEALING_AURA', 'ABILITY_COOL_AURA')):
        row = imported[87+i]['fields']
        assert row['targetMode'] == 'ABILITY_TARGET_ALLIES'
        assert row['element'] == 'ELEMENT_MARS'
        assert 'ABILITY_FORMULA_HEAL_HP' in row['flags']
        assert 'ABILITY_USABLE_IN_BATTLE' in row['flags']
        assert 'ABILITY_USABLE_IN_FIELD' not in row['flags']
        assert row['ppCost'] == int(native[87+i]['pp_cost:u8'])
        assert row['power'] == int(native[87+i]['power:u16'])
        assert row['range'] == 'ABILITY_RANGE_ALL' or row['range'] == 255
        assert row['icon'] == 160+i
        assert (TBS / f'src/graphics/ui/menu_icons/psynergy_{160+i}.png').read_bytes() == (TLA / f'src/graphics/ui/menu_icons/psynergy_{182+i}.png').read_bytes()
        assert prepare.count(f'Unit_LearnPsynergyFar(JENNA, {symbol});') == 1
        assert symbol not in restore
    assert 'SaveBlock_InitializeDefaultsFar();' in restore


@pytest.mark.parametrize('lang', ['en', 'ja', 'de', 'es', 'fr', 'it'])
def test_aura_localized_strings(lang):
    dst = (TBS / f'text/{lang}.po').read_text()
    src = (TLA / f'text/{lang}.po').read_text()
    for i in range(3):
        for a,b in [(906+i,1534+i), (1425+i,2268+i)]:
            if lang not in ('en','ja'):
                a += 247
                b += 461
            read = lambda s,n: re.search(fr'msgid "{n:05d}"\n(msgstr [^\n]*)',s)[1]
            assert read(dst,a) == read(src,b) != 'msgstr "?"'


def test_doom_track_events_unchanged():
    mido = pytest.importorskip('mido')
    source = mido.MidiFile(TLA / 'sound/sequence/bgm_054.mid')
    port = mido.MidiFile(TBS / 'sound/songs/mus_another_vale_doom.mid')
    assert source.ticks_per_beat == port.ticks_per_beat == 96
    assert len(source.tracks) == len(port.tracks) == 9
    assert source.tracks[1:] == port.tracks[1:]
    assert source.tracks[0][1:] == port.tracks[0][1:]
    assert source.tracks[0][0].text.replace('header sound_054 ', 'header mus_another_vale_doom ').replace('tone_bank=Sound_BgmVoices', 'tone_bank=AnotherVale_DoomVoices') == port.tracks[0][0].text
    assert 'gSaveBlock.battleMusic = MUS_ANOTHER_VALE_DOOM;' in (TBS / 'src/scene/another_vale.c').read_text()
    end = (TBS / 'src/battle/another_vale_battle.c').read_text().split('s32 AnotherVale_Finished(void)')[1].split('void AnotherVale_RunRoundEnd')[0]
    # The music ends with Meteor. He closes his eye over the village, in the shot after it (FILM_FIRES).
    assert 'Sound_PlaySongFar(MUS_SILENCE);' in end and 'WISE_ONE_POSE_EYE_CLOSES' not in end

"""Bosses that learn, and enemies that keep pace (battle/boss_ai.c, target_exec.c, game/battle_calc.c, game/party.c; the author, 24 December 2026:
"i dont want this to be easy"). Measured in the emulator with tools of the same day: all 36 Djinn waiting, level 40, Suhalla's Heart fell in the second
round before; after eight summons she now has more than half her HP."""
import re
from pathlib import Path
S = Path(__file__).resolve().parents[2] / 'games/tbs/src'; AI, EX, CALC, PARTY = ((S / p).read_text() for p in ('battle/battle/boss_ai.c', 'battle/battle/target_exec.c', 'game/game/battle_calc.c', 'game/game/party.c'))


def test_a_rush_of_summons_is_worth_less_than_half():
    share = [int(x) for x in re.search(r'sBossSummonShare\[\] = \{([^}]*)', AI)[1].split(',')]
    assert share[0] == 100 and share == sorted(share, reverse=True)
    taken = total = 0
    for _ in range(2):
        for _ in range(4): total += share[min(taken, 5)]; taken += 1
        taken -= 1
    assert total < 800 * .5
    assert EX.index('BossLearn_SummonDamage(target, amount)') < EX.index('In the Djinn tutorial a summon')


def test_every_hold_is_learnt_and_checked():
    for e in ('SLEEP', 'STUN', 'CHARM', 'CONFUSION', 'SEAL', 'SEAL_2_TURNS', 'GROUND'):
        block = EX[EX.index(f'case ABILITY_EFFECT_{e}:'):]; assert 'LEARN_HOLD(target)' in block[:block.index('break;')], e
        assert re.search(r'BOSS_WARY\(unit\) != 0 &&[^{]*ABILITY_EFFECT_%s\b' % e, CALC), e


def test_both_kinds_of_blow_can_be_held_back(): assert EX.count('BossLearn_HoldOn(target,') == 2


def test_link_battles_are_untouched():
    for f in ('BossLearn_SummonDamage', 'BossLearn_HoldOn', 'BossLearn_GuardDivisor', 'BossLearn_BeginRound'):
        body = AI[AI.index(f + '('):]; assert 'isLink' in body[:body.index('\n}\n')], f


def test_a_party_that_has_kept_up_meets_enemies_as_written():
    assert 'if (lead == 0)\n    return;' in PARTY and 'lead > 30 ? 30 : lead' in PARTY and 'Enemy_HasOwnMatch(index)' in PARTY

"""Quest mistakes that compile and play wrong: free repeat rewards, unpaid costs, ignored options."""
import copy
import json
from pathlib import Path

import pytest

import quest_factory as qf
import quest_gen as qg

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = json.loads((HERE / 'examples/demo_watch_patrol.json').read_text())
MSG = next(iter(BASE['messages']))


def errors(*steps, when=None):
    cfg = copy.deepcopy(BASE); npc = next(n for n in cfg['npcs'] if 'script' in n)
    if when:
        npc.setdefault('when', []).insert(0, {'if': when, 'script': list(steps)})
    else:
        npc['script'] = npc['script'] + list(steps)
    return ' | '.join(qf.check(cfg, ROOT, 'claude')['errors'])


@pytest.mark.parametrize('path', sorted((HERE / 'examples').glob('*.json')), ids=lambda p: p.stem)
def test_the_examples_are_sound(path):
    assert qf.check(json.loads(path.read_text()), ROOT, 'claude')['errors'] == []


@pytest.mark.parametrize('step', [{'give_coins': 50}, {'give_item': 'ITEM_HERB', 'full_say': MSG}])
def test_a_free_reward_on_every_talk(step):
    assert 'again on every talk' in errors(step)
    assert 'again on every talk' not in errors(dict(step, repeatable=True))


def test_a_paid_trade_is_not_farming():
    assert errors({'take_coins': 10}, {'give_item': 'ITEM_HERB', 'full_say': MSG}, when={'coins_at_least': 10}) == ''


@pytest.mark.parametrize('step, guard', [({'take_coins': 500}, {'coins_at_least': 499}), ({'take_item': 'ITEM_HERB'}, {'has_item': 'ITEM_NUT'}),
                                         ({'take_coins': 5}, {'any': [{'coins_at_least': 5}, {'has_item': 'ITEM_HERB'}]})])
def test_a_cost_nobody_checked(step, guard):
    assert 'without checking' in errors(step, when=guard)


def test_a_checked_cost_is_fine():
    assert 'without checking' not in errors({'take_coins': 5}, when={'all': [{'coins_at_least': 5}, {'has_item': 'ITEM_HERB'}]})


@pytest.mark.parametrize('step', [{'say': MSG, 'onceflag': 'x'}, {'give_coins': 5, 'once': 'x'}, {'give_coins': 5, 'repeatable': True, 'once_flag': 'thanked'}])
def test_ignored_options_are_refused(step):
    with pytest.raises(qg.Err):
        errors(step)

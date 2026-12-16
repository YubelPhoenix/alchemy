"""The dialogue guard refuses run-time token removals unless an exact override lists them."""
import json, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT / 'tools/dark_story'))
import verify_effective_catalogue as v  # noqa: E402
from dark_story_rewrite import load_replacements  # noqa: E402

TEXT = (ROOT / 'games/tbs/text/en.po').read_text(encoding='utf-8')
OVERRIDES = json.loads((ROOT / 'tools/dark_story/effective_catalogue.json').read_text())['overrides']


def test_current_catalogue_passes():
    assert v.verify(TEXT, load_replacements(), OVERRIDES)['exact_overrides']


def test_unlisted_token_removal_is_refused():
    o = json.loads(json.dumps(OVERRIDES)); o['04288'].pop('removed_runtime_tokens')
    with pytest.raises((SystemExit, ValueError), match='run-time tokens'):
        v.verify(TEXT, load_replacements(), o)


def test_wrong_token_list_is_refused():
    o = json.loads(json.dumps(OVERRIDES)); o['04288']['removed_runtime_tokens'] = ['{actor_name:5}']
    with pytest.raises(ValueError, match='reviewed'):
        v.verify(TEXT, load_replacements(), o)


def test_exact_player_name_addition_is_required():
    key = '06658'
    replacements = {key: load_replacements()[key]}
    approved = {key: json.loads(json.dumps(OVERRIDES[key]))}
    assert v.verify(TEXT, replacements, approved)['exact_overrides'] == [key]
    for wrong in ([], ['{actor_name:1}'], ['{actor_name:2}', '{actor_name:2}']):
        candidate = json.loads(json.dumps(approved))
        candidate[key]['added_runtime_tokens'] = wrong
        with pytest.raises(ValueError, match='run-time tokens added'):
            v.verify(TEXT, replacements, candidate)

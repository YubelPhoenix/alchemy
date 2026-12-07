"""Verify three actual vanilla replacements without changing branch mechanics."""
import json
from pathlib import Path
import subprocess
import sys
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from dark_story_rewrite import decode_msgstr, validate


def entries(text):
    out = {}
    for block in re.split(r'\n\s*\n', text):
        match = re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$', block, re.M)
        if match:
            out[match[2]] = (match[1], decode_msgstr(block))
    return out


class TolbiCost(unittest.TestCase):
    def test_baseline_and_materialized_dialogue(self):
        baseline = entries(subprocess.check_output(['git', 'show', '09c1b067e4:games/tbs/text/en.po'], cwd=ROOT, text=True))
        current = entries((ROOT / 'games/tbs/text/en.po').read_text())
        manifest = json.loads((ROOT / 'docs/ashfall-pass457-vanilla-revisions.json').read_text())
        rows = {r['id']: r for r in manifest['replacements']}
        tsv = (ROOT / 'tools/dark_story/phase457_tolbi_cost_of_leisure.tsv').read_text()
        for line in tsv.splitlines():
            if not line or line.startswith('#'):
                continue
            key, ctx, new = line.split('\t')
            self.assertIn(key, ('03613', '08113', '08700'))
            self.assertEqual((ctx, new), current[key])
            self.assertEqual(baseline[key][0], ctx)
            self.assertEqual(baseline[key][1], rows[key]['original'])
            self.assertEqual(new, rows[key]['revised'].replace('\n', r'\n'))
            self.assertNotEqual(baseline[key], current[key])
            validate(key, baseline[key][1], new)
        self.assertEqual(sum(not l.startswith('#') and bool(l) for l in tsv.splitlines()), 3)

    def test_existing_trigger_priority(self):
        scene = (ROOT / 'games/tbs/src/scene/tolbi_games.c').read_text()
        needles = ['IF_FLAG_SET(FLAG_WEYARD_SARAH_LIST_VERIFIED), MSGNO(MsgWeyardTolbiDiceListMind)',
                   'FLAG_BABI_SAVED, MSGNO(MsgTolbiSpringILikePlayingLuckyDiceBut)',
                   'CONDITION_ALWAYS, MSGNO(MsgTolbiSpringTheresNoWayPoorSoldiersLike)']
        offsets = [scene.index(n) for n in needles]
        self.assertEqual(offsets, sorted(offsets))
        self.assertIn('TRIGGER_TALK, ACTOR_TOLBI_SPRING_DICE_PLAYER_OUT_OF_COINS, CONDITION_ALWAYS, MSGNO(MsgTolbiSpringIDontWantToStopPlaying)', scene)

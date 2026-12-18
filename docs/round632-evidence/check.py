"""Validate the captured native battle outcomes, not a substitute for replays."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
cases = {mode: json.loads((root / (mode + '.json')).read_text())
         for mode in ('meteor', 'psy', 'heal', 'defeat')}
assert len({r['rom_sha256'] for r in cases.values()}) == 1
assert len({r['bedroom_save_hash'] for r in cases.values()}) == 1
for mode, report in cases.items():
    assert report['ordinary_inputs'] and report['final_scene'] == [8, 20]
    assert report['flash_hash'] == hashlib.sha256(b'\xff' * 65536).hexdigest()
    trace = report['trace']
    assert all(t['shell'][2] >= 1 and t['spoils'] == [0, 0, 0] for t in trace)
    if mode == 'defeat':
        assert len([e for e in report['events'] if e[1] == 'choose defend']) == 11
        assert all(t['shell'][2] == 1200 and not t['round_flags'] & 128 for t in trace)
        assert trace[-1]['jenna'][2] == 0
    else:
        assert trace[-1]['shell'][2] == 1 and trace[-1]['round_flags'] & 128
    print(mode, 'PASS', report['final_frame'])
assert any(t['shell'][2] == 628 and t['round_flags'] == 0 for t in cases['meteor']['trace'])
assert any(t['shell'][2] == 1176 and t['jenna'][3] == 122 for t in cases['psy']['trace'])
assert any(t['jenna'][2] == 253 and t['jenna'][3] == 119 for t in cases['heal']['trace'])
print('All four outcomes, shell integrity, blank flash, matching bedroom SaveBlock PASS')

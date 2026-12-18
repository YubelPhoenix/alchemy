import json
from pathlib import Path
from lighting_battle_transition_probe import active_diagnostics, miss_diagnostics

ROOT=Path(__file__).resolve().parents[3]

def test_historical_pair_does_not_show_refresh_at_miss():
    p=ROOT/'docs/round423-evidence'
    control=miss_diagnostics(json.loads((p/'off-intro-samples.json').read_text()),True)
    candidate=miss_diagnostics(json.loads((p/'on-intro-samples.json').read_text()))
    assert [r['offset'] for r in control]==[3]
    assert [r['offset'] for r in candidate]==[3,4]
    assert all(not r['refresh_due_at_observed_boundary'] and not r['grade_changed'] and not r['palette_changed'] for r in candidate)

def test_due_boundary_is_not_claim_of_completed_refresh():
    a=dict(engine=10,phase=15,resource=56,busy=0,brightness=65536,clock_grade=4,grade=4,bg='a')
    b=dict(a,phase=16,clock_grade=5)
    row,=miss_diagnostics([a,b])
    assert row['refresh_due_at_observed_boundary'] and not row['grade_changed'] and not row['palette_changed']
    assert not miss_diagnostics([a,dict(b,engine=11)])
    assert not miss_diagnostics([a,b],True)[0]['refresh_due_at_observed_boundary']


def test_active_trace_separates_clock_lag_from_ownership():
    first = dict(frame=100, engine=90, phase=1000, grade=2, clock_grade=2,
                 resource=56, busy=0, brightness=65536, source_matches_hardware=True)
    tinted = dict(first, frame=108, engine=97, phase=1008, clock_grade=5,
                  brightness=32768, source_matches_hardware=False)
    restored = dict(first, frame=116, engine=105, phase=1016, grade=5, clock_grade=6)
    result = active_diagnostics([first, tinted, restored])
    assert result['engine_frames'] == 15
    assert result['clock_ticks'] == result['emulated_frames'] == 16
    assert result['max_grade_delta'] == 3
    assert result['max_eligible_grade_delta'] == result['final_grade_delta'] == 1
    assert result['hardware_mismatch_samples'] == 1
    assert result['full_brightness_mismatch_samples'] == 0
    assert active_diagnostics([]) == {'samples': 0}


def test_original_timing_control_does_not_require_ashfall_clock_or_palette():
    from lighting_battle_transition_probe import timing_diagnostics

    rows = [dict(frame=100, engine=90, vblank=100),
            dict(frame=108, engine=97, vblank=108),
            dict(frame=116, engine=105, vblank=116)]
    assert timing_diagnostics(rows) == {
        'samples': 3, 'emulated_frames': 16, 'engine_frames': 15,
        'missed_engine_frames': 1, 'vblank_delta': 16, 'max_sample_gap': 8,
    }
    assert timing_diagnostics([]) == {'samples': 0}


def test_task_roster_uses_native_layout_and_preserves_order():
    import struct
    import pytest
    from lighting_battle_transition_probe import task_roster, TASK_COUNT

    raw = struct.pack('<IHBB', 0x8000001, 0xc81, 1, 0)
    raw += struct.pack('<IHBB', 0x8000021, 0x481, 0, 0)
    raw += bytes(8 * (TASK_COUNT - 2))
    rows = task_roster(raw, {0x8000000: 'frame_task', 0x8000020: 'vblank_task'})
    assert [row['name'] for row in rows] == ['frame_task', 'vblank_task']
    assert rows[0]['flags'] == 1 and rows[1]['priority'] == '0x481'
    with pytest.raises(ValueError):
        task_roster(raw[:-1], {})

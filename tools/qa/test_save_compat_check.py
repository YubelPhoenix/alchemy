import sys, subprocess, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import save_compat_check as sc
def run(old, new, monkey):
    sc.nm = lambda p, tool=None: old if p == 'o' else new
    sys.argv = ['x', 'o', 'n']; 
    try: sc.main()
    except SystemExit as e: return e.code
S = lambda **k: {f'SceneId_{n}': (v, 0) for n, v in k.items()}
def base(**k): d = S(**k); d.update(gSaveBlock=(0x2000100, 0x400), gActorSnapshot=(0x2000900, 0x300), gSaveBuffer=(0x2000000, 0x2000)); return d
def test_append_ok(): assert run(base(A=1, B=2), {**base(A=1, B=2, C=3)}, 1) == 0
def test_moved_scene_fails(): assert run(base(A=1, B=2), base(A=1, B=5), 1) == 1
def test_removed_scene_fails(): assert run(base(A=1, B=2), base(A=1), 1) == 1
def test_inserted_below_max_fails(): assert run(base(A=1, B=5), base(A=1, B=5, C=3), 1) == 1
def test_save_block_resize_fails():
    n = base(A=1); n['gSaveBlock'] = (0x2000100, 0x500); assert run(base(A=1), n, 1) == 1
def test_missing_scene_symbols_fail_closed(): assert run({'gSaveBlock': (1, 4)}, {'gSaveBlock': (1, 4)}, 1) == 1
def test_count_sentinel_ignored(): o = base(A=1); o['SceneId_Count'] = (5, 0); n = base(A=1); n['SceneId_Count'] = (9, 0); assert run(o, n, 1) == 0

import tempfile
def mk(body, asserts):
    t = Path(tempfile.mkdtemp()); inc = t / 'games/tbs/include'; inc.mkdir(parents=True)
    (inc / 'save_block.h').write_text(f'struct SaveBlock {{\n{body}\n}};\n{asserts}\n'); (inc / 'save.h').write_text('struct SaveWork { int slot; };\n'); (inc / 'actor.h').write_text('struct ActorSnapshot { int a; };\n'); return t
A0 = 'STATIC_ASSERT(offsetof(struct SaveBlock, flags) == 0x40);\nSTATIC_ASSERT(sizeof(struct SaveBlock) == 0x100);'
def cmp(o, n):
    e, i = [], []; sc.compare_structs(o, n, e, i); return e, i
def test_struct_same_ok(): assert cmp(mk('int a; int flags;', A0), mk('int a; int flags;', A0))[0] == []
def test_field_inserted_in_middle_fails(): assert cmp(mk('int a; int flags;', A0), mk('int a; int x; int flags;', A0))[0]
def test_assert_value_change_fails(): assert any('layout changed' in x for x in cmp(mk('int a;', A0), mk('int a;', A0.replace('0x40', '0x44')))[0])
def test_assert_removed_fails(): assert any('removed' in x for x in cmp(mk('int a;', A0), mk('int a;', 'STATIC_ASSERT(sizeof(struct SaveBlock) == 0x100);'))[0])
def test_field_appended_is_info(): e, i = cmp(mk('int a;', A0), mk('int a; int b;', A0)); assert e == [] and any('appended' in x for x in i)
def test_wrong_tree_fails_closed(): assert cmp(mk('int a;', ''), mk('int a;', ''))[0]

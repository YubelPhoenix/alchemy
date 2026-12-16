"""Regression cases for the four required scene table getters."""
from scene_null_table_lint import lint

def check(tmp_path, body, helper=''):
    root = tmp_path / 'src' / 'scene'
    root.mkdir(parents=True)
    (root / 'fixture.c').write_text(helper + '\n' + body)
    return lint(tmp_path)

def test_all_four_null_errors(tmp_path):
    result = check(tmp_path, '\n'.join(
        'const void *' + name + '(void) { return NULL; }' for name in
        ('Scene_GetEntrances', 'Scene_GetExits', 'Scene_GetActorTemplates', 'Scene_GetTriggers')))
    assert len(result['errors']) == 4

def test_same_file_helper(tmp_path):
    result = check(tmp_path, 'const void *Scene_GetEntrances(void) { return helper(); }',
                   'static const void *helper(void) { return NULL; }')
    assert any('returns helper()' in error for error in result['errors'])

def test_unrelated_guard_not_exemption(tmp_path):
    result = check(tmp_path, 'const void *Scene_GetExits(void) { if (!other) return table; return helper(); }',
                   'static const void *helper(void) { return NULL; }')
    assert any('returns helper()' in error for error in result['errors'])

def test_null_true_arm(tmp_path):
    result = check(tmp_path, 'const void *Scene_GetEntrances(void) { return flag ? NULL : table; }')
    assert result['errors']

def test_guarded_value(tmp_path):
    result = check(tmp_path, 'const void *Scene_GetEntrances(void) { const void *p = helper(); return p ? p : table; }',
                   'static const void *helper(void) { return NULL; }')
    assert not result['errors']

def test_optional_exit_regions(tmp_path):
    result = check(tmp_path, 'const void *Scene_GetExitRegions(void) { return NULL; }')
    assert not result['errors']

def test_complete_entrance_and_exit_sentinel(tmp_path):
    result = check(tmp_path, '''
static const struct SceneEntrance arrival[] = {
    { 1, CONDITION_ALWAYS, 152, 0, 328, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 exits[] = { SCENE_EXITS_END };
const struct SceneEntrance *Scene_GetEntrances(void) { return arrival; }
const u32 *Scene_GetExits(void) { return exits; }
''')
    assert not result['errors']

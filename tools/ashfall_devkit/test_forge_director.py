"""Read-only orchestration contract and negative evidence regressions."""
import hashlib

import pytest

import forge_director as director


def check(key, deps=(), kind='battle', **fields):
    return dict(id=key, depends_on=list(deps), check=dict(kind=kind, **fields))


def gate(key, kind, deps=()):
    return dict(id=key, depends_on=list(deps), gate=kind)


def plan(*stages):
    return dict(schema=1, name='fixture', stages=list(stages))


@pytest.fixture
def clean(monkeypatch):
    identity = dict(head='fixture', games_tree='game', frozen_games_tree='game', dirty_paths=[])
    monkeypatch.setattr(director, 'source_identity', lambda: dict(identity))
    return identity


@pytest.mark.parametrize('bad', [plan(), plan(check('a'), check('a')), plan(check('a', ['missing'])),
                                  plan(check('a', ['b']), check('b', ['a'])),
                                  plan(check('../bad')), plan(check('a', command='arbitrary')),
                                  plan(check('a', kind='map')), plan(gate('a', 'unknown')),
                                  plan(check('a'), gate('native', 'native')),
                                  plan(gate('native', 'native'), gate('visual', 'visual')),
                                  plan(gate('visual', 'visual'), gate('author', 'author')),
                                  plan(gate('a', 'native'), gate('b', 'native'))])
def test_invalid_workflows(bad):
    with pytest.raises(ValueError):
        director.validate(bad)


def test_dependency_order_and_blocked_descendants(clean, monkeypatch):
    calls = []
    def run(c, *args):
        calls.append(c['id'])
        return dict(status='failed' if c['id'] == 'bad' else 'static_pass', inputs={})
    monkeypatch.setattr(director.review, 'check_one', run)
    r = director.execute(plan(check('downstream', ['bad']), check('bad'), check('independent'),
                              gate('native', 'native', ['downstream', 'independent'])))
    assert calls == ['bad', 'independent']
    assert [s['status'] for s in r['stages']] == ['failed', 'static_pass', 'blocked', 'blocked']
    assert r['pipeline_status'] == 'failed' and r['native_status'] == 'unverified'


def test_clean_incomplete_pipeline_never_accepted(clean, monkeypatch):
    monkeypatch.setattr(director.review, 'check_one', lambda *args: dict(status='static_pass', inputs={}))
    checks = [check(k, kind=k, **{f: 'placeholder' for f in director.review.FIELDS[k]})
              for k in sorted(director.review.KINDS)]
    r = director.execute(plan(*checks, gate('editor', 'editor_registration', ['map']),
                              gate('native', 'native', [*sorted(director.review.KINDS), 'editor']),
                              gate('visual', 'visual', ['native']), gate('author', 'author', ['visual'])))
    assert r['static_status'] == 'static_pass' and r['pipeline_status'] == 'unverified'
    assert not r['missing_gates'] and not r['missing_static_kinds']
    assert r['stages'][-4]['status'] == 'unverified'
    assert all(x['status'] == 'blocked' for x in r['stages'][-3:])
    assert r['author_acceptance'] == 'not_evaluated'


@pytest.mark.parametrize('changed', [dict(dirty_paths=[' M tools/a']), dict(games_tree='different')])
def test_freeze_preflight_blocks_all(clean, monkeypatch, changed):
    clean.update(changed)
    monkeypatch.setattr(director.review, 'check_one', lambda *args: pytest.fail('must not execute'))
    r = director.execute(plan(check('x')))
    assert r['pipeline_status'] == 'failed' and r['stages'][0]['status'] == 'blocked'


def test_changed_input_blocks_later_stage(clean, tmp_path, monkeypatch):
    p = tmp_path / 'fixture'; p.write_bytes(b'old')
    old = hashlib.sha256(b'old').hexdigest()
    calls = []
    def run(c, *args):
        calls.append(c['id'])
        if c['id'] == 'second':
            p.write_bytes(b'new')
        return dict(status='static_pass', inputs={str(p): old})
    monkeypatch.setattr(director.review, 'check_one', run)
    r = director.execute(plan(check('first'), check('second', ['first']), check('third', ['second'])))
    assert calls == ['first', 'second'] and r['changed_inputs'] == [str(p)]
    assert r['stages'][1]['status'] == 'unverified' and r['stages'][2]['status'] == 'blocked'
    assert r['pipeline_status'] == 'unverified'


def test_changed_source_blocks_descendants(clean, monkeypatch):
    def run(*args):
        clean['head'] = 'another'
        return dict(status='static_pass', inputs={})
    monkeypatch.setattr(director.review, 'check_one', run)
    r = director.execute(plan(check('x'), check('y', ['x'])))
    assert r['source_changed'] and r['stages'][0]['status'] == 'unverified'
    assert r['stages'][1]['status'] == 'blocked'


def test_unverified_adapter_blocks_dependents(clean, monkeypatch):
    monkeypatch.setattr(director.review, 'check_one', lambda *args: dict(status='unverified', inputs={}))
    r = director.execute(plan(check('x'), check('y', ['x'])))
    assert [s['status'] for s in r['stages']] == ['unverified', 'blocked']


def test_forged_receipt_not_accepted(clean, monkeypatch):
    monkeypatch.setattr(director.review, 'check_one', lambda *args: dict(status='native_pass', inputs={}))
    r = director.execute(plan(check('x')))
    assert r['stages'][0]['status'] == 'unverified'


def test_adapter_exception_is_incomplete_not_pass(clean, monkeypatch):
    def run(*args):
        raise OSError('missing tool dependency')
    monkeypatch.setattr(director.review, 'check_one', run)
    r = director.execute(plan(check('x'), check('y', ['x'])))
    assert [s['status'] for s in r['stages']] == ['unverified', 'blocked']
    assert 'missing tool dependency' in r['stages'][0]['evidence']['reason']


def test_malformed_adapter_hashes_are_not_pass(clean, monkeypatch):
    monkeypatch.setattr(director.review, 'check_one', lambda *args: dict(status='static_pass', inputs={'x':'not a hash'}))
    r = director.execute(plan(check('x')))
    assert r['stages'][0]['status'] == 'unverified'


def test_full_sdk_profile_requires_new_adapters(clean, monkeypatch):
    monkeypatch.setattr(director.review, 'check_one', lambda *args: dict(status='static_pass', inputs={}))
    checks = [check(k, kind=k, **{f:'placeholder' for f in director.review.FIELDS[k]})
              for k in sorted(director.review.KINDS)]
    p=plan(*checks, gate('editor','editor_registration',['map']),
           gate('native','native',[*sorted(director.review.KINDS),'editor']),
           gate('visual','visual',['native']),gate('author','author',['visual']))
    p['profile']='full_sdk'; r=director.execute(p)
    assert r['missing_static_kinds']==sorted(director.review.OPTIONAL_KINDS)
    assert r['static_status']=='unverified' and r['stages'][-4]['status']=='blocked'
    assert r['stages'][-4]['reason']=='full SDK coverage incomplete'


def test_full_sdk_all_adapters_still_not_native(clean,monkeypatch):
    monkeypatch.setattr(director.review,'check_one',lambda *args:dict(status='static_pass',inputs={}))
    kinds=sorted(director.review.KINDS | director.review.OPTIONAL_KINDS)
    p=plan(*[check(k,kind=k,**{f:'placeholder' for f in director.review.FIELDS[k]}) for k in kinds]); p['profile']='full_sdk'
    r=director.execute(p); assert not r['missing_static_kinds'] and r['static_status']=='static_pass'
    assert r['missing_gates'] and r['pipeline_status']=='unverified'


def test_invalid_profile():
    p=plan(check('x')); p['profile']='anything';
    with pytest.raises(ValueError): director.validate(p)


def test_released_policy_allows_clean_changed_game_tree(clean, monkeypatch):
    clean.update(games_tree='new-content', content_policy={'mode': 'local_content_development', 'policy_sha256': 'a'*64})
    monkeypatch.setattr(director.review, 'check_one', lambda *args: dict(status='static_pass', inputs={}))
    r = director.execute(plan(check('x')))
    assert r['stages'][0]['status'] == 'static_pass' and not r['preflight_problems']
    assert r['native_status'] == 'unverified' and r['author_acceptance'] == 'not_evaluated'


def test_released_policy_still_blocks_dirty_source(clean, monkeypatch):
    clean.update(games_tree='new-content', dirty_paths=[' M games/map'], content_policy={'mode':'local_content_development','policy_sha256':'a'*64})
    monkeypatch.setattr(director.review, 'check_one', lambda *args: pytest.fail('must not execute'))
    r = director.execute(plan(check('x')))
    assert r['stages'][0]['status'] == 'blocked'


def test_content_policy_missing_or_malformed(tmp_path):
    assert director.content_policy(tmp_path)['mode'] == 'hold'
    p = tmp_path / director.CONTENT_POLICY
    p.parent.mkdir(parents=True)
    p.write_text('{"mode":"local_content_development"}')
    with pytest.raises(ValueError, match='invalid committed'):
        director.content_policy(tmp_path)

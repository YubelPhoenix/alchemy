"""Simulated storage cases for artifact_budget.py: no network, no GitHub."""
import io
import json
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import artifact_budget as ab  # noqa: E402

MB = ab.MB
SHA = '0123456789abcdef0123456789abcdef01234567'


def art(i, name, mb, run, hour):
    return dict(id=i, name=name, size_in_bytes=int(mb * MB), created_at=f'2026-12-06T{hour:02d}:00:00Z',
                expired=False, workflow_run=dict(id=run))


class FakeApi:
    def __init__(self, items, conclusions=None, active=(), fail_delete=()):
        self.items, self.conc, self.active = list(items), conclusions or {}, list(active)
        self.fail_delete, self.deleted = set(fail_delete), []

    def artifacts(self):
        return list(self.items)

    def active_runs(self):
        return [dict(id=r) for r in self.active]

    def conclusion(self, run):
        return self.conc.get(run, 'success')

    def delete(self, i):
        if i in self.fail_delete:
            raise RuntimeError('HTTP 500 after retries')
        self.deleted.append(i)
        self.items = [a for a in self.items if a['id'] != i]


def live_like():
    """The repository as found on 6 December 2026: 588 MB."""
    items = [art(100 + k, f'evidence-battle-motion-{k:040x}', 44.7, 200 + k, k) for k in range(11)]
    items += [art(300, f'evidence-map-factory-verify-{SHA}', 17.6, 400, 1), art(301, f'evidence-map-factory-verify-{1:040x}', 8.9, 401, 0),
              art(302, f'evidence-map-factory-verify-{2:040x}', 1.2, 402, 12)]
    items += [art(500, f'Golden-Sun-Ashfall-{3:040x}', 9.1, 600, 2), art(501, f'Golden-Sun-Ashfall-{4:040x}', 9.1, 601, 1),
              art(502, f'Golden-Sun-Ashfall-{5:040x}', 9.1, 602, 0), art(503, f'memory-report-{3:040x}', 0.1, 600, 2)]
    return items


def test_cleanup_reaches_soft_limit_and_protects_releases():
    api = FakeApi(live_like(), conclusions={401: 'failure'})
    before, after, errors = ab.prune(api, log=lambda *_: None)
    assert before > 500 * MB and after < ab.SOFT and not errors
    left = {a['id'] for a in api.items}
    assert {500, 501, 503} <= left           # two newest IPS and the memory report
    assert 502 not in left                   # third IPS is superseded
    assert 110 in left                       # newest battle-motion evidence
    assert 302 in left                       # newest map-factory evidence
    assert 401 not in {a['workflow_run']['id'] for a in api.items} or after < ab.SOFT


def test_failed_evidence_kept_while_under_budget():
    items = [art(1, f'evidence-x-{1:040x}', 3, 11, 5), art(2, f'evidence-x-{2:040x}', 4, 12, 4), art(3, f'evidence-x-{3:040x}', 4, 13, 3)]
    api = FakeApi(items, conclusions={12: 'failure'})
    ab.prune(api, log=lambda *_: None)
    assert [a['id'] for a in api.items] == [1, 2]  # newest kept, newest failed kept, superseded pass removed


def test_deletion_failure_does_not_stop_maintenance():
    api = FakeApi(live_like(), fail_delete={100})
    before, after, errors = ab.prune(api, log=lambda *_: None)
    assert len(errors) == 1 and after < ab.SOFT + 44.7 * MB and len(api.deleted) >= 10


def test_in_progress_run_never_pruned():
    items = live_like()
    api = FakeApi(items, active=[200])
    ab.prune(api, log=lambda *_: None)
    assert 100 in {a['id'] for a in api.items}


def test_oversized_upload_is_trimmed(tmp_path):
    (tmp_path / 'summary.txt').write_text('aja capture exit 1\n')
    (tmp_path / 'rom.gba').write_bytes(b'x' * 1000)
    for k in range(5):
        (tmp_path / f'frame{k}.png').write_bytes(bytes([k]) * 100)
    size = lambda d: sum(p.stat().st_size for p in Path(d).rglob('*') if p.is_file() and p.name != 'TRIMMED.txt')
    final, removed = ab.prepare(tmp_path, max_bytes=250, measure=size)
    assert not (tmp_path / 'rom.gba').exists() and (tmp_path / 'summary.txt').exists()
    assert final == ab.conservative(size(tmp_path)) and size(tmp_path) <= 250 and len(removed) >= 4
    assert 'rom.gba' in (tmp_path / 'TRIMMED.txt').read_text()


def test_gate_refuses_when_hard_limit_would_be_reached(tmp_path):
    protected = [art(500 + k, f'Golden-Sun-Ashfall-{k:040x}', 70, 600 + k, k) for k in range(2)]
    api = FakeApi(protected)
    allowed, own, projected = ab.gate(api, tmp_path, measure=lambda *d: 12 * MB, log=lambda *_: None)
    assert not allowed and projected >= ab.HARD


def test_concurrent_runs_are_reserved(tmp_path):
    api = FakeApi([art(1, f'evidence-x-{1:040x}', 80, 11, 1)], active=[21, 22, 23, 24, 25, 26])
    own = ab.conservative(5 * MB)
    allowed, got, projected = ab.gate(api, tmp_path, current_run=21, measure=lambda *d: 5 * MB, log=lambda *_: None)
    # 80 live (protected newest) + own + 5 concurrent diagnostic runs x 10 MB.
    assert allowed and got == own and projected == 80 * MB + own + 50 * MB
    api.active += [27, 28]
    allowed, _, projected = ab.gate(api, tmp_path, current_run=21, measure=lambda *d: 5 * MB, log=lambda *_: None)
    assert not allowed and projected == 80 * MB + own + 70 * MB


def test_official_build_reserves_more_and_maintenance_nothing():
    assert ab.reservation_for(dict(name='Golden Sun: Ashfall — Official Build')) == ab.OFFICIAL_MAX
    assert ab.reservation_for(dict(name='Ashfall free-tier artifact storage fail-safe')) == 0
    assert ab.reservation_for(dict(name='Ashfall — Battle Motion Capture (mGBA, frame-stepped)')) == ab.DIAGNOSTIC_MAX
    assert ab.reservation_for(dict(name='something new')) == ab.DIAGNOSTIC_MAX


def test_cap_is_enforced_not_a_target(tmp_path):
    api = FakeApi([])
    allowed, own, _ = ab.gate(api, tmp_path, measure=lambda *d: 9.8 * MB, log=lambda *_: None, cap=ab.DIAGNOSTIC_MAX)
    assert not allowed and own > ab.DIAGNOSTIC_MAX      # 9.8 MB measured is over 10 MB once made conservative


def test_unverifiable_storage_refuses(monkeypatch, tmp_path, capsys):
    class Broken:
        def __init__(self, *a, **k): pass
        def active_runs(self): raise OSError('proxy down')
    monkeypatch.setattr(ab, 'Api', Broken)
    monkeypatch.setenv('GH_TOKEN', 't'); monkeypatch.setenv('GITHUB_REPOSITORY', ab.REPO)
    out = tmp_path / 'o'; monkeypatch.setenv('GITHUB_OUTPUT', str(out))
    assert ab.main(['gate', str(tmp_path), '--name', 'x']) == 0 and 'allowed=false' in out.read_text()
    assert ab.main(['gate', str(tmp_path), '--name', 'ips', '--required']) == 1


class _Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def test_api_retries_transient_errors_and_treats_404_delete_as_done():
    calls = []

    def opener(req):
        calls.append(req.get_method())
        if len(calls) < 3:
            raise urllib.error.HTTPError(req.full_url, 502, 'Bad Gateway', {}, None)
        return _Resp(json.dumps({'artifacts': []}).encode())
    api = ab.Api('YubelPhoenix/alchemy', 't', opener=opener, sleep=lambda s: None)
    assert api.artifacts() == [] and len(calls) == 3

    def gone(req):
        raise urllib.error.HTTPError(req.full_url, 404, 'Not Found', {}, None)
    ab.Api('YubelPhoenix/alchemy', 't', opener=gone, sleep=lambda s: None).delete(1)


def test_api_gives_up_on_permanent_errors():
    def denied(req):
        raise urllib.error.HTTPError(req.full_url, 403, 'Forbidden', {}, None)
    try:
        ab.Api('YubelPhoenix/alchemy', 't', opener=denied, sleep=lambda s: None).artifacts()
    except urllib.error.HTTPError as e:
        assert e.code == 403
    else:
        raise AssertionError('403 must not be swallowed')


def test_archive_size_skips_roms_and_accepts_files(tmp_path):
    (tmp_path / 'r.gba').write_bytes(b'\x01' * 50000)
    (tmp_path / 'report.txt').write_text('ok\n' * 10)
    assert ab.archive_size(tmp_path) < 2000 and ab.archive_size(tmp_path / 'report.txt') < 1000


def test_read_only_gate_never_deletes(tmp_path):
    api = FakeApi(live_like())
    allowed, _, projected = ab.gate(api, tmp_path, measure=lambda *d: 1 * MB, log=lambda *_: None, may_prune=False)
    assert not api.deleted and not allowed

#!/usr/bin/env python3
"""Keep this repository's Actions artifacts inside the GitHub Free storage budget.

    artifact_budget.py prepare DIR [--max-bytes 10000000]
    artifact_budget.py gate PATH... --name NAME [--required] [--no-prune] [--reserve-bytes 10000000]
    artifact_budget.py enforce [--dry-run]

Limits: 150 MB is the hard limit (no upload may take the repository to it; the official build's own preflight
also refuses to compile at it) and 100 MB the soft limit (cleanup starts there). Both are decimal megabytes, as
GitHub bills.

prepare trims an evidence folder before upload: ROMs, saves, ELFs and savestates are removed, then, while the
compressed archive would exceed --max-bytes, the largest pictures and binaries go first and then logs are cut to
their first and last 200 lines. Text reports (summary.txt, verdict.md, report.json) are never removed. Every removal
is listed in TRIMMED.txt inside the folder, with the file's size and SHA-256, so the record of what existed stays.

gate measures the archive conservatively (local level-9 zip x 1.05 + 1 MB), refuses it outright when it exceeds
--max-bytes (the 10 MB diagnostic cap is enforced, not a target), counts the repository's live artifacts plus the most
every other queued or running workflow can still upload (10 MB per diagnostic run, 20 MB per official build: every
upload path is capped, so the sum is a true upper bound and concurrent runs cannot jointly pass the limit), prunes
superseded artifacts when that projection reaches the soft limit, and writes allowed=true|false to $GITHUB_OUTPUT.
A diagnostic upload that would still reach the hard limit is skipped (its failure details stay in the run log);
with --required (the official IPS) the step fails instead.

enforce is the scheduled maintenance: it prunes to the soft limit and fails only if the hard limit is still reached.

Pruning never deletes: the two newest official IPS builds, the newest memory report, the newest Aster reference, the
newest artifact of every family (its name without the trailing commit hash), the newest failed run's artifact of every
family while the total is under the soft limit, or any artifact of a run still in progress. Superseded artifacts of
passing runs go first, largest first; superseded failed-run artifacts only if the soft limit is still exceeded.
API calls retry transient errors (network, 429, 5xx) with backoff; a deletion that keeps failing is reported and the
rest continue; a 404 on deletion means it is already gone.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

MB = 1_000_000
HARD = 150 * MB
SOFT = 100 * MB
DIAGNOSTIC_MAX = 10 * MB    # hard cap per diagnostic archive (enforced, not a target)
OFFICIAL_MAX = 20 * MB      # reservation for an official build run (IPS about 9.6 MB, memory report 0.1 MB)
MARGIN = 1.05               # zip measured locally; upload-artifact's archive may differ slightly
OVERHEAD = 1 * MB
REPO = 'YubelPhoenix/alchemy'
FORBIDDEN = re.compile(r'\.(gba|sav|elf|srm|ss\d)$', re.I)
KEEP_TEXT = {'summary.txt', 'verdict.md', 'report.json', 'TRIMMED.txt', 'diag.sha256'}
TEXT = re.compile(r'\.(txt|md|json|log|sha256|csv|tsv)$', re.I)


class Api:
    """GitHub REST with retries. `opener` is replaceable for tests."""

    def __init__(self, repo, token, opener=None, sleep=time.sleep, attempts=4):
        self.root = f'https://api.github.com/repos/{repo}'
        self.headers = {'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json',
                        'User-Agent': 'Ashfall-artifact-budget'}
        self.opener = opener or (lambda req: urllib.request.urlopen(req, timeout=30))
        self.sleep, self.attempts = sleep, attempts

    def call(self, path, method='GET'):
        url = path if path.startswith('http') else self.root + path
        for attempt in range(self.attempts):
            try:
                with self.opener(urllib.request.Request(url, headers=self.headers, method=method)) as r:
                    raw = r.read()
                    return json.loads(raw) if raw else None
            except urllib.error.HTTPError as e:
                if method == 'DELETE' and e.code == 404:
                    return None
                transient = e.code in (429, 500, 502, 503, 504) or (e.code == 403 and 'rate limit' in str(e.reason).lower())
                if not transient or attempt == self.attempts - 1:
                    raise
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == self.attempts - 1:
                    raise
            self.sleep(2 ** attempt)

    def pages(self, path, key, query=''):
        items, page = [], 1
        while True:
            block = self.call(f'{path}?per_page=100&page={page}{query}')[key]
            items.extend(block)
            if len(block) < 100:
                return items
            page += 1
            if page > 100:
                raise RuntimeError('SAFETY STOP: inventory too large')

    def artifacts(self):
        return [a for a in self.pages('/actions/artifacts', 'artifacts') if not a.get('expired')]

    def active_runs(self):
        runs = []
        for status in ('in_progress', 'queued', 'waiting', 'requested', 'pending'):
            runs += self.pages('/actions/runs', 'workflow_runs', f'&status={status}')
        return runs

    def conclusion(self, run_id):
        return self.call(f'/actions/runs/{run_id}').get('conclusion')

    def delete(self, artifact_id):
        self.call(f'/actions/artifacts/{artifact_id}', 'DELETE')


def size(a):
    return int(a['size_in_bytes'])


def family(a):
    return re.sub(r'-[0-9a-f]{40}$', '', a['name'])


def kind(a):
    n = a['name'].lower()
    if ('ashfall' in n and ('ips' in n or 'golden-sun' in n)) or 'dark-vale-ips' in n or n.startswith('golden-sun-tbs-en-dialogue'):
        return 'ips'
    if n.startswith('memory-report-'):
        return 'report'
    if 'aster' in n:
        return 'aster'
    return 'diagnostic'


def plan(items, active_run_ids, conclusion, target=SOFT):
    """Return (keep: {id: reason}, delete: [artifact]) bringing the total under target where policy allows."""
    items = sorted(items, key=lambda a: (a['created_at'], a['id']), reverse=True)
    keep = {}
    for k, n in (('ips', 2), ('report', 1), ('aster', 1)):
        for a in [a for a in items if kind(a) == k][:n]:
            keep.setdefault(a['id'], f'newest {k}')
    seen = set()
    for a in items:
        if family(a) not in seen:
            seen.add(family(a))
            keep.setdefault(a['id'], 'newest of its family')
        if (a.get('workflow_run') or {}).get('id') in active_run_ids:
            keep.setdefault(a['id'], 'run still in progress')
    failed = {a['id']: conclusion((a.get('workflow_run') or {}).get('id')) not in (None, 'success', 'skipped')
              for a in items if a['id'] not in keep}
    newest_failed = set()
    for a in items:
        if a['id'] in failed and failed[a['id']] and family(a) not in newest_failed:
            newest_failed.add(family(a))
            keep[a['id']] = 'newest failed run of its family (kept while under the soft limit)'
    total = sum(map(size, items))
    order = sorted((a for a in items if a['id'] not in keep), key=lambda a: (failed[a['id']], -size(a)))
    # Superseded passing artifacts are always redundant; failed ones go only while over the target.
    delete = []
    for a in order:
        if failed[a['id']] and total < target:
            continue
        delete.append(a)
        total -= size(a)
    if total >= target:
        for a in sorted((a for a in items if 'failed run' in keep.get(a['id'], '')), key=lambda a: -size(a)):
            if total < target:
                break
            del keep[a['id']]
            delete.append(a)
            total -= size(a)
    return keep, delete


def prune(api, target=SOFT, dry=False, log=print, current_run=None):
    items = api.artifacts()
    active = {r['id'] for r in api.active_runs()}
    if current_run:
        active.add(current_run)
    cache = {}

    def conclusion(run):
        if run is None:
            return None
        if run not in cache:
            try:
                cache[run] = api.conclusion(run)
            except Exception:  # unknown counts as failed, so it is kept
                cache[run] = 'unknown'
        return cache[run]

    keep, delete = plan(items, active, conclusion, target)
    before = sum(map(size, items))
    log(f'artifacts: {len(items)}, {before / MB:.2f} MB; target {target / MB:.0f} MB')
    for a in items:
        if a['id'] in keep:
            log(f'  keep {a["id"]} {size(a) / MB:7.2f} MB {a["name"]}: {keep[a["id"]]}')
    errors = []
    for a in delete:
        log(f'  {"would delete" if dry else "delete"} {a["id"]} {size(a) / MB:7.2f} MB {a["name"]}')
        if dry:
            continue
        try:
            api.delete(a['id'])
        except Exception as e:
            errors.append(f'{a["id"]}: {e}')
            log(f'  ::warning::deletion of {a["id"]} failed after retries: {e}; continuing')
    after = before if dry else sum(map(size, api.artifacts()))
    return before, after, errors


def archive_size(*paths):
    """Bytes of the level-9 zip upload-artifact would make of these files and folders."""
    with tempfile.TemporaryDirectory() as tmp:
        z = Path(tmp) / 'a.zip'
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
            for root in map(Path, paths):
                files = [root] if root.is_file() else sorted(p for p in root.rglob('*') if p.is_file()) if root.exists() else []
                for p in files:
                    if not FORBIDDEN.search(p.name):
                        f.write(p, p.relative_to(root.parent if root.is_file() else root))
        return z.stat().st_size


def prepare(folder, max_bytes=DIAGNOSTIC_MAX, measure=archive_size):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    removed = []

    def drop(p, why):
        data = p.read_bytes()
        removed.append(f'{p.relative_to(folder)}\t{len(data)}\t{hashlib.sha256(data).hexdigest()}\t{why}')
        p.unlink()

    for p in sorted(folder.rglob('*')):
        if p.is_file() and FORBIDDEN.search(p.name):
            drop(p, 'ROM, save or ELF: never uploaded')
    files = sorted((p for p in folder.rglob('*') if p.is_file() and p.name not in KEEP_TEXT),
                   key=lambda p: (bool(TEXT.search(p.name)), -p.stat().st_size))
    current = measure(folder)
    for p in files:
        if current <= max_bytes:
            break
        if TEXT.search(p.name):
            lines = p.read_text(errors='replace').splitlines()
            if len(lines) > 400:
                full = p.read_bytes()
                p.write_text('\n'.join(lines[:200] + [f'... {len(lines) - 400} lines cut by artifact_budget.py ...'] + lines[-200:]) + '\n')
                removed.append(f'{p.relative_to(folder)}\t{len(full)}\t{hashlib.sha256(full).hexdigest()}\tlog cut to first and last 200 lines')
            else:
                continue
        else:
            drop(p, f'archive over {max_bytes / MB:.0f} MB')
        current = measure(folder)
    if removed:
        with open(folder / 'TRIMMED.txt', 'a') as f:
            f.write('# path\tbytes\tsha256\treason\n' + '\n'.join(removed) + '\n')
    return conservative(measure(folder)), removed


def conservative(nbytes):
    return int(nbytes * MARGIN) + OVERHEAD


def reservation_for(run):
    """The most a concurrent run can still upload: every uploading path is capped, so this bound is exact."""
    name = (run.get('name') or '').lower()
    if 'storage fail-safe' in name or 'history maintenance' in name or 'private development validation' in name:
        return 0
    return OFFICIAL_MAX if 'official build' in name else DIAGNOSTIC_MAX


def gate(api, paths, required=False, reserve=None, current_run=None, measure=archive_size, log=print,
         may_prune=True, cap=None):
    paths = [paths] if isinstance(paths, (str, Path)) else list(paths)
    own = conservative(measure(*paths))
    if cap is not None and own > cap:
        log(f'::{"error" if required else "warning"}::upload refused: archive {own / MB:.2f} MB (conservative) exceeds '
            f'its {cap / MB:.0f} MB cap')
        return False, own, None
    others = [r for r in api.active_runs() if r['id'] != current_run]
    reservation = sum(reserve if reserve is not None else reservation_for(r) for r in others)
    live = sum(map(size, api.artifacts()))
    projected = live + own + reservation
    log(f'gate: live {live / MB:.2f} MB + this upload {own / MB:.2f} MB + {len(others)} concurrent runs reserved '
        f'{reservation / MB:.2f} MB = {projected / MB:.2f} MB (soft {SOFT / MB:.0f}, hard {HARD / MB:.0f})')
    if projected >= SOFT and may_prune:
        _, live, errors = prune(api, target=max(0, SOFT - own - reservation), log=log, current_run=current_run)
        projected = live + own + reservation
        log(f'gate: after cleanup {projected / MB:.2f} MB projected')
    allowed = projected < HARD
    if not allowed:
        log(f'::{"error" if required else "warning"}::upload refused: projected {projected / MB:.2f} MB reaches the '
            f'{HARD / MB:.0f} MB hard limit')
    return allowed, own, projected


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('prepare'); a.add_argument('dir'); a.add_argument('--max-bytes', type=int, default=DIAGNOSTIC_MAX)
    a = sub.add_parser('gate'); a.add_argument('paths', nargs='+'); a.add_argument('--name', required=True)
    a.add_argument('--no-prune', action='store_true', help='read-only token: measure and refuse, never delete')
    a.add_argument('--required', action='store_true'); a.add_argument('--reserve-bytes', type=int, default=None)
    a.add_argument('--max-bytes', type=int, default=None, help='hard cap for this archive (diagnostics: 10000000)')
    a = sub.add_parser('enforce'); a.add_argument('--dry-run', action='store_true')
    args = p.parse_args(argv)
    if args.cmd == 'prepare':
        final, removed = prepare(args.dir, args.max_bytes)
        print(f'{args.dir}: {final / MB:.2f} MB compressed (conservative), {len(removed)} trimmed (TRIMMED.txt)')
        if final > args.max_bytes:
            print(f'::warning::{args.dir} still exceeds {args.max_bytes / MB:.0f} MB after trimming: the gate will refuse it')
        return 0
    repo = os.environ.get('GITHUB_REPOSITORY', REPO)
    if repo != REPO:
        print(f'SAFETY STOP: unexpected repository {repo}')
        return 1
    api = Api(repo, os.environ['GH_TOKEN'])
    run = int(os.environ['GITHUB_RUN_ID']) if os.environ.get('GITHUB_RUN_ID') else None
    if args.cmd == 'gate':
        try:
            allowed, own, projected = gate(api, args.paths, args.required, args.reserve_bytes, run,
                                           may_prune=not args.no_prune, cap=args.max_bytes)
            print(f'{args.name}: {own / MB:.2f} MB, upload {"allowed" if allowed else "refused"}')
        except Exception as e:  # the API itself failing: refuse rather than upload blind
            print(f'::warning::storage gate could not read the repository ({e}); upload refused')
            allowed = False
        if os.environ.get('GITHUB_OUTPUT'):
            with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
                f.write(f'allowed={"true" if allowed else "false"}\n')
        return 0 if allowed or not args.required else 1
    before, after, errors = prune(api, dry=args.dry_run, current_run=run)
    print(f'before {before / MB:.2f} MB, after {after / MB:.2f} MB, {len(errors)} deletion errors')
    if after >= HARD:
        print(f'SAFETY STOP: {after / MB:.2f} MB still at or over the {HARD / MB:.0f} MB hard limit')
        return 1
    if after >= SOFT:
        print(f'::warning::{after / MB:.2f} MB, over the {SOFT / MB:.0f} MB soft limit: everything left is protected')
    return 0


if __name__ == '__main__':
    sys.exit(main())

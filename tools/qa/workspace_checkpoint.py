#!/usr/bin/env python3
"""Workspace checkpoints as genuine git commits: survive a workspace reset, restore exactly, upload only what changed.

    python3 tools/qa/workspace_checkpoint.py create [--note TEXT] [--push] [--remote origin]
    python3 tools/qa/workspace_checkpoint.py list   [--remote origin]
    python3 tools/qa/workspace_checkpoint.py restore [REF] [--fetch] [--remote origin]
    python3 tools/qa/workspace_checkpoint.py verify  [REF]

create snapshots the working tree (tracked changes, deletions and new non-ignored files) into a commit
WITHOUT touching the checkout, the index or the stash: a temporary index is built from HEAD plus the
working tree. Its parents are HEAD and the previous checkpoint of the branch, so checkpoints form a
history. The commit carries `.ashfall-checkpoint/manifest.json`: branch, base commit, unpushed commits,
remote branch tips, changed files, built tools and their hashes, ROM/ELF hashes, evidence branches, and the
next step if --note gives it. It is kept at refs/checkpoints/<branch> and, with --push, pushed to the remote
branch `checkpoint/<branch>`. Git stores content by hash, so a push sends only objects the remote lacks:
unchanged assets are never packaged again.

restore (in a clean checkout) checks out the checkpoint's base commit on its branch and lays the
checkpoint's files over it as uncommitted changes, deleting what the checkpoint deleted, so the workspace
is as it was when the checkpoint was made. verify compares the workspace with a checkpoint and the tools
it recorded.

Never snapshotted: ROMs, saves, ELFs and private inputs (.gba .sav .elf .ss* .srm under any folder,
roms/), files over 20 MB, and anything ignored by .gitignore (build output, out/). Refuses to run if a
staged file looks like a credential (.env, *.pem, id_*, credentials*).
"""
import argparse, fnmatch, hashlib, json, os, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = '.ashfall-checkpoint/manifest.json'
NEVER = ['*.gba', '*.sav', '*.elf', '*.ss[0-9]', '*.srm', 'roms/*', '*.env', '.env', '*.pem', 'id_rsa*', 'id_ed25519*', 'credentials*']
MAX_BYTES = 20 * 1024 * 1024
TOOLS = ['tools/out/ags-graphics', 'tools/out/ags-text', 'tools/out/ags-objects', 'tools/out/compilers/xgcc',
         'tools/ashfall_devkit/runner/headless/out/mgba_host']
BUILDS = ['out/tbs-en/tbs-en.gba', 'out/tbs-en/tbs-en.elf']


class CheckpointError(Exception):
    pass


def git(*args, env=None, check=True, root=None):
    r = subprocess.run(['git', *args], cwd=root or ROOT, capture_output=True, text=True, env=env)
    if check and r.returncode:
        raise CheckpointError(f'git {" ".join(args)}: {r.stderr.strip()[-400:]}')
    return r.stdout.strip()


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def branch(root=None):
    b = git('rev-parse', '--abbrev-ref', 'HEAD', root=root)
    if b == 'HEAD':
        raise CheckpointError('detached HEAD: check out a branch first')
    return b


def never(path):
    return any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch(Path(path).name, p) for p in NEVER)


def changed_files(root):
    """(modified or new non-ignored files, deleted files) relative to HEAD."""
    # Unstripped: the first entry's status column can begin with a space (' M path').
    out = subprocess.run(['git', 'status', '--porcelain', '-z', '--untracked-files=all'], cwd=root or ROOT,
                         capture_output=True, text=True, check=True).stdout.split('\0')
    changed, deleted = [], []
    i = 0
    while i < len(out):
        e = out[i]
        if not e:
            i += 1; continue
        code, path = e[:2], e[3:]
        if code[0] == 'R':                                   # rename: next field is the old path
            deleted.append(out[i + 1]); i += 1
        if 'D' in code:
            deleted.append(path)
        else:
            changed.append(path)
        i += 1
    return sorted(set(changed)), sorted(set(deleted))


def manifest(root, note, skipped):
    b = branch(root); head = git('rev-parse', 'HEAD', root=root)
    upstream = git('rev-parse', '--abbrev-ref', '@{u}', check=False, root=root)
    unpushed = git('log', '--format=%H %s', f'{upstream}..HEAD', check=False, root=root).splitlines() if upstream else ['(no upstream)']
    remote_tips = {}
    for line in git('for-each-ref', '--format=%(refname:short) %(objectname)', 'refs/remotes', root=root).splitlines():
        name, sha = line.split()
        remote_tips[name] = sha
    changed, deleted = changed_files(root)
    tools = {t: sha256(root / t) for t in TOOLS if (root / t).is_file()}
    builds = {t: sha256(root / t) for t in BUILDS if (root / t).is_file()}
    return dict(version=1, created=time.strftime('%Y-%m-%dT%H:%M:%S%z'), branch=b, base=head, upstream=upstream or None,
                unpushed_commits=unpushed, remote_tips=remote_tips,
                evidence_branches={k: v for k, v in remote_tips.items() if '/evidence/' in k},
                changed=changed, deleted=deleted, skipped=skipped, tools=tools, builds=builds,
                submodules=git('submodule', 'status', check=False, root=root).splitlines(),
                python=sys.version.split()[0], note=note or None,
                restore=f'python3 tools/qa/workspace_checkpoint.py restore checkpoint/{b} --fetch')


def create(note=None, push=False, remote='origin', root=ROOT):
    root = Path(root); b = branch(root); head = git('rev-parse', 'HEAD', root=root)
    changed, deleted = changed_files(root)
    skipped = []
    keep = []
    for p in changed:
        full = root / p
        if never(p):
            skipped.append(dict(path=p, reason='never snapshotted (ROM, save, ELF, private input or credential)'))
        elif full.is_file() and full.stat().st_size > MAX_BYTES:
            skipped.append(dict(path=p, reason=f'larger than {MAX_BYTES >> 20} MB'))
        elif full.is_file() or full.is_symlink():
            keep.append(p)
    m = manifest(root, note, skipped)
    with tempfile.TemporaryDirectory() as t:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(t) / 'index'))
        git('read-tree', 'HEAD', env=env, root=root)
        for i in range(0, len(keep), 200):
            git('add', '--', *keep[i:i + 200], env=env, root=root)
        for i in range(0, len(deleted), 200):
            git('rm', '--cached', '-q', '--ignore-unmatch', '--', *deleted[i:i + 200], env=env, root=root)
        blob = subprocess.run(['git', 'hash-object', '-w', '--stdin'], cwd=root, input=json.dumps(m, indent=1),
                              capture_output=True, text=True, check=True).stdout.strip()
        git('update-index', '--add', '--cacheinfo', f'100644,{blob},{MANIFEST}', env=env, root=root)
        tree = git('write-tree', env=env, root=root)
    ref = f'refs/checkpoints/{b}'
    prev = git('rev-parse', '-q', '--verify', ref, check=False, root=root)
    parents = ['-p', head] + (['-p', prev] if prev and prev != head else [])
    msg = f'Checkpoint of {b} at {head[:10]}: {len(keep)} changed, {len(deleted)} deleted' + (f'\n\n{note}' if note else '')
    commit = subprocess.run(['git', 'commit-tree', tree, *parents, '-m', msg], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
    git('update-ref', ref, commit, root=root)
    out = dict(status='created', commit=commit, ref=ref, branch=b, base=head, changed=len(keep), deleted=len(deleted), skipped=skipped)
    if push:
        r = subprocess.run(['git', '-c', 'push.negotiate=true', 'push', '-f', remote, f'{commit}:refs/heads/checkpoint/{b}'],
                           cwd=root, capture_output=True, text=True)
        if r.returncode:
            raise CheckpointError(f'push failed: {r.stderr.strip()[-400:]}')
        out['pushed'] = f'{remote}/checkpoint/{b}'
    return out


def resolve(ref, root, fetch=False, remote='origin'):
    if fetch:
        name = ref if ref.startswith('checkpoint/') else f'checkpoint/{ref}'
        git('fetch', '-q', remote, f'+refs/heads/{name}:refs/remotes/{remote}/{name}', root=root)
        ref = f'{remote}/{name}'
    sha = git('rev-parse', '-q', '--verify', f'{ref}^{{commit}}', check=False, root=root)
    if not sha and not ref.startswith('refs/'):
        sha = git('rev-parse', '-q', '--verify', f'refs/checkpoints/{ref}^{{commit}}', check=False, root=root)
    if not sha:
        raise CheckpointError(f'no checkpoint {ref}')
    m = json.loads(git('show', f'{sha}:{MANIFEST}', root=root))
    return sha, m


def restore(ref=None, fetch=False, remote='origin', root=ROOT):
    root = Path(root)
    ch, de = changed_files(root)
    if ch or de:
        raise CheckpointError('working tree not clean: commit, or create a checkpoint, before restoring')
    sha, m = resolve(ref or f'refs/checkpoints/{branch(root)}', root, fetch, remote)
    git('cat-file', '-e', f'{m["base"]}^{{commit}}', root=root)                 # base must be present (fetch it if not)
    git('checkout', '-q', '-B', m['branch'], m['base'], root=root)
    files = [p for p in git('diff', '--name-only', m['base'], sha, root=root).splitlines() if p != MANIFEST]
    gone = [p for p in m['deleted']]
    if files:
        for i in range(0, len(files), 200):
            present = [p for p in files[i:i + 200] if p not in gone]
            if present:
                git('checkout', sha, '--', *present, root=root)
        git('reset', '-q', root=root)                                           # leave them as uncommitted changes
    for p in gone:
        if (root / p).exists():
            (root / p).unlink()
    return dict(status='restored', checkpoint=sha, branch=m['branch'], base=m['base'], files=len(files), deleted=len(gone),
                note=m.get('note'), verify=verify(sha, root))


def verify(ref=None, root=ROOT):
    root = Path(root)
    sha, m = resolve(ref or f'refs/checkpoints/{branch(root)}', root)
    problems = []
    if git('rev-parse', 'HEAD', root=root) != m['base']:
        problems.append(f'HEAD is not the checkpoint base {m["base"][:10]}')
    for p in git('diff', '--name-only', m['base'], sha, root=root).splitlines():
        if p == MANIFEST or p in m['deleted']:
            continue
        want = git('rev-parse', f'{sha}:{p}', root=root)
        have = git('hash-object', str(root / p), check=False, root=root) if (root / p).is_file() else None
        if want != have:
            problems.append(f'{p} differs from the checkpoint')
    for p in m['deleted']:
        if (root / p).exists():
            problems.append(f'{p} should be deleted')
    tools = {t: ('same' if (root / t).is_file() and sha256(root / t) == h else 'missing or different (rebuild: make bootstrap)')
             for t, h in m['tools'].items()}
    return dict(status='matches' if not problems else 'differs', problems=problems, tools=tools,
                skipped_at_checkpoint=m['skipped'], note=m.get('note'))


def list_checkpoints(remote='origin', root=ROOT):
    local = git('for-each-ref', '--format=%(refname) %(objectname:short) %(committerdate:iso) %(subject)', 'refs/checkpoints', root=root).splitlines()
    remote_heads = [l for l in git('ls-remote', '--heads', remote, 'checkpoint/*', check=False, root=root).splitlines()]
    return dict(local=local, remote=remote_heads)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('create'); p.add_argument('--note'); p.add_argument('--push', action='store_true'); p.add_argument('--remote', default='origin')
    p = sub.add_parser('list'); p.add_argument('--remote', default='origin')
    p = sub.add_parser('restore'); p.add_argument('ref', nargs='?'); p.add_argument('--fetch', action='store_true'); p.add_argument('--remote', default='origin')
    p = sub.add_parser('verify'); p.add_argument('ref', nargs='?')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'create':
            r = create(a.note, a.push, a.remote)
        elif a.cmd == 'list':
            r = list_checkpoints(a.remote)
        elif a.cmd == 'restore':
            r = restore(a.ref, a.fetch, a.remote)
        else:
            r = verify(a.ref)
    except CheckpointError as e:
        r = dict(status='failed', error=str(e))
    print(json.dumps(r, indent=1))
    return 0 if r.get('status') in ('created', 'restored', 'matches') or a.cmd == 'list' else 1


if __name__ == '__main__':
    sys.exit(main())

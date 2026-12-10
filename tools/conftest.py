"""Known CI failures, each with an explicit reason (tools/known_failures.tsv).

A listed test still runs. If it fails it is reported as xfail with its reason, so CI stays green and any *new*
failure stands out. If it passes it is reported as XPASS: remove its line then (strict is off, so a fix never
breaks CI). Nothing is skipped, renamed or deleted; the tests and their history stay as they are.

TSV columns: test id (as pytest prints it, or a file path for every test in that file) <TAB> owner <TAB> reason.
Lines starting with # are comments.

To see the real state, ignoring the list:  pytest --no-known-failures ...
"""
from pathlib import Path

import pytest

LIST = Path(__file__).with_name('known_failures.tsv')


def _load():
    out = {}
    if LIST.exists():
        for line in LIST.read_text(encoding='utf-8').splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) < 3 or not parts[2].strip():
                raise pytest.UsageError(f'{LIST.name}: every entry needs an owner and a reason: {line!r}')
            out[parts[0].strip()] = f'known failure ({parts[1].strip()}): {parts[2].strip()}'
    return out


def pytest_addoption(parser):
    parser.addoption('--no-known-failures', action='store_true', help='ignore tools/known_failures.tsv')


def pytest_collection_modifyitems(config, items):
    if config.getoption('--no-known-failures'):
        return
    known = _load()
    if not known:
        return
    root = Path(config.rootpath)
    for item in items:
        nodeid = item.nodeid
        path = str(Path(item.fspath).resolve().relative_to(root)) if root in Path(item.fspath).resolve().parents else nodeid.split('::')[0]
        reason = known.get(nodeid) or known.get(path)
        if reason:
            item.add_marker(pytest.mark.xfail(reason=reason, strict=False))

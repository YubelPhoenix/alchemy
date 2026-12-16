#!/usr/bin/env python3
"""English Ashfall overlay budgets: hard bounds and reviewed headroom regressions."""
import argparse
import json
import pathlib
import sys
from check_capacity import measure, WARN_FREE, TARGET_FREE, LIMIT, BASE


def compare(baseline, current):
    errors = []
    rows = []
    for name in sorted(baseline.keys() - current.keys()):
        errors.append(f'{name}: registered baseline overlay missing')
    for name, used in sorted(current.items()):
        previous = baseline.get(name)
        free = LIMIT - BASE - used
        delta = None if previous is None else used - previous
        if free < 0:
            errors.append(f'{name}: exceeds native capacity')
        elif free < WARN_FREE and (delta is None or delta > 0):
            errors.append(f'{name}: new growth below 2 KiB reserve requires reviewed optimization or baseline update')
        rows.append((name, used, free, delta))
    return rows, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=pathlib.Path)
    parser.add_argument('elfs', nargs='+', type=pathlib.Path)
    args = parser.parse_args()
    try:
        doc = json.loads(args.baseline.read_text())
        baseline = doc['overlays']
        if doc['limit'] != LIMIT - BASE or not baseline or any(type(v) is not int or not 0 < v <= LIMIT-BASE for v in baseline.values()):
            raise ValueError('invalid baseline')
        current = {p.name: measure(p)[0] for p in args.elfs}
        if len(current) != len(args.elfs):
            raise ValueError('duplicate overlay names')
        rows, errors = compare(baseline, current)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    for name, used, free, delta in sorted(rows, key=lambda r: r[2]):
        status = 'WARNING' if free < WARN_FREE else 'ADVISORY' if free < TARGET_FREE else 'OK'
        change = 'new' if delta is None else f'{delta:+d} B'
        print(f'{status:8} {name:20} used={used:5d} free={free:5d} growth={change}')
    for error in errors:
        print('ERROR:', error, file=sys.stderr)
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())

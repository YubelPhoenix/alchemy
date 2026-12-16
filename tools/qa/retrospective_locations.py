#!/usr/bin/env python3
"""Fail-closed review inventory for Ashfall's registered new field maps.

This is scope validation, never visual/gameplay acceptance. The original TBS
field-table prefix ends at row 185; the first Ashfall room is row 186.
EditorExportTrial is now Harmel's exterior, not a disposable test map.
"""
import json
from pathlib import Path
import connectivity_validator as cv
import re

ROOT = Path(__file__).resolve().parents[2]
FIRST = 186
REVIEW = ROOT / 'docs/ashfall-retrospective-locations.json'


def current_maps():
    source = (ROOT / 'games/tbs/src/field/maps.c').read_text()
    table = source.split('gMaps[] = {', 1)[1].split('\n};', 1)[0]
    count = len(re.findall(r'\{\{([^{}]+)\}\}', table))
    scenes = cv.parse_scenes()
    return {i: sorted(n for n, index in scenes.items() if index == i)
            for i in range(FIRST, count)}


def check(data, maps, tracker_ids):
    errors = []
    entries = data['registered_maps']
    ids = [r['row'] for r in entries]
    if len(set(ids)) != len(ids):
        errors.append('duplicate map rows')
    if set(ids) != set(maps):
        errors.append(f'missing rows {sorted(set(maps)-set(ids))}; stale rows {sorted(set(ids)-set(maps))}')
    for r in entries:
        if r['owner'] not in tracker_ids:
            errors.append(f"row {r['row']}: unknown tracker owner")
        if maps.get(r['row']) != r['scenes'] or not r['scenes']:
            errors.append(f"row {r['row']}: scene mapping drift or missing scene")
    return errors


def main():
    data = json.loads(REVIEW.read_text())
    tracker = json.loads((ROOT / 'docs/ashfall-master-tracker.json').read_text())
    errors = check(data, current_maps(), {r['id'] for r in tracker['entries']})
    print(f"{len(data['registered_maps'])} registered added map rows; {len(errors)} scope errors; visual/native reviews pending")
    for error in errors:
        print(error)
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())

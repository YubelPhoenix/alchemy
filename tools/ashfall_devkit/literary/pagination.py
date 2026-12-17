"""Read-only textbox orphan audit, including separately displayed messages.

Literal adjacent calls through verified simple dialogue helpers are evidence of
source adjacency, not a proof of runtime reachability. Single-word utterances
without a preceding unfinished sentence are review candidates, not errors.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from narrative.catalogue import parse_po, PO

WORD = re.compile(r"[\w]+(?:['’\-][\w]+)*", re.UNICODE)
END = re.compile(r'\{end_(?:wait|now|keep)\}$')
TERMINAL = re.compile(r'[.!?…][\s\"\'’”)]*$')
DYNAMIC = re.compile(r'\{(?:actor_name|protagonist_name|argument_actor_name|item_name|ability_name|argument_item_name|argument_ability_name|argument_class_name|argument_signed_number)[^}]*\}')
HELPER = re.compile(r'\b(?:static\s+)?void\s+(\w+)\s*\(\s*s32\s+(\w+)\s*,\s*s32\s+(\w+)\s*\)\s*\{\s*Event_SetMessageId\(\s*\3\s*\);\s*Event_ShowMessageAndWait\(\s*\2\s*(?:\|[^;]+?)?\s*,\s*0\s*\);\s*\}')
CALL = re.compile(r'^\s*(\w+)\(\s*((?:[A-Z][A-Z0-9_]*ACTOR[A-Z0-9_]*|ACTOR_\w+|actorId)(?:\s*\+\s*\d+)?)\s*,\s*(Msg\w+)\s*\);\s*$')
SET = re.compile(r'^\s*Event_SetMessageId\(\s*(Msg\w+)\s*\);\s*$')
SHOW = re.compile(r'^\s*Event_ShowMessageAndWait\(\s*((?:[A-Z][A-Z0-9_]*ACTOR[A-Z0-9_]*|ACTOR_\w+|actorId)(?:\s*\+\s*\d+)?)(?:\s*\|[^,]+)?\s*,\s*0\s*\);\s*$')


def pages(raw):
    """Retain real page breaks and count substituted names as words."""
    return [re.sub(r'\{[^}]*\}', '', DYNAMIC.sub('NAME', p)).strip()
            for p in raw.split('{page_break}')]


def unfinished(text):
    return bool(WORD.search(text)) and not TERMINAL.search(text.rstrip())


def source_pairs(source, helpers):
    """Only contiguous literal calls; any intervening statement/branch breaks adjacency."""
    previous = None
    pending = None
    for number, line in enumerate(source.splitlines(), 1):
        if not line.strip():
            continue
        call = CALL.fullmatch(line)
        setter = SET.fullmatch(line)
        show = SHOW.fullmatch(line)
        current = None
        if call and call[1] in helpers:
            current = (re.sub(r'\s+', '', call[2]), call[3], number)
        elif setter:
            if pending:
                previous = None
            pending = (setter[1], number)
            continue
        elif show and pending:
            current = (re.sub(r'\s+', '', show[1]), pending[0], pending[1])
        else:
            previous = pending = None
            continue
        pending = None
        if previous and previous[0] == current[0]:
            yield previous, current
        previous = current


def audit(entries, sources):
    findings = []
    singles = set()
    covered = 0
    for ctx, (mid, raw) in entries.items():
        if not END.search(raw):
            continue
        covered += 1
        parts = pages(raw)
        for i, text in enumerate(parts):
            count = len(WORD.findall(text))
            if count != 1:
                continue
            continuation = i > 0 and unfinished(parts[i-1])
            findings.append(dict(rule='orphan_page' if continuation else 'single_word_review',
                                 severity='defect_candidate' if continuation else 'review',
                                 context=ctx, message_id=mid, page=i+1, text=text,
                                 previous_text=parts[i-1] if i else None))
            if len(parts) == 1:
                singles.add(ctx)
    helpers = {m[1] for source in sources.values() for m in HELPER.finditer(source)}
    pairs = 0
    for path, source in sorted(sources.items()):
        for left, right in source_pairs(source, helpers):
            pairs += 1
            if left[1] not in entries or right[1] not in singles:
                continue
            before = pages(entries[left[1]][1])[-1]
            if not unfinished(before):
                continue
            mid, raw = entries[right[1]]
            findings.append(dict(rule='orphan_message', severity='defect_candidate',
                                 context=right[1], message_id=mid, page=1, text=pages(raw)[0],
                                 previous_context=left[1], previous_message_id=entries[left[1]][0],
                                 previous_text=before, source=path, line=right[2], actor=right[0]))
    return dict(catalogue_entries=len(entries), messages_with_end_control=covered,
                source_files=len(sources), verified_helper_names=sorted(helpers),
                adjacent_same_actor_pairs=pairs, findings=findings,
                counts=dict(Counter(f['rule'] for f in findings)),
                scope='Explicit pages and contiguous same-actor literal calls only. Dynamic message cursors, branches, implicit runtime layout and artistic intent require further review.',
                native_status='unverified')


def fingerprint(finding):
    # Ignore source line shifts; changed wording or source identity reopens review.
    return hashlib.sha256(json.dumps({k:v for k,v in finding.items() if k != 'line'}, sort_keys=True).encode()).hexdigest()


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    po = root / PO
    scene = root / 'games/tbs/src/scene'
    paths = sorted(p for p in scene.rglob('*') if p.suffix in ('.c', '.inc'))
    if not paths:
        parser.error('no scene source files found')
    sources = {str(p.relative_to(root)): p.read_text() for p in paths}
    result = audit(parse_po(po.read_text()), sources)
    result['input_sha256'] = {str(po.relative_to(root)): hashlib.sha256(po.read_bytes()).hexdigest(),
                              **{p:hashlib.sha256(s.encode()).hexdigest() for p,s in sources.items()}}
    old = set()
    if args.baseline:
        baseline = json.loads(args.baseline.read_text())
        old = {fingerprint(f) for f in baseline['findings'] if f['severity']=='defect_candidate'}
    defects = [f for f in result['findings'] if f['severity']=='defect_candidate']
    result['new_or_changed_defects'] = [f for f in defects if fingerprint(f) not in old]
    result['status'] = 'review_required' if defects else 'static_pass'
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps({k:result[k] for k in ('catalogue_entries','messages_with_end_control','source_files','adjacent_same_actor_pairs','counts','status')}, indent=2))
    return int(bool(result['new_or_changed_defects']))

#!/usr/bin/env python3
"""Read-only relationship coverage and explicitly authored witness/callback contracts.
The encounter ledger remains authoritative. Indexed co-participation is not proof
of direct contact, earned progression, or character knowledge. A scoped C-flow
review proves only its modeled conditions, not complete runtime reachability.
"""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
import sys
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
import encounter_ledger
import beat_validator
from narrative.cflow import SceneModel, implies
from narrative.catalogue import Catalogue, plain


def coverage(ledger):
    pairs = defaultdict(list)
    for row in ledger['meetings']:
        for a, b in itertools.combinations(sorted(set(row['participants'])), 2):
            pairs[a, b].append(dict(id=row['id'], kind=row['kind'], review=row['review'],
                                    issue=row.get('issue'), flags=row['state_flags']))
    return [dict(characters=[a, b], indexed_groups=pairs[a, b],
                 status='indexed_not_proven' if pairs[a, b] else 'unaudited')
            for a, b in itertools.combinations(sorted(ledger['characters']), 2)]


def actor_token(speaker):
    """Only a named actor plus presentation bits, not an arbitrary expression."""
    if not isinstance(speaker, str):
        return None
    parts = [s.strip() for s in speaker.split('|')]
    if re.fullmatch(r'ACTOR_\w+', parts[0]) and all(re.fullmatch(r'SPEAKER_\w+', x) for x in parts[1:]):
        return parts[0]
    return None


def callback_review(model, cat, contracts, ledger):
    meetings = {m['id']: m for m in ledger['meetings']}
    displayed = defaultdict(list)
    for d, reach, _ in model.displays():
        ctx = cat.resolve(d.symbol, d.offset)
        if ctx and reach:
            displayed[ctx].append((d, reach))
    rows = []
    seen = set()
    for c in contracts:
        base = {'encounter', 'witness_flag', 'callbacks'}
        if set(c) not in (base, base | {'speaker_bindings'}):
            raise ValueError('invalid callback contract fields')
        ident, flag, callbacks = c['encounter'], c['witness_flag'], c['callbacks']
        if not isinstance(callbacks, list) or not callbacks or len(set(callbacks)) != len(callbacks) or not all(isinstance(x, str) and x for x in callbacks):
            raise ValueError('nonempty unique callback names required')
        bindings = c.get('speaker_bindings')
        if bindings is not None:
            if not isinstance(bindings, dict) or set(bindings) != set(callbacks):
                raise ValueError('speaker bindings must cover every callback')
            for names in bindings.values():
                if not isinstance(names, list) or not names or not all(isinstance(n, str) and re.fullmatch(r'[A-Za-z0-9_]+\.c:ACTOR_\w+', n) for n in names) or len(set(names)) != len(names):
                    raise ValueError('speaker bindings must be unique scene:ACTOR names')
        if ident in seen:
            raise ValueError('duplicate encounter contract')
        seen.add(ident)
        meeting = meetings.get(ident)
        if not meeting or flag not in meeting['state_flags']:
            raise ValueError('witness must name an existing encounter and its registered flag')
        if not flag.startswith('FLAG_') or flag not in model.flags.value:
            raise ValueError('unknown witness flag')
        key = model.flags.key(flag)
        anchors = {(ref['scene'], ref['function']) for ref in meeting['source']}
        sites = [(file, fn, line) for k, reach, file, fn, line in model.set_sites() if k == key and reach]
        problems = []
        unknown = []
        if not sites:
            unknown.append('no reachable modeled witness setter')
        if any((f, fn) not in anchors for f, fn, _ in sites):
            problems.append('witness set outside indexed encounter in selected scene scope')
        checks = []
        for ctx in callbacks:
            displays = displayed.get(ctx, [])
            if not displays:
                unknown.append(f'{ctx}: no modeled display in selected scene scope')
            for d, reach in displays:
                gated = implies(reach, key)
                speaker = actor_token(getattr(d, 'speaker', None))
                bound = None if bindings is None else bool(speaker and f'{d.file}:{speaker}' in bindings[ctx])
                checks.append(dict(message=ctx, scene=d.file, function=d.func, line=d.line,
                                   flag_required_on_all_modeled_paths=gated, speaker=speaker, speaker_binding_matches=bound))
                if bindings is not None and not speaker:
                    unknown.append(f'{ctx}: unresolved speaker at {d.file}:{d.line}')
                elif bound is False:
                    problems.append(f'{ctx}: wrong authored speaker at {d.file}:{d.line}')
                if not gated:
                    problems.append(f'{ctx}: modeled path without witness flag at {d.file}:{d.line}')
        rows.append(dict(encounter=ident, witness_flag=flag, modeled_set_sites=sites, displays=checks,
                         problems=problems, unresolved=unknown,
                         status='failed' if problems else 'unverified' if unknown else 'static_pass'))
    return rows


def chronology_review(model, contracts, ledger):
    """Check explicit marker dependencies at every modeled setter, not ledger order.

    No implication closure: a predecessor must be true at the setter itself.
    Alternatives share one marker and every declared source anchor must be seen.
    Scope is selected scene files, not a proof of global persistent-state ownership.
    """
    meetings = {m['id']: m for m in ledger['meetings']}
    by_id, flag_keys = {}, set()
    fields = {'id', 'encounter', 'flag', 'anchors', 'requires', 'required_flags', 'forbidden_flags', 'one_shot'}

    def flag_key(flag):
        if not isinstance(flag, str) or not flag.startswith('FLAG_') or flag not in model.flags.value:
            raise ValueError(f'unknown chronology flag: {flag!r}')
        key = model.flags.key(flag)
        if not key.startswith('0x'):
            raise ValueError(f'nonpersistent or unresolved flag: {flag}')
        return key

    def names(values):
        if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values) or len(set(values)) != len(values):
            raise ValueError('chronology lists must contain unique names')
        return values

    for c in contracts:
        if set(c) != fields or not isinstance(c['id'], str) or not c['id'] or c['id'] in by_id or type(c['one_shot']) is not bool:
            raise ValueError('invalid or duplicate chronology milestone')
        m = meetings.get(c['encounter'])
        if not m or c['flag'] not in m['state_flags']:
            raise ValueError('chronology marker must belong to indexed encounter')
        key = flag_key(c['flag'])
        if key in flag_keys:
            raise ValueError('duplicate chronology marker, including aliases')
        flag_keys.add(key)
        allowed = {f"{a['scene']}:{a['function']}" for a in m['source']}
        if not names(c['anchors']) or not set(c['anchors']) <= allowed:
            raise ValueError('chronology anchors must be indexed encounter functions')
        names(c['requires']); names(c['required_flags']); names(c['forbidden_flags'])
        by_id[c['id']] = c
    # Topological order is a contract, not an inferred chronology from the ledger.
    ordered, pending = [], dict(by_id)
    while pending:
        if any(set(c['requires']) - by_id.keys() for c in pending.values()):
            raise ValueError('unknown predecessor milestone')
        ready = [i for i, c in pending.items() if set(c['requires']) <= set(ordered)]
        if not ready:
            raise ValueError('cyclic chronology prerequisites')
        for i in ready:
            ordered.append(i); del pending[i]
    all_sites = list(model.set_sites())
    cleared = defaultdict(list)
    for unit in model.units.values():
        for fn in unit.functions.values():
            for k, reach, line in fn.clears:
                if reach:
                    cleared[k].append(dict(scene=unit.name, function=fn.name, line=line))
    rows = []
    for i in ordered:
        c = by_id[i]; key = flag_key(c['flag'])
        pos = set(c['required_flags']) | {by_id[p]['flag'] for p in c['requires']}
        neg = set(c['forbidden_flags']) | ({c['flag']} if c['one_shot'] else set())
        positive = {flag_key(f): f for f in sorted(pos)}
        negative = {flag_key(f): f for f in sorted(neg)}
        if positive.keys() & negative.keys() or key in positive:
            raise ValueError(f'{i}: contradictory or self-dependent marker requirements')
        expected = set(c['anchors']); observed = set(); problems = []; unresolved = []; sites = []
        for k, reach, scene, fn, line in all_sites:
            if k != key or not reach:
                continue
            anchor = f'{scene}:{fn}'; observed.add(anchor)
            if anchor not in expected:
                problems.append(f'unregistered setter: {anchor}:{line}')
            missing = [f for k1, f in positive.items() if not implies(reach, k1)]
            premature = [f for k1, f in negative.items() if not implies(reach, k1, False)]
            if missing or premature:
                problems.append(f'{anchor}:{line}: modeled path lacks required true/false flags')
            sites.append(dict(scene=scene, function=fn, line=line, modeled_paths=len(reach),
                              required_true_unproven=missing, required_false_unproven=premature))
        for a in sorted(expected - observed):
            unresolved.append(f'no modeled setter at {a}')
        if cleared[key]:
            problems.append('persistent chronology marker cleared in selected scope')
        rows.append(dict(id=i, encounter=c['encounter'], flag=c['flag'], requires=c['requires'],
                         required_flags=sorted(pos), forbidden_flags=sorted(neg), one_shot=c['one_shot'],
                         setters=sites, clear_sites=cleared[key], problems=problems, unresolved=unresolved,
                         status='failed' if problems else 'unverified' if unresolved else 'static_pass'))
    return rows


def voice_review(model, cat, samples, ledger):
    """Diagnostic lexical measurements from explicitly mapped source speakers.

    Does not grade prose, assume all lines by a character are indexed, or infer
    identity from portraits or shared actor numbers. Missing samples stay open.
    """
    meetings = {m['id']: m for m in ledger['meetings']}
    rows, seen = [], set()
    for sample in samples:
        if set(sample) != {'encounter', 'scene', 'function', 'speakers'}:
            raise ValueError('invalid voice sample fields')
        m = meetings.get(sample['encounter'])
        anchor = (sample['scene'], sample['function'])
        if not m or anchor not in {(a['scene'], a['function']) for a in m['source']} or anchor in seen:
            raise ValueError('voice sample must name a unique indexed scene/function')
        seen.add(anchor)
        speakers = sample['speakers']
        if not isinstance(speakers, dict) or not speakers or any(not re.fullmatch(r'ACTOR_\w+', k) or v not in m['participants'] for k, v in speakers.items()):
            raise ValueError('voice mapping must explicitly identify indexed participants')
        lines = defaultdict(dict); unresolved = []
        for d, reach, _ in model.displays():
            if not reach or (d.file, d.func) != anchor:
                continue
            # Only exact actor token plus recognized presentation flags; no guesses.
            speaker = actor_token(d.speaker)
            if speaker not in speakers:
                continue
            ctx = cat.resolve(d.symbol, d.offset)
            if not ctx:
                unresolved.append(f'unresolved message at {d.line}'); continue
            char = speakers[speaker]
            lines[char][ctx] = plain(cat.text(ctx))
        profiles = []
        for char in sorted(set(speakers.values())):
            messages = lines[char]; words = [re.findall(r"[\w]+(?:'[\w]+)?", s.lower()) for s in messages.values()]
            counts = [len(w) for w in words]
            if not counts:
                unresolved.append(f'{char}: no resolved authored lines')
            profiles.append(dict(character=char, messages=sorted(messages), line_count=len(counts),
                                 words=sum(counts), mean_words=round(sum(counts)/len(counts), 2) if counts else None,
                                 short_lines=sum(n <= 5 for n in counts),
                                 repeated_lines=sorted(s for s in set(messages.values()) if s and list(messages.values()).count(s)>1),
                                 trigrams=sorted({' '.join(w[j:j+3]) for w in words for j in range(len(w)-2)})))
        overlaps = [dict(characters=[a['character'], b['character']], shared_trigrams=sorted(set(a['trigrams']) & set(b['trigrams'])))
                    for a, b in itertools.combinations(profiles, 2)]
        rows.append(dict(encounter=sample['encounter'], scene=anchor[0], function=anchor[1], profiles=profiles,
                         overlaps=overlaps, unresolved=unresolved, status='unverified' if unresolved else 'static_pass',
                         artistic_status='not_evaluated'))
    return rows


def review(plan, root=ROOT):
    root = Path(root).resolve()
    base_fields = {'schema', 'name', 'scenes', 'contracts'}
    advanced = plan.get('schema') == 2
    if set(plan) != (base_fields | {'chronology', 'voice_samples'} if advanced else base_fields) or plan['schema'] not in (1, 2) or not isinstance(plan['name'], str):
        raise ValueError('named schema-1 or schema-2 narrative contract required')
    if advanced and (not isinstance(plan['chronology'], list) or not plan['chronology'] or not isinstance(plan['voice_samples'], list)):
        raise ValueError('schema-2 requires nonempty chronology and voice sample list')
    scenes = plan['scenes']
    if not isinstance(scenes, list) or not scenes or len(set(scenes)) != len(scenes) or not all(isinstance(s, str) and Path(s).name == s and s.endswith('.c') for s in scenes):
        raise ValueError('nonempty unique scene filenames required')
    if not isinstance(plan['contracts'], list) or not plan['contracts']:
        raise ValueError('nonempty contracts required')
    paths = [root / 'games/tbs/src/scene' / s for s in scenes]
    led = root / encounter_ledger.LEDGER.relative_to(ROOT)
    beats = root / beat_validator.LEDGER
    po = root / 'games/tbs/text/en.po'
    data = json.loads(led.read_text())
    beat_data = json.loads(beats.read_text())
    # Fingerprint ledger dependencies, all headers read by C-flow, and approved files.
    inputs = {led, beats, po, *paths, *(root / 'games/tbs/include').rglob('*.h')}
    inputs.update(root / p['path'] for p in beat_data['protected'])
    inputs.update(root / 'games/tbs/src/scene' / ref['scene'] for m in data['meetings'] for ref in m['source'])
    # The C-flow reader inlines local .inc files: include those bytes in the receipt.
    pending = list(p for p in inputs if p.suffix == '.c')
    while pending:
        parent = pending.pop()
        for name in re.findall(r'^[ \t]*#include "([^"]+\.inc)"', parent.read_text(), re.M):
            inc = (parent.parent / name).resolve()
            if inc.exists() and inc not in inputs:
                inputs.add(inc); pending.append(inc)
    fingerprints = {str(p.resolve()): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(inputs)}
    errors = encounter_ledger.audit(data, root) + beat_validator.audit(beat_data, beat_validator.po_messages(po.read_text()), root)
    model = SceneModel(root, files=paths, mixed_predicates=advanced)
    cat = Catalogue(root)
    contracts = callback_review(model, cat, plan['contracts'], data)
    chronology = chronology_review(model, plan['chronology'], data) if advanced else []
    voices = voice_review(model, cat, plan['voice_samples'], data) if advanced else []
    pairs = coverage(data)
    stale = [p for p, h in fingerprints.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest() != h]
    states = {c['status'] for c in contracts + chronology + voices}
    status = 'failed' if errors or 'failed' in states else 'unverified' if stale or 'unverified' in states else 'static_pass'
    return dict(schema=plan['schema'], name=plan['name'], status=status, inputs=fingerprints, changed_inputs=stale,
                errors=errors, contracts=contracts, chronology=chronology, voice_samples=voices, pairs=pairs, indexed_encounters=len(data['meetings']),
                coverage_remaining=data['coverage_remaining'], native_status='unverified', author_acceptance='not_evaluated',
                note='Selected scene C-flow only; no global setter exclusivity, inferred chronology beyond explicit modeled markers, semantic dialogue or complete encounter coverage claim.')


def lifecycle_review(root=ROOT):
    """Declared retired-content and progression references; no baseline needed.

    This is a conservative source inventory, not a reachability proof. It
    never removes symbols, reallocates flags, or accepts narrative quality.
    """
    root = Path(root)
    plan = json.loads((root / 'docs/narrative/literary-scope.json').read_text())['lifecycle']
    tracker = json.loads((root / 'docs/ashfall-master-tracker.json').read_text())
    requirements = {}
    for entry in tracker['entries']:
        for requirement in entry['requirements']:
            if requirement['id'] in requirements:
                raise ValueError('duplicate tracker requirement: ' + requirement['id'])
            requirements[requirement['id']] = requirement['status']
    cat = Catalogue(root)
    files = sorted(p for directory in ('src', 'include')
                   for p in (root / 'games/tbs' / directory).rglob('*')
                   if p.is_file() and p.suffix in ('.c', '.inc', '.h', '.s'))
    if not any(p.suffix in ('.c', '.s') and 'src' in p.parts for p in files):
        raise ValueError('no game source files found')
    errors, findings, compatibility = [], [], []
    contracts = plan['retired_content']
    constraints = plan['dialogue_constraints']
    voice_cues = plan.get('voice_cues', [])
    if not contracts and not constraints and not voice_cues:
        raise ValueError('empty lifecycle policy')
    tracked = set()
    symbols = set()
    for contract in contracts:
        keys = contract['tracker_requirements']
        if not keys or not contract['obsolete_symbols']:
            raise ValueError('incomplete retired-content contract: ' + contract['id'])
        for key in keys:
            tracked.add(key)
            if requirements.get(key) != 'retired':
                errors.append(f'{contract["id"]}: tracker requirement {key} is not retired')
        symbols.update(contract['obsolete_symbols'] + contract['review_symbols'])
    for check in constraints:
        symbols.add(check['message'])
        if check['tracker_requirement'] not in requirements:
            errors.append(f'{check["id"]}: missing tracker requirement')
    for check in voice_cues:
        symbols.update(check['messages'])
    if any(not re.fullmatch(r'[A-Za-z_]\w*', token) for token in symbols):
        raise ValueError('invalid lifecycle source symbol')
    pattern = re.compile(r'\b(?:' + '|'.join(map(re.escape, sorted(symbols))) + r')\b')
    occurrences = defaultdict(list)
    comments = re.compile(r'/\*.*?\*/|//[^\n]*', re.S)
    for path in files:
        raw = path.read_text(errors='replace')
        code = comments.sub(lambda m: ''.join('\n' if c == '\n' else ' ' for c in m.group()), raw)
        for line, body in enumerate(code.splitlines(), 1):
            for token in set(pattern.findall(body)):
                occurrences[token].append(dict(path=str(path.relative_to(root)), line=line,
                                              source=body.strip()))
    for contract in contracts:
        for token in contract['obsolete_symbols'] + contract['review_symbols']:
            entry = dict(contract=contract['id'], symbol=token,
                         locations=occurrences[token], note=contract['note'])
            if token.startswith('Msg'):
                ctx = cat.resolve(token, 0)
                entry['catalogue_text'] = plain(cat.text(ctx)) if ctx else None
            if token in contract['obsolete_symbols'] and entry['locations']:
                findings.append(dict(kind='retired_source_reference', **entry))
            elif entry['locations'] or entry.get('catalogue_text'):
                compatibility.append(dict(kind='manual_review', **entry))
    for check in constraints:
        ctx = cat.resolve(check['message'], 0)
        if not ctx:
            errors.append(f'{check["id"]}: unresolved message {check["message"]}')
            continue
        text = ' '.join(plain(cat.text(ctx)).casefold().split())
        matches = [phrase for phrase in check['forbidden_phrases']
                   if phrase.casefold() in text]
        if matches and occurrences[check['message']]:
            findings.append(dict(kind='obsolete_progression_hint', contract=check['id'],
                                 symbol=check['message'], matches=matches,
                                 catalogue_text=plain(cat.text(ctx)),
                                 locations=occurrences[check['message']], note=check['note']))
    for check in voice_cues:
        texts = {}
        for token in check['messages']:
            ctx = cat.resolve(token, 0)
            if not ctx:
                errors.append(f'{check["id"]}: unresolved voice message {token}')
            elif occurrences[token]:
                texts[token] = ' '.join(plain(cat.text(ctx)).split())
        for phrase in check['phrases']:
            cue = re.compile(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', re.I)
            matches = [dict(symbol=token, text=text, locations=occurrences[token])
                       for token, text in texts.items() if cue.search(text)]
            if len(matches) >= check['minimum_messages']:
                compatibility.append(dict(kind='repeated_voice_cue', contract=check['id'],
                                          character=check['character'], phrase=phrase,
                                          matches=matches, note=check['note']))
    uncovered = sorted(key for key, state in requirements.items()
                       if state == 'retired' and key not in tracked)
    if uncovered:
        errors.append('retired requirements missing lifecycle policy: ' + ', '.join(uncovered))
    return dict(status='failed' if errors or findings else 'static_inventory_pass',
                errors=errors, findings=findings, review=compatibility,
                unregistered_retired_requirements=uncovered,
                source_files=len(files), native_status='unverified',
                literary_acceptance='not_evaluated',
                note='Only declared symbols and phrases; source references are not runtime reachability. '
                     'Unregistered retirements and shared-save references require review.')


def lifecycle_main(argv):
    p = argparse.ArgumentParser(description=lifecycle_review.__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--root', type=Path, default=ROOT)
    a = p.parse_args(argv)
    try:
        result = lifecycle_review(a.root)
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = dict(status='failed', errors=[str(error)], native_status='unverified')
    a.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(result['status'])
    return int(result['status'] == 'failed')


def main():
    if len(sys.argv)>1 and sys.argv[1]=='lifecycle':
        return lifecycle_main(sys.argv[2:])
    # Preserve the schema-1/2 contract CLI and add explicit literary subcommands.
    if len(sys.argv)>1 and sys.argv[1]=='pagination':
        from literary.pagination import main as pagination_main
        return pagination_main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='dialogue-contract':
        from literary.dialogue_contract import main as contract_main
        return contract_main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='trace':
        from literary.trace import main as trace_main
        return trace_main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1] in {'audit','voice','conversation','repetition','emotion','exposition','continuity','pacing','payoff','choices','compare','dramatic','review','gate','timeline','speech'}:
        from literary.review import main as literary_main
        return literary_main(sys.argv[1:])
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan', type=Path); p.add_argument('--out', type=Path)
    a = p.parse_args()
    try:
        result = review(json.loads(a.plan.read_text()))
    except (OSError, ValueError, KeyError, TypeError) as e:
        result = dict(status='unverified', reason=str(e))
    body = json.dumps(result, indent=2) + '\n'
    if a.out:
        a.out.write_text(body)
    else:
        print(body, end='')
    return {'static_pass': 0, 'failed': 1, 'unverified': 2}[result['status']]


if __name__ == '__main__':
    raise SystemExit(main())

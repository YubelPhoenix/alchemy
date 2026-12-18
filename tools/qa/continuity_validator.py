#!/usr/bin/env python3
"""Narrative continuity analyzer: builds the narrative record from the shipped text and scene code, and flags
possible contradictions for HUMAN REVIEW. It never rewrites text or makes a creative decision.

    python3 tools/qa/continuity_validator.py report [--out DIR]     # full record: timelines, gaps, threads, rules
    python3 tools/qa/continuity_validator.py check  [--base REV]    # only text changed since REV (before/after writing)

Sources, all read from the repository: games/tbs/text/en.po (the materialized shipped catalogue), the scene
sources (which messages, sprites and flags each scene uses), docs/ashfall-canon-registry.json (characters,
protected material, retired terms, approved decisions) and the campaign order from campaign_validator.py.

Rules (each hit is a review item, not an error, unless it changes protected text, which check_heart_canon.py
already refuses):
  retired     a retired term from canon section 4 appears in player text
  karis       the Vengeful Wraith is named Karis to the player (canon: never named Karis)
  empyror     ???'s concealed identity (Empyror / High Empyror) is stated in player text
  chalice     Heart is called Chalice in player text (canon uses her Japanese name, Heart)
  heart-isaac Heart blames Isaac for her disfigurement (canon: her hatred concerns Matthew)
  sarah-kin   Sarah's family relationship to Sheba is asserted (canon: never asserted)
  alex        Alex physically appears in Sol Sanctum or Mercury Lighthouse Aerie (retired)
  ashjenna-superboss-anchor  Ash Jenna’s permanent optional superboss loses its established Vale return/trigger
  vanilla-mix a scene mixes rewritten Ashfall dialogue with untouched vanilla lines (tone review)
  gap         an original character is absent for many consecutive mandatory segments
  unread      a character consequence flag is set and never read again (development that never carries forward)
"""
import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import campaign_validator as cv  # noqa: E402

REGISTRY = ROOT / 'docs/ashfall-canon-registry.json'
PO = 'games/tbs/text/en.po'
CHAR = {
    'aja': dict(ctx=r'Aja(?![a-z])', text=r'\bAja\b', sprite=r'SPRITE_\w*AJA\b|SPRITE_ALDERWATCH_AJA'),
    'ash-jenna': dict(ctx=r'AshJenna', text=r'\bAsh Jenna\b', sprite=r'SPRITE_ASH_JENNA'),
    'kegare': dict(ctx=r'Kegare', text=r'\bKegare\b', sprite=r'SPRITE_KEGARE'),
    'sarah': dict(ctx=r'Sarah', text=r'\bSarah\b', sprite=r'SPRITE_SARAH'),
    'heart': dict(ctx=r'(?:^MsgHeart|DarkHeart|Weyard\w*Heart|Survey\w*Heart|JezeraHeart)',
                  text=r'^(?:\?\?\? )?Heart:|\bHeart\b(?! of)', sprite=r'\bSPRITE_\w*HEART\w*\b',
                  actor=r'\b(?:[A-Z0-9]+_)*ACTOR_(?:[A-Z0-9]+_)*HEART(?:_[A-Z0-9]+)*\b'),
    'mystery': dict(ctx=r'(Dark|Weyard\w*|PartyJoin|Rift\w*)Mystery|Mystery(Leader|Enraged|Survey)', text=r'(?!x)x',
                    sprite=r'\bSPRITE_MYSTERY_LEADER\b',
                    actor=r'\b(?:[A-Z0-9]+_)*ACTOR_(?:[A-Z0-9]+_)*MYSTERY(?:_[A-Z0-9]+)*\b'),
    'jezera': dict(ctx=r'^MsgJezera|^MsgMoonlight(?:FirstAttack|(?:Bilibin|Veylan|Tolbi|Gate|Lalivero)\w*Visitor|VisitorReturn|Veylan(?:Isaac|Reply|Choice|Decline)|GateHeal)',
                   text=r'(?!x)x', sprite=r'\bSPRITE_MOONLIGHT_BURGUNDY\b',
                   actor=r'\b(?:[A-Z0-9]+_)*ACTOR_(?:[A-Z0-9]+_)*BURGUNDY(?:_[A-Z0-9]+)*\b'),
    'wraith': dict(ctx=r'Wraith|Karis', text=r'\bWraith\b', sprite=r'SPRITE_\w*(WRAITH|KARIS)\w*'),
}
# dark_story TSVs that hold a character's dialogue, by file name.
CHAR_TSV = {'ash-jenna': r'ash_jenna|_jenna', 'kegare': r'kegare', 'sarah': r'sarah', 'heart': r'heart',
            'mystery': r'mystery', 'wraith': r'karis|wraith', 'aja': r'(^|_)aja'}
# Area words in message contexts and TSV names -> story position (mandatory segment or original location).
AREA = (('vale', 'vale'), ('sanctum', 'sol'), ('sol', 'sol'), ('vault', 'vault'), ('goma', 'goma'), ('bilibin', 'bilibin'),
        ('mccoy', 'bilibin'), ('kolima', 'tret'), ('tret', 'tret'), ('imil', 'mercury'), ('mercury', 'mercury'),
        ('fuchin', 'fuchin'), ('xian', 'fuchin'), ('mogall', 'mogall'), ('altin', 'altin'), ('lamakan', 'lamakan'),
        ('kalay', 'kalay'), ('hammet', 'kalay'), ('tolbi', 'tolbi'), ('colosso', 'tolbi'), ('palace', 'tolbi'),
        ('altmiller', 'altmiller'), ('babi', 'babi'), ('suhalla', 'gondowan'), ('gondowan', 'gondowan'),
        ('execution', 'gondowan'), ('lalivero', 'lalivero'), ('venus', 'venus'), ('rift', 'rift'), ('umbral', 'rift'),
        ('alderwatch', 'alderwatch'), ('survey', 'survey'), ('gaol', 'gaol'), ('veylan', 'maritime-e3'))


def area_of(name):
    low = re.sub(r'([a-z])([A-Z])', r'\1_\2', name).lower()
    for word, row in AREA:
        if re.search(rf'(^|_|msg){word}', low):
            return row
    return None


def tsv_index():
    """context -> (characters from the TSV's name, area from the TSV's name)."""
    out = {}
    for t in sorted((ROOT / 'tools/dark_story').glob('*.tsv')):
        chars = {c for c, pat in CHAR_TSV.items() if re.search(pat, t.stem)}
        area = area_of(t.stem.split('_', 1)[-1])
        for line in t.read_text(errors='replace').splitlines():
            cols = line.split('\t')
            if len(cols) >= 3 and cols[1].startswith('Msg'):
                out[cols[1]] = (chars, area)
    return out


OPTIONAL = (('alderwatch', ('alderwatch',)), ('waystation', ('northroad',)), ('gaol', ('gaol',)),
            ('survey', ('survey_',)), ('rift', ('umbral_rift', 'crossbone_isle')), ('maritime-e3', ('quest_veylan',)),
            ('side-areas', ('lunpa', 'west_lunpa_cave', 'vault_cave', 'tunnel_ruins')))


def git(*args):
    r = subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


def parse_po(text):
    out = {}
    for ctx, mid, body in re.findall(r'msgctxt "([^"]+)"\nmsgid "(\d+)"\nmsgstr ((?:"(?:[^"\\]|\\.)*"\n?)+)', text):
        out[ctx] = (mid, ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', body)).replace('\\n', '\n'))
    return out


def plain(s):
    return re.sub(r'\{[^}]*\}', ' ', s).replace('\n', ' ')


def characters_in(ctx, text):
    return {c for c, p in CHAR.items() if re.search(p['ctx'], ctx) or re.search(p['text'], plain(text).strip(), re.M)}


RULES = (
    ('karis', lambda c, t: re.search(r'\bKaris\b', t), 'the Vengeful Wraith must not be named Karis to the player'),
    ('empyror', lambda c, t: re.search(r'\bEmpyror\b', t), '???\'s concealed identity: check this does not reveal it'),
    ('chalice', lambda c, t: re.search(r'\bChalice\b', t), 'Heart is called Chalice in player text'),
    ('heart-isaac', lambda c, t: 'heart' in characters_in(c, t) and re.search(r'\bIsaac\b', t)
     and re.search(r'scar|face|disfigur|burn', t, re.I), 'Heart\'s hatred concerns Matthew, not an act by Isaac'),
    ('sarah-kin', lambda c, t: 'sarah' in characters_in(c, t) and re.search(r'\bSheba\b', t)
     and re.search(r'\b(sister|daughter|mother|niece|cousin|aunt|my family|blood)\b', t, re.I),
     'Sarah\'s relationship to Sheba must not be asserted'),
)


def rule_hits(ctx, text, retired):
    t = plain(text)
    hits = [(name, why) for name, test, why in RULES if test(ctx, t)]
    hits += [('retired', f'retired term {term!r} (canon section 4)') for term in retired
             if re.search(rf'\b{re.escape(term)}\b', t)]
    return hits


def scene_index():
    """Scene file -> (segment, messages it names, sprites, flags)."""
    order = {row: i for i, (row, _) in enumerate(cv.SEGMENTS)}
    owner = {}
    for row, prefixes in cv.SEGMENTS + OPTIONAL:
        for p in cv.segment_files(prefixes):
            owner.setdefault(p, row)
    # Xian is on the Mogall-to-Altin leg; use this regional bucket without
    # changing the mandatory campaign validator or implying every visit is earned.
    owner.setdefault(cv.SCENES / 'xian.c', 'mogall')
    out = {}
    for p in sorted(cv.SCENES.iterdir()):
        if p.suffix not in ('.c', '.inc'):
            continue
        text = cv.strip_comments(p.read_text(errors='replace'))
        out[p.name] = dict(segment=owner.get(p), order=order.get(owner.get(p)), messages=set(cv.MSG.findall(text)),
                           sprites={c for c, d in CHAR.items() if re.search(d['sprite'], text)},
                           actors={c for c, d in CHAR.items() if d.get('actor') and re.search(d['actor'], text)}, text=text)
    return out


def ash_jenna_vale_anchor_present(source):
    """Check the known Vale trigger and post-battle anchor; not a native acceptance test."""
    return all(re.search(pattern, source) for pattern in (
        r'\bFLAG_DARK_ASH_VALE_FOUGHT\s*,\s*EVENT\(Vale_TalkToAshJenna\)',
        r'Event_SetAfterBattleDestination\(\(s32\)&SceneId_Vale,\s*VALE_FROM_ASH_JENNA\)',
        r'\bFLAG_DARK_ASH_VALE_PENDING\b',
    ))


def analyse():
    reg = json.loads(REGISTRY.read_text())
    po = parse_po((ROOT / PO).read_text())
    vanilla = parse_po(git('show', f'{cv.VANILLA}:{PO}'))
    scenes = scene_index()
    retired = reg.get('retired_terms', [])
    findings = []

    def find(rule, subject, row, text, severity='review'):
        findings.append(dict(id=f'NARRATIVE-{rule}-{subject}', rule=rule, row=row, severity=severity, evidence='static',
                             text=text))

    # Timelines: where each character speaks, is spoken of, or stands. A message is placed by the scene code that
    # names it, else by the area in its context or its TSV's name (many lines are invoked by number, not name).
    tsv = tsv_index()
    order = {row: i for i, (row, _) in enumerate(cv.SEGMENTS)}
    placed = defaultdict(set)
    for name, sc in scenes.items():
        for m in sc['messages']:
            placed[m].add((sc['segment'], name))
    by_place = defaultdict(lambda: defaultdict(list))
    for ctx, (mid, text) in po.items():
        chars = characters_in(ctx, text) | tsv.get(ctx, (set(), None))[0]
        if not chars:
            continue
        places = placed.get(ctx) or {(tsv.get(ctx, (None, None))[1] or area_of(ctx), None)}
        for c in chars:
            for seg, scene in places:
                by_place[c][(seg, scene)].append(ctx)
    for name, sc in scenes.items():
        for c in sc['sprites'] | sc['actors']:
            by_place[c].setdefault((sc['segment'], name), [])
    timeline = defaultdict(list)
    for c, places in by_place.items():
        for (seg, scene), ctxs in places.items():
            sprite = bool(scene) and c in scenes[scene]['sprites']
            timeline[c].append(dict(scene=scene, segment=seg, order=order.get(seg), sprite=sprite,
                                    actor_reference=bool(scene) and c in scenes[scene]['actors'],
                                    messages=sorted(po[m][0] for m in ctxs)[:40], contexts=sorted(ctxs)[:8], count=len(ctxs)))
        timeline[c].sort(key=lambda e: (e['order'] is None, e['order'] if e['order'] is not None else 99,
                                        e['segment'] or '', e['scene'] or ''))
    # Gaps across mandatory-region source associations, not guaranteed witnessed appearances.
    # Text-only associations remain useful context, but do not fill a source coverage gap.
    n = len(cv.SEGMENTS)
    for c, entries in timeline.items():
        seen = sorted({e['order'] for e in entries if e['order'] is not None and e['scene']})
        if c == 'wraith' or not seen:
            continue
        for a, b in zip(seen, seen[1:]):
            if b - a > 4:
                find('gap', f'{c}-{cv.SEGMENTS[a][0]}-{cv.SEGMENTS[b][0]}', c,
                     f'{c} has no recognized scene-source association in {b - a - 1} mandatory-region segments between {cv.SEGMENTS[a][0]} and {cv.SEGMENTS[b][0]}')
        if seen[0] > 6:
            find('gap', f'{c}-late-start', c, f'{c} first recognized mandatory-region scene source at {cv.SEGMENTS[seen[0]][0]}')
    # Rules over every player-facing message.
    for ctx, (mid, text) in po.items():
        for rule, why in rule_hits(ctx, text, retired):
            find(rule, mid, next(iter(characters_in(ctx, text)), None), f'{mid} {ctx}: {why}: "{plain(text)[:90]}"')
    # Retired physical appearances.
    for name, s in scenes.items():
        if (name.startswith('sol_sanctum_') or name.startswith('mercury_lighthouse_aerie')) and 'SPRITE_ALEX' in s['text']:
            find('alex', name, 'sol' if name.startswith('sol') else 'mercury',
                 f'{name} places SPRITE_ALEX: canon retires Alex appearing in Sol Sanctum and Mercury Aerie (check it is not the '
                 f'retired cameo)')
    # Author clarification (Pass 457): Vale is the permanent optional superboss
    # location, not a prohibition on her established appearances elsewhere.
    # Suhalla is a distinct ordinary optional battle, not a relocated superboss.
    vale = scenes.get('vale.c', {}).get('text', '')
    if not ash_jenna_vale_anchor_present(vale):
        find('ashjenna-superboss-anchor', 'superboss-anchor', 'ash-jenna',
             'Vale optional superboss trigger or return anchor missing; investigate before release.')
    # Mixed tone: rewritten and untouched vanilla dialogue in one scene.
    for name, s in scenes.items():
        msgs = [m for m in s['messages'] if m in po and m in vanilla]
        same = [m for m in msgs if po[m][1] == vanilla[m][1]]
        if len(msgs) >= 10 and same and len(same) / len(msgs) >= 0.15 and len(same) < len(msgs):
            find('vanilla-mix', name, s['segment'], f'{name}: {len(same)} of {len(msgs)} vanilla messages untouched beside '
                                                    f'rewritten ones (e.g. {", ".join(sorted(same)[:3])})', 'minor')
    # Consequences that never carry forward, for character flags.
    camp = cv.analyse()
    for f in camp['findings']:
        if f['id'].startswith('CAMPAIGN-UNREAD-') and f['row'] in CHAR:
            find('unread', f['id'].split('-', 2)[2], f['row'], f['text'], 'minor')
    return dict(timeline=timeline, findings=findings, characters=list(CHAR), protected_lists=[
        p for c in reg['original_characters'] + reg['separate_assignments'] for p in c.get('protected', [])])


def report_md(res):
    md = ['# Narrative continuity record (generated from source)', '',
          'Generated by tools/qa/continuity_validator.py from en.po and the scene code. Every finding is for human '
          'review; nothing here is a creative decision. Heart (heart) and the High Empyror (mystery/???) are distinct. '
          'Jezera is developer-only. Source references, optional visits and mentions are not guaranteed encounters.', '']
    for c in res['characters']:
        entries = res['timeline'].get(c, [])
        md += [f'## {dict(mystery="??? (High Empyror)", heart="Heart", jezera="Jezera").get(c, c)}', '']
        if not entries:
            md += ['- no appearance found in scene code', '']
            continue
        for e in entries:
            where = e['segment'] or 'unplaced'
            md.append(f'- {where} / {e["scene"] or "text only"}: {"sprite, " if e["sprite"] else ""}{"actor reference, " if e["actor_reference"] else ""}{e["count"]} messages '
                      f'({", ".join(e["contexts"][:4])}{"..." if e["count"] > 4 else ""})')
        md.append('')
    by_rule = defaultdict(list)
    for f in res['findings']:
        by_rule[f['rule']].append(f)
    md += ['## Review items by rule', '']
    for rule, fs in sorted(by_rule.items(), key=lambda kv: (kv[0] in ('vanilla-mix', 'unread'), kv[0])):
        md.append(f'### {rule} ({len(fs)})')
        md += [f'- `{f["id"]}`: {f["text"]}' for f in fs[:25]]
        if len(fs) > 25:
            md.append(f'- ... {len(fs) - 25} more in continuity.json')
        md.append('')
    return '\n'.join(md) + '\n'


def check(base):
    """Before/after writing story text: rule hits in messages new or changed since base."""
    reg = json.loads(REGISTRY.read_text())
    old, new = parse_po(git('show', f'{base}:{PO}')), parse_po((ROOT / PO).read_text())
    items = []
    for ctx, (mid, text) in new.items():
        if ctx in old and old[ctx][1] == text:
            continue
        for rule, why in rule_hits(ctx, text, reg.get('retired_terms', [])):
            items.append(f'{mid} {ctx} [{rule}]: {why}')
        chars = characters_in(ctx, text)
        for c in reg['original_characters']:
            if c['id'] in chars and not c.get('canon_heading'):
                items.append(f'{mid} {ctx}: writes {c["name"]}, who has no approved canon entry yet ({c.get("canon_gap", "")[:60]})')
    removed = [ctx for ctx in old if ctx not in new]
    return items, removed


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('report'); a.add_argument('--out', type=Path, default=ROOT / 'out/validators')
    a = sub.add_parser('check'); a.add_argument('--base', default='HEAD')
    args = p.parse_args(argv)
    if args.cmd == 'report':
        res = analyse()
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / 'continuity.json').write_text(json.dumps(res, indent=1, default=sorted) + '\n')
        (args.out / 'continuity.md').write_text(report_md(res))
        counts = defaultdict(int)
        for f in res['findings']:
            counts[f['rule']] += 1
        print(f'review items by rule: {dict(counts)}; {args.out / "continuity.md"}')
        return 0
    items, removed = check(args.base)
    for i in items:
        print('REVIEW: ' + i)
    for r in removed:
        print('ERROR: message removed: ' + r)
    print(f'{len(items)} review items, {len(removed)} removed messages since {args.base}')
    return 1 if removed else 0


if __name__ == '__main__':
    sys.exit(main())

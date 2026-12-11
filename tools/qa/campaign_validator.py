#!/usr/bin/env python3
"""Mandatory campaign validator: static, from source. Never claims gameplay acceptance.

    python3 tools/qa/campaign_validator.py [--json OUT] [--markdown OUT]

For every mandatory campaign segment, in story order, read from the scene sources (comments removed):

- Ashfall flags (defined in flags.h now but not in the vanilla baseline): where each is set, cleared and read.
  A flag read but never set anywhere in the game is a dead branch or softlock candidate; a pending flag that is
  never cleared can strand a save; a flag set and never read is a consequence that never carries forward; a
  flag read in a segment but set only in a later one is a return-visit dependency to verify natively.
- Divergence from vanilla Golden Sun: source lines changed against the latest pure upstream commit, and how many of
  the messages the segment's code names now differ from the baseline text.
- The six original characters (and the Vengeful Wraith): where their names occur in each segment's code.
- Native evidence state, from the tracker rows that own the segment.

Findings carry stable ids (CAMPAIGN-<kind>-<subject>) so tracker rows can reference them in audit.tool_findings;
pass_gate.py reports critical findings no row references. Static evidence only: a native run is still needed
to confirm a softlock or a route.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VANILLA = '09c1b067e4'     # vanilla English text baseline (the one docs/ashfall-pass*-vanilla-revisions.json use)
UPSTREAM = '549b1dfb05'    # latest pure upstream Alchemy commit in Ashfall's history: vanilla code, current form
SRC = ROOT / 'games/tbs/src'
SCENES = SRC / 'scene'
FLAGS_H = 'games/tbs/include/flags.h'
PO = 'games/tbs/text/en.po'
TRACKER = ROOT / 'docs/ashfall-master-tracker.json'

# Story order of the mandatory campaign: (tracker row, scene file prefixes).
SEGMENTS = (
    ('vale', ('vale', 'vale_')), ('sol', ('sol_sanctum_',)), ('vault', ('vault',)), ('goma', ('goma_cave_',)),
    ('bilibin', ('bilibin', 'mccoy_palace')), ('tret', ('kolima', 'tret_tree_branch')),
    ('mercury', ('imil', 'mercury_lighthouse')), ('fuchin', ('fuchin_temple', 'imil_fuchin_falls')),
    ('mogall', ('mogall_forest',)), ('altin', ('altin',)), ('lamakan', ('lamakan_desert',)),
    ('kalay', ('kalay',)), ('tolbi', ('tolbi', 'colosseum_')), ('altmiller', ('altmiller_cave',)),
    ('babi', ('babi_',)), ('gondowan', ('gondowan_cave', 'suhalla')), ('lalivero', ('lalivero',)),
    ('venus', ('venus_lighthouse',)),
)
CHARACTERS = {
    'aja': r'\bAja\w*|\bAJA_\w+', 'ash-jenna': r'AshJenna\w*|ASH_JENNA\w*', 'kegare': r'Kegare\w*|KEGARE\w*',
    'sarah': r'\bSarah\w*|\bSARAH\w*', 'heart': r'\bHeart\w*|\bHEART\w*', 'mystery': r'Mystery\w*|MYSTERY\w*',
    'wraith': r'Wraith\w*|WRAITH\w*|\bKaris\w*',
}
SET = re.compile(r'(?:GameFlag_Set\w*|Event_SetFlag)\s*\(\s*(FLAG_\w+)')
CLEAR = re.compile(r'(?:GameFlag_Clear\w*|Event_ClearFlag)\s*\(\s*(FLAG_\w+)')
ANY = re.compile(r'\bFLAG_[A-Z0-9_]+\b')
MSG = re.compile(r'\bMsg[A-Z]\w+')
TOKEN = re.compile(r'[A-Za-z_]\w*|[(){};]')
READERS = {'GameFlag_Get', 'GameFlag_GetFar', 'Event_GetFlag', 'IF_FLAG_SET', 'IF_FLAG_CLEAR', 'IF_FLAG', 'FLAG_DJINNI_HIDING', 'if', 'while',
           'switch', 'return', 'sizeof', 'GameFlag_Set', 'GameFlag_Clear', 'Event_SetFlag', 'Event_ClearFlag'}


def flags_passed_to_helpers(text):
    """Flags handed to a function other than a plain reader: the helper may set them (Read(FLAG, msg) in gaol.c,
    a battle helper given its done flag). Innermost enclosing call decides."""
    out, stack, prev = set(), [], None
    for tok in TOKEN.findall(text):
        if tok == '(':
            stack.append(prev if prev and prev not in ('(', ')', '{', '}', ';') else None)
        elif tok == ')':
            if stack:
                stack.pop()
        elif tok in ('{', '}', ';'):
            stack.clear() if tok != '{' else None
        elif tok.startswith('FLAG_') and stack and stack[-1] and stack[-1] not in READERS and not stack[-1].startswith('FLAG_'):
            out.add(tok)
        elif tok.startswith('FLAG_') and not stack:
            out.add(tok)   # inside an initializer list handed to a generic handler (a battle or report helper)
        prev = tok
    # Indirect setters: a flag stored in a variable (flag = FLAG_X; GameFlag_Set(flag)), and table rows the engine
    # writes back (chests: EXAMINE_CHEST / FIND_ITEM rows set their flag when opened).
    out |= set(re.findall(r'[^=!<>]=\s*(FLAG_\w+)\s*;', text))
    for row in re.findall(r'\{[^{}]*\}', text):
        if 'EXAMINE_CHEST' in row or 'FIND_ITEM' in row:
            out |= set(ANY.findall(row))
    return out


def git(*args):
    r = subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


# Rows for flags used outside the mandatory segments, by name.
FLAG_OWNERS = (('ASHFALL_NAVAL', 'maritime-e1'), ('VEYLAN', 'maritime-e3'), ('SURVEY', 'survey'), ('GAOL', 'gaol'),
               ('BLACKMERE', 'blackmere'), ('MOURNHOLLOW', 'mournhollow'), ('OSSUARY', 'ossuary'), ('PARISH', 'parish'),
               ('RIFT', 'rift'), ('UMBRAL', 'rift'), ('ALDERWATCH', 'alderwatch'), ('VEILREST', 'veilrest'),
               ('WAYSTATION', 'waystation'), ('NORTHROAD', 'waystation'), ('AQUEDUCT', 'aqueduct'),
               ('DARK_SARAH', 'sarah'), ('DARK_MYSTERY', 'mystery'), ('HEART', 'heart'), ('KEGARE', 'kegare'),
               ('ASH_JENNA', 'ash-jenna'), ('AJA', 'aja'), ('WRAITH', 'wraith'), ('KARIS', 'wraith'))


def flag_owner(flag, segment):
    if segment and (flag.startswith(f'FLAG_{segment.upper()}_') or flag.startswith(f'FLAG_WEYARD_{segment.upper()}_')):
        return segment
    for key, row in FLAG_OWNERS:
        if key in flag:
            return row
    return segment


def strip_comments(text):
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    return re.sub(r'//[^\n]*', '', text)


def flag_names(text):
    return dict(re.findall(r'^#define\s+(FLAG_\w+)\s+(\S+)', text, re.M))


def parse_po(text):
    out, ctx, mid, field, cur = {}, None, None, None, {}
    for line in text.splitlines() + ['']:
        if not line.strip():
            if cur.get('msgctxt'):
                out[cur['msgctxt']] = (cur.get('msgid', ''), cur.get('msgstr', ''))
            cur, field = {}, None
            continue
        m = re.match(r'^(msgctxt|msgid|msgstr) "(.*)"$', line)
        if m:
            field = m.group(1); cur[field] = m.group(2)
        elif line.startswith('"') and field:
            cur[field] += line[1:-1]
    return out


def segment_files(prefixes):
    out = []
    for p in sorted(SCENES.iterdir()):
        if p.suffix in ('.c', '.inc', '.h') and any(p.name == f'{x}.c' or p.name.startswith(x) for x in prefixes):
            out.append(p)
    return out


def changed_lines(path):
    rel = str(path.relative_to(ROOT))
    if subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-e', f'{UPSTREAM}:{rel}'], capture_output=True).returncode:
        return None, len(path.read_text(errors='replace').splitlines())   # new in Ashfall
    stat = git('diff', '--numstat', UPSTREAM, '--', rel).split()
    total = len(path.read_text(errors='replace').splitlines())
    return (int(stat[0]) + int(stat[1]) if stat and stat[0].isdigit() else 0), total


def analyse():
    flags_now = flag_names((ROOT / FLAGS_H).read_text())
    flags_vanilla = flag_names(git('show', f'{UPSTREAM}:{FLAGS_H}'))
    ashfall_flags = {f for f in flags_now if f not in flags_vanilla}
    uses = defaultdict(lambda: dict(set=set(), clear=set(), read=set(), passed=set()))
    owner_of = {}
    for row, prefixes in SEGMENTS:
        for p in segment_files(prefixes):
            owner_of[p] = row
    # Headers too: setters inside macros (SARAH_START_BATTLE in include/sarah_fight.h) count where they are written.
    INCLUDE = ROOT / 'games/tbs/include'
    files = list(SRC.rglob('*.c')) + list(SRC.rglob('*.inc')) + list(SRC.rglob('*.h')) + list(SRC.rglob('*.s'))
    files += [p for p in INCLUDE.rglob('*.h') if p.name != 'flags.h']
    for p in sorted(files):
        text = strip_comments(p.read_text(errors='replace'))
        where = owner_of.get(p, 'elsewhere:' + str(p.relative_to(SRC if SRC in p.parents else ROOT)))
        sets, clears = set(SET.findall(text)), set(CLEAR.findall(text))
        for f in sets: uses[f]['set'].add(where)
        for f in clears: uses[f]['clear'].add(where)
        # Every other mention is a read: conditions, trigger tables, macros.
        rest = CLEAR.sub(' ', SET.sub(' ', text))
        for f in set(ANY.findall(rest)):
            uses[f]['read'].add(where)
        for f in flags_passed_to_helpers(rest):
            uses[f]['passed'].add(where)
    po_now, po_vanilla = parse_po((ROOT / PO).read_text()), parse_po(git('show', f'{VANILLA}:{PO}'))
    rows = {r['id']: r for r in json.loads(TRACKER.read_text())['entries']}
    # Flags a row records as intentionally disabled experiments (audit.experimental_flags): reported, never as defects.
    experimental = {f: r['id'] for r in rows.values() for f in (r.get('audit') or {}).get('experimental_flags', [])}
    order = {row: i for i, (row, _) in enumerate(SEGMENTS)}
    findings, segments = [], []

    def find(kind, subject, row, severity, text):
        findings.append(dict(id=f'CAMPAIGN-{kind}-{subject}', row=row, severity=severity, evidence='static', text=text))

    for row, prefixes in SEGMENTS:
        files = segment_files(prefixes)
        churn = total = 0
        new_files, chars, msgs = [], defaultdict(set), set()
        defeat = 0
        for p in files:
            c, t = changed_lines(p)
            total += t
            if c is None:
                new_files.append(p.name); churn += t
            else:
                churn += min(c, t)
            text = strip_comments(p.read_text(errors='replace'))
            for ident, pat in CHARACTERS.items():
                hits = set(re.findall(pat, text))
                if hits:
                    chars[ident].update(sorted(hits)[:4])
            msgs |= set(MSG.findall(text))
            defeat += len(re.findall(r'[Dd]efeat|DEFEAT', text))
        named = [m for m in msgs if m in po_now]
        revised = [m for m in named if m in po_vanilla and po_now[m][1] != po_vanilla[m][1]]
        added = [m for m in named if m not in po_vanilla]
        code_share = churn / total if total else 0
        text_share = (len(revised) + len(added)) / len(named) if named else 0
        r = rows.get(row, {})
        a = r.get('audit', {})
        seg = dict(row=row, order=order[row], files=[p.name for p in files], new_files=new_files, lines=total,
                   changed_lines=churn, code_share=round(code_share, 3), messages=len(named), revised_messages=len(revised),
                   added_messages=len(added), text_share=round(text_share, 3), characters={k: sorted(v) for k, v in chars.items()},
                   defeat_mentions=defeat, classification=a.get('classification'), evidence=r.get('evidence_level'),
                   implementation_pass=a.get('last_implementation_pass'), native_failures=len(a.get('open_native_failures', [])))
        segments.append(seg)
        if not files:
            find('NOSOURCE', row, row, 'critical', f'{row}: no scene source matched {prefixes}')
            continue
        if code_share < 0.05:
            find('VANILLA', row, row, 'major', f'{row}: mechanics substantially vanilla ({churn}/{total} lines changed); '
                                             f'divergence is mostly text ({len(revised) + len(added)}/{len(named)} messages)')
        elif code_share < 0.15:
            find('LIGHT', row, row, 'minor', f'{row}: light divergence ({code_share:.0%} of lines, {text_share:.0%} of messages)')
        lead = {k for k in chars if k != 'wraith'}
        if not lead:
            find('NOCHAR', row, row, 'minor', f'{row}: no original character appears in this mandatory segment\'s code')

    for f in sorted(ashfall_flags):
        u = uses.get(f)
        if not u:
            continue
        segs = sorted({w for k in ('set', 'clear', 'read') for w in u[k] if w in order}, key=order.get)
        row = flag_owner(f, segs[0] if segs else None)
        if f in experimental and u['read'] and not u['set']:
            find('EXPERIMENTAL', f, experimental[f], 'minor', f'{f} is never set: an intentionally disabled experiment recorded '
                                                             f'on {experimental[f]} (unfinished feature, not a progression defect)')
        elif u['read'] and not u['set'] and u['passed']:
            find('HELPERSET', f, row, 'minor', f'{f} is never set directly; it is passed to a helper in '
                                              f'{", ".join(sorted(u["passed"])[:3])} that may set it: confirm by reading the helper')
        elif u['read'] and not u['set']:
            find('NEVERSET', f, row, 'critical' if row else 'major',
                 f'{f} is read ({", ".join(sorted(u["read"])[:4])}) but never set anywhere: dead branch or softlock candidate')
        if f.endswith('_PENDING') and u['set'] and not u['clear']:
            find('PENDING', f, row, 'major', f'{f} is set ({", ".join(sorted(u["set"])[:3])}) but never cleared: a save can stay pending')
        if u['set'] and not u['read']:
            find('UNREAD', f, row, 'minor', f'{f} is set but never read: its consequence never carries forward')
        set_at = [order[w] for w in u['set'] if w in order]
        for w in u['read']:
            if w in order and set_at and min(set_at) > order[w] and not (u['set'] & {w}):
                later = SEGMENTS[min(set_at)][0]
                find('RETURN', f'{f}-{w}', w, 'minor', f'{f} read in {w} but first set later in {later}: return-visit '
                                                      f'dependency, verify natively')
    return dict(baseline=VANILLA, segments=segments, findings=findings,
                ashfall_flags=len(ashfall_flags))


def roadmap(result):
    """Ranked campaign improvements: what the evidence says to fix or deepen first. Candidates, not decisions."""
    sev = {'critical': 30, 'major': 10, 'minor': 1}
    by_row = defaultdict(list)
    for f in result['findings']:
        by_row[f['row']].append(f)
    items = []
    segs = result['segments']
    for i, s in enumerate(segs):
        score = sum(sev[f['severity']] for f in by_row[s['row']] if f['id'].split('-')[1] in ('NEVERSET', 'PENDING', 'VANILLA'))
        score += 15 * s['native_failures'] + (10 if not s['characters'] else 0)
        score += (456 - (s['implementation_pass'] or 359)) // 10
        why = [f['text'] for f in by_row[s['row']] if f['severity'] != 'minor']
        if s['native_failures']:
            why.append(f'{s["native_failures"]} open native failure(s)')
        # Characters already established on both sides of a segment without them: integration candidates.
        if not {c for c in s['characters'] if c != 'wraith'}:
            before = {c for x in segs[:i] for c in x['characters']}
            after = {c for x in segs[i + 1:] for c in x['characters']}
            both = sorted((before & after) - {'wraith'})
            if both:
                why.append('original characters established before and after but absent here: ' + ', '.join(both)
                           + ' (integration candidate for author review, not a decision)')
        items.append(dict(row=s['row'], score=score, why=why))
    seg_rows = {s['row'] for s in segs}
    for row, fs in by_row.items():
        bad = [f for f in fs if f['severity'] in ('critical', 'major') and row not in seg_rows]
        if bad:
            items.append(dict(row=row or 'unowned', score=sum(sev[f['severity']] for f in bad), why=[f['text'] for f in bad]))
    return sorted(items, key=lambda x: -x['score'])


def markdown(result):
    seg = result['segments']
    sev = {'critical': 0, 'major': 1, 'minor': 2}
    md = ['# Mandatory campaign validation (static)', '',
          f'Vanilla code `{UPSTREAM}` (latest upstream Alchemy in this history), vanilla text `{result["baseline"]}`. {result["ashfall_flags"]} Ashfall flags. Static source evidence only; '
          'routes and softlocks need native confirmation.', '',
          '| segment | lines changed | messages revised/added | original characters | class | evidence | impl pass | failures |',
          '|---|---|---|---|---|---|---|---|']
    for s in seg:
        md.append(f'| {s["row"]} | {s["changed_lines"]}/{s["lines"]} ({s["code_share"]:.0%}) | '
                  f'{s["revised_messages"] + s["added_messages"]}/{s["messages"]} ({s["text_share"]:.0%}) | '
                  f'{", ".join(s["characters"]) or "none"} | {s["classification"]} | {s["evidence"]} | '
                  f'{s["implementation_pass"]} | {s["native_failures"]} |')
    md += ['', '## Campaign improvement roadmap (ranked; candidates for review)']
    for k, item in enumerate(roadmap(result), 1):
        if item['why']:
            md.append(f'{k}. **{item["row"]}** (score {item["score"]}): ' + '; '.join(item['why']))
    md += ['', '## Findings']
    for f in sorted(result['findings'], key=lambda f: (sev[f['severity']], f['id'])):
        md.append(f'- **{f["severity"]}** `{f["id"]}` ({f["row"] or "no segment"}): {f["text"]}')
    return '\n'.join(md) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--json', type=Path, default=ROOT / 'out/validators/campaign.json')
    p.add_argument('--markdown', type=Path, default=ROOT / 'out/validators/campaign.md')
    a = p.parse_args(argv)
    result = analyse()
    a.json.parent.mkdir(parents=True, exist_ok=True)
    a.json.write_text(json.dumps(result, indent=1) + '\n')
    a.markdown.write_text(markdown(result))
    counts = defaultdict(int)
    for f in result['findings']:
        counts[f['severity']] += 1
    print(f'{len(result["segments"])} segments; findings: {dict(counts)}; {a.markdown.relative_to(ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

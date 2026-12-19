#!/usr/bin/env python3
"""Ashfall Narrative Continuity Engine: proves what it can about the shipped story from the scene code and the
effective catalogue, and lists the rest for human review. It never rewrites dialogue.

    python3 tools/qa/narrative/engine.py report [--out DIR]       # every finding, json + markdown
    python3 tools/qa/narrative/engine.py check                    # fail on PROVEN findings not in the baseline
    python3 tools/qa/narrative/engine.py baseline                 # record current findings as the baseline
    python3 tools/qa/narrative/engine.py trace PATTERN            # every shown line matching PATTERN, with speaker
                                                                  # and the flag conditions that show it

Finding classes:
  proven     mechanical: follows from the code's flag conditions alone (e.g. a callback shown on a path where
             the event it recalls cannot have happened). Still reviewed before any rewrite.
  review     semantic: needs a person (a prohibited term, a name, tone, a path the reader could not fully gate).
  mystery    deliberate ambiguity recorded so it is never reported as a defect.

Layers it does not duplicate: protected text (tools/dark_story/check_heart_canon.py), the canon rules and character
timelines (tools/qa/continuity_validator.py, whose review items are folded in), flag bookkeeping
(tools/qa/campaign_validator.py).
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from narrative.cflow import SceneModel, AND, implies, paths_without  # noqa: E402
from narrative.catalogue import Catalogue, plain, decoded_ability_names  # noqa: E402

CANON = 'docs/ashfall-narrative-canon.json'
REGISTRY = 'docs/ashfall-canon-registry.json'
BASELINE = 'docs/ashfall-narrative-findings.json'
VANILLA = '09c1b067e4'
PARTY_SPEAKERS = {'ACTOR_PARTY_LEADER', 'ACTOR_GARET', 'ACTOR_IVAN', 'ACTOR_MIA', 'ACTOR_JENNA', 'ACTOR_SHEBA',
                  '0', '1', '2', '3', '5', '6'}


def external_clear_evidence(root, code, flag):
    """Recognize a direct clear or the verified world-specific east-dock clear."""
    code = re.sub(r'/\*.*?\*/|//[^\n]*', '', code, flags=re.S)
    direct = r'\b(?:GameFlag_Clear(?:Far)?|Event_ClearFlag)\s*\(\s*'
    if re.search(direct + re.escape(flag) + r'\s*\)', code):
        return True

    # The surface flag remains mutable after lower-world support wrapped the
    # call. Accept only this exact mapper and flag, not arbitrary nested calls.
    if flag != 'FLAG_ASHFALL_NAVAL_EAST_DOCK':
        return False
    wrapped = (r'\bGameFlag_ClearFar\s*\(\s*AshfallWorlds_NavalFlag\s*\(\s*'
               + re.escape(flag) + r'\s*\)\s*\)')
    if not re.search(wrapped, code):
        return False
    mapper = Path(root) / 'games/tbs/src/field/ashfall_worlds.c'
    if not mapper.is_file():
        return False
    implementation = re.sub(r'/\*.*?\*/|//[^\n]*', '', mapper.read_text(), flags=re.S)
    # Require the exact surface identity branch and the below-world dock case.
    # If ownership or mapping changes, fail closed until the contract is reviewed.
    function = re.search(
        r'\bint\s+AshfallWorlds_NavalFlag\s*\(\s*int\s+flag\s*\)\s*\{'
        r'\s*if\s*\(\s*!\s*AshfallWorlds_IsBelow\s*\(\s*\)\s*\)'
        r'\s*return\s+flag\s*;\s*switch\s*\(\s*flag\s*\)\s*\{([^{}]*)\}',
        implementation,
    )
    return bool(function and re.search(
        r'\bcase\s+FLAG_ASHFALL_NAVAL_EAST_DOCK\s*:\s*return\s+FLAG_LOWER_WORLD_SHIP_EAST_DOCK\s*;',
        function.group(1),
    ))


class Engine:
    def __init__(self, root=ROOT, scene_dir=None, po_text=None, canon=None, vanilla=VANILLA, files=None):
        self.root = Path(root)
        self.model = SceneModel(self.root, scene_dir, files=files)
        self.cat = Catalogue(self.root, vanilla, po_text)
        self.canon = canon if canon is not None else json.loads((self.root / CANON).read_text())
        self.fl = self.model.flags
        extra = {}
        for b, a in self.canon.get('story_implies', {}).items():
            if isinstance(a, list):
                extra[self.fl.key(b)] = {self.fl.key(x) for x in a}
        # SceneModel reads scene C only. A source-validated external clear site
        # prevents a mutable state from becoming a permanent history fact.
        external_cleared = set()
        for flag, path in self.canon.get('external_flag_clears', {}).items():
            if flag not in self.fl.value:
                raise ValueError(f'unknown external mutable flag: {flag}')
            source = (self.root / path).resolve()
            if not source.is_relative_to(self.root.resolve()) or not source.is_file():
                raise ValueError(f'invalid external clear source: {path}')
            if not external_clear_evidence(self.root, source.read_text(), flag):
                raise ValueError(f'no external clear evidence for {flag}: {path}')
            external_cleared.add(self.fl.key(flag))
        self.closure = self.model.implications(extra, external_cleared)
        self.shown = []   # (ctx, Display, full dnf, Function or None)
        for d, full, f in self.model.displays():
            ctx = self.cat.resolve(d.symbol, d.offset)
            if ctx:
                self.shown.append((ctx, d, full, f))
        self.by_ctx = defaultdict(list)
        for row in self.shown:
            self.by_ctx[row[0]].append(row)
        self.findings = []

    # -- helpers ------------------------------------------------------------------------------------------
    def label(self, term):
        return ' & '.join(('' if v else '!') + self.fl.label(k) for k, v in sorted(term) if not k.startswith('?case'))

    def where(self, d):
        return f'games/tbs/src/scene/{d.file}:{d.line} {d.func}'

    def gated(self, d, f):
        """True when the reader could not see every gate on this line (its event's context is unknown, or the actor
        it talks to is placed by a condition rewritten at run time). Such findings stay in the review class."""
        if f is None:
            return False
        if f.root:
            return True
        return any(tr.get('presence') is None and tr['kind'] == 'TRIGGER_TALK' for tr in f.triggers)

    def add(self, cls, rule, subject, title, **kw):
        fid = f'NCE-{rule}-{subject}'
        if any(x['id'] == fid for x in self.findings):
            return
        self.findings.append(dict(id=fid, cls=cls, rule=rule, title=title, **kw))

    # -- analyzers ----------------------------------------------------------------------------------------
    def knowledge(self):
        """Character Knowledge Tracker: registered callbacks only shown once the event they recall can have happened."""
        for fact in self.canon.get('facts', []):
            keys = [self.fl.key(x) for x in fact['learned']]
            for ctx in fact['references']:
                if ctx not in self.cat.entries:
                    self.add('review', 'fact-anchor', ctx, f'{fact["id"]}: reference {ctx} is not in the catalogue')
                    continue
                if not self.by_ctx.get(ctx):
                    self.add('review', 'fact-unshown', ctx, f'{fact["id"]}: {ctx} is never shown by scene code')
                for c, d, full, f in self.by_ctx.get(ctx, ()):
                    bad = [t for t in full if not any(implies(frozenset([t]), k, True, self.closure) for k in keys)]
                    if bad:
                        self.add('review' if self.gated(d, f) else 'proven', 'unearned', f'{ctx}-{d.func}',
                                 f'{ctx} ({fact["id"]}) can be shown before the party could know it',
                                 message=ctx, msgid=self.cat.mid(ctx), source=self.where(d), speaker=d.speaker,
                                 text=plain(self.cat.text(ctx)), required=fact['learned'],
                                 failing_path=self.label(min(bad, key=len)), paths=len(full), failing=len(bad))

    def names(self):
        for name, spec in self.canon.get('names', {}).items():
            if not isinstance(spec, dict) or not spec.get('learned'):
                continue
            keys = [self.fl.key(x) for x in spec['learned']]
            pat = re.compile(rf'\b{re.escape(name)}\b')
            for ctx, d, full, f in self.shown:
                if d.speaker not in PARTY_SPEAKERS or ctx in spec.get('introduced_by', []):
                    continue
                if not pat.search(plain(self.cat.text(ctx))):
                    continue
                bad = [t for t in full if not any(implies(frozenset([t]), k, True, self.closure) for k in keys)]
                if bad:
                    self.add('review' if self.gated(d, f) else 'proven', 'name-before-learned', f'{name}-{ctx}',
                             f'{d.speaker} says "{name}" on a path before the party learns the name',
                             message=ctx, msgid=self.cat.mid(ctx), source=self.where(d), text=plain(self.cat.text(ctx)),
                             required=spec['learned'], failing_path=self.label(min(bad, key=len)))

    def revelations(self):
        """Revelation Guard: prohibited terms in any line the code shows, outside approved contexts."""
        for spec in self.canon.get('revelations', {}).get('terms', []):
            pat = re.compile(rf'\b{re.escape(spec["term"])}\b')
            for ctx, (mid, text) in self.cat.entries.items():
                if not pat.search(plain(text)):
                    continue
                if ctx in spec.get('pending_author_review', []):
                    self.add('review', 'revelation-pending', f'{spec["term"]}-{ctx}',
                             f'protected use of "{spec["term"]}" awaiting author confirmation ({spec["protects"]})',
                             message=ctx, msgid=mid, text=plain(text), note=spec.get('allowed_note', ''))
                    continue
                if ctx in spec.get('allowed', []):
                    self.add('mystery', 'revelation-approved', f'{spec["term"]}-{ctx}',
                             f'approved use of "{spec["term"]}" kept ambiguous ({spec["protects"]})', message=ctx,
                             msgid=mid, text=plain(text), note=spec.get('allowed_note', ''))
                    continue
                shown = self.by_ctx.get(ctx)
                src = self.where(shown[0][1]) if shown else 'not referenced by scene code (check sequential use)'
                self.add(spec.get('severity', 'review'), 'revelation', f'{spec["term"]}-{ctx}',
                         f'"{spec["term"]}" ({spec["protects"]})', message=ctx, msgid=mid, source=src, text=plain(text))

    def dead(self):
        """Event Dependency Graph: a line whose every path needs a flag set and a flag it implies clear."""
        for ctx, d, full, f in self.shown:
            if not full:
                continue
            dead = all(any(v and any((a, False) in t for a in self.closure.get(k, ())) for k, v in t) for t in full)
            if dead:
                t = min(full, key=len)
                why = next(f'{self.fl.label(k)} implies {self.fl.label(a)}' for k, v in t if v
                           for a in self.closure.get(k, ()) if (a, False) in t)
                self.add('review' if self.gated(d, f) else 'proven', 'contradictory-state', f'{ctx}-{d.func}',
                         f'{ctx} needs a flag state that cannot occur ({why})', message=ctx, msgid=self.cat.mid(ctx),
                         source=self.where(d), text=plain(self.cat.text(ctx)), failing_path=self.label(t))

    def orphans(self):
        """Narrative Coverage: Ashfall lines (absent from vanilla) the code never shows, directly or sequentially."""
        referenced = set(self.by_ctx)
        # These are explicit non-scene decoder references, not orphan story text.
        # Do not exclude them from revelation or other catalogue-wide guards.
        self.ability_name_references = decoded_ability_names(self.root, self.cat)
        referenced |= {c for row in self.ability_name_references for c in row['messages']}
        raw_ids = set()
        for u in self.model.units.values():
            for f in u.functions.values():
                referenced |= {m for m, *_ in f.direct_messages}
        raw = ' '.join(p.read_text(errors='replace') for p in (self.root / 'games/tbs/src').rglob('*') if p.suffix in ('.c', '.h', '.inc', '.s'))
        named = set(re.findall(r'\bMsg[A-Z]\w+', raw))
        named |= {self.cat.by_id[int(n)] for n in re.findall(r'Event_SetMessageId\(\s*(\d+)\s*\)', raw)
                  if int(n) in self.cat.by_id}
        # Retired protected lines stay byte-for-byte in the historical catalogue.
        # Fail if a future scene names, directly displays or sequentially reaches one.
        path = self.root / 'docs/ashfall-retired-story-messages.json'
        retired = json.loads(path.read_text())['messages'] if path.exists() else {}
        for ctx, spec in retired.items():
            if self.cat.mid(ctx) != spec['id']:
                self.add('proven', 'retired-slot', ctx, f'Retired message {ctx} changed ID or disappeared')
            if ctx in referenced or ctx in named:
                self.add('proven', 'retired-message', ctx, f'Retired message {ctx} was reconnected to source',
                         message=ctx, msgid=spec['id'])
        if not self.cat.vanilla_available:
            self.add('review', 'vanilla-unavailable', 'baseline',
                     'vanilla baseline commit is not in this clone: vanilla comparisons and orphan checks were skipped '
                     '(fetch full history, e.g. actions/checkout fetch-depth: 0)')
            return
        for ctx, (mid, text) in self.cat.entries.items():
            if ctx in retired or not self.cat.is_new(ctx) or ctx in referenced or ctx in named:
                continue
            # A line that follows a shown or named line can still be reached sequentially; only report clear orphans.
            prev = self.cat.by_id.get(mid - 1)
            if prev in referenced or prev in named:
                continue
            self.add('review', 'orphan', ctx, f'Ashfall line {mid} is not named or reached by scene code',
                     message=ctx, msgid=mid, text=plain(text)[:160])

    def revisions(self):
        """Regression guard for superseded canon: retired rules stay retired."""
        cv = (self.root / 'tools/qa/continuity_validator.py')
        code = cv.read_text() if cv.exists() else ''
        rules = set(re.findall(r"\(\s*'([\w-]+)'\s*,\s*lambda", code)) | set(re.findall(r"find\('([\w-]+)'", code))
        for rev in self.canon.get('revisions', []):
            rule = rev.get('rule_must_stay_retired')
            if rule and rule in rules:
                self.add('proven', 'superseded-rule', rev['id'],
                         f'continuity_validator enforces retired rule {rule!r}: {rev["superseded"]} was superseded by '
                         f'{rev["by"]}', source='tools/qa/continuity_validator.py')

    def semantic(self):
        """Contradiction Detector (semantic layer): continuity_validator's canon-rule review items, folded in."""
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location('cv', self.root / 'tools/qa/continuity_validator.py')
            cv = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cv)
            res = cv.analyse()
        except Exception as e:   # the engine still reports when the older validator cannot run
            self.add('review', 'semantic-unavailable', 'continuity_validator', f'continuity_validator failed: {e}')
            return
        for f in res['findings']:
            if f['rule'] in ('vanilla-mix', 'gap', 'unread'):
                cls = 'review'
            else:
                cls = 'review'
            self.add(cls, 'cv-' + f['rule'], f['id'], f['text'], source='tools/qa/continuity_validator.py')

    def run(self, semantic=True):
        self.knowledge()
        self.names()
        self.revelations()
        self.dead()
        self.orphans()
        self.revisions()
        if semantic:
            self.semantic()
        order = {'proven': 0, 'review': 1, 'mystery': 2}
        self.findings.sort(key=lambda x: (order[x['cls']], x['rule'], x['id']))
        return self.findings


# ---------------------------------------------------------------------------------------------------------------
def markdown(findings, baseline):
    md = ['# Narrative Continuity Engine report', '',
          f'Generated {date.today()} by tools/qa/narrative/engine.py. `proven` follows from the code\'s flag conditions; '
          '`review` needs a person. Nothing here is a rewrite.', '']
    counts = defaultdict(int)
    for f in findings:
        counts[(f['cls'], f['rule'])] += 1
    md += ['| class | rule | count |', '|---|---|---|'] + [f'| {c} | {r} | {n} |' for (c, r), n in sorted(counts.items())]
    md.append('')
    for cls in ('proven', 'review', 'mystery'):
        items = [f for f in findings if f['cls'] == cls]
        md += [f'## {cls} ({len(items)})', '']
        for f in items[:400]:
            state = baseline.get(f['id'], {}).get('status', 'new')
            md.append(f'- `{f["id"]}` [{state}] {f["title"]}')
            for k in ('source', 'msgid', 'speaker', 'text', 'required', 'failing_path'):
                if f.get(k):
                    md.append(f'  - {k}: {f[k]}')
        md.append('')
    resolved = [k for k, v in baseline.items() if v.get('status') != 'resolved' and k not in {f['id'] for f in findings}]
    md += [f'## Resolved since baseline ({len(resolved)})', ''] + [f'- `{k}`' for k in resolved] + ['']
    return '\n'.join(md)


def load_baseline(root):
    p = Path(root) / BASELINE
    return json.loads(p.read_text())['findings'] if p.exists() else {}


def new_proven_findings(findings, baseline):
    # A prior review/mystery or a resolved issue is not a waiver for a proven regression.
    return [f for f in findings if f['cls'] == 'proven' and not (
        baseline.get(f['id'], {}).get('cls') == 'proven'
        and baseline.get(f['id'], {}).get('status') == 'open')]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--root', type=Path, default=ROOT,
                   help='checkout to analyse (e.g. a worktree of GPT\'s latest dev branch); default: this one')
    p.add_argument('--vanilla', default=VANILLA, help='commit holding the vanilla en.po (default %(default)s)')
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('report'); a.add_argument('--out', type=Path, default=None)
    a.add_argument('--no-semantic', action='store_true')
    sub.add_parser('check')
    sub.add_parser('baseline')
    a = sub.add_parser('trace'); a.add_argument('pattern')
    args = p.parse_args(argv)
    root = args.root.resolve()
    canon = json.loads(((root / CANON) if (root / CANON).exists() else (ROOT / CANON)).read_text())
    eng = Engine(root=root, canon=canon, vanilla=args.vanilla)
    if args.cmd == 'trace':
        pat = re.compile(args.pattern)
        for ctx, d, full, f in eng.shown:
            if pat.search(ctx) or pat.search(d.func) or pat.search(plain(eng.cat.text(ctx))):
                paths = sorted(full, key=len)
                print(f'{eng.where(d)} [{d.speaker}{"/" + d.answer if d.answer else ""}] {ctx} {eng.cat.mid(ctx)}'
                      f'{" (vanilla)" if eng.cat.is_vanilla(ctx) else ""}\n  "{plain(eng.cat.text(ctx))}"\n  IF '
                      + ' | '.join(f'({eng.label(t)})' for t in paths[:3]) + (f' +{len(paths) - 3}' if len(paths) > 3 else ''))
        return 0
    findings = eng.run(semantic=args.cmd == 'report' and not getattr(args, 'no_semantic', False))
    baseline = load_baseline(root if (root / BASELINE).exists() else ROOT)
    if args.cmd == 'report':
        args.out = args.out or root / 'out/narrative'
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / 'narrative.json').write_text(json.dumps(findings, indent=1) + '\n')
        (args.out / 'narrative.md').write_text(markdown(findings, baseline))
        n = defaultdict(int)
        for f in findings:
            n[f['cls']] += 1
        print(f'{dict(n)}; {args.out / "narrative.md"}')
        return 0
    if args.cmd == 'baseline':
        old = load_baseline(root)
        cur = {f['id']: dict(status=old.get(f['id'], {}).get('status', 'open'), cls=f['cls'], title=f['title'],
                             first_seen=old.get(f['id'], {}).get('first_seen', str(date.today()))) for f in findings}
        for k, v in old.items():
            if k not in cur:
                cur[k] = dict(v, status='resolved', resolved=v.get('resolved', str(date.today())))
        (root / BASELINE).write_text(json.dumps(dict(about='Narrative Continuity Engine findings baseline: open findings '
                                                     'are known and awaiting author reconciliation; resolved ones are kept '
                                                     'as history.', findings=cur), indent=1, sort_keys=True) + '\n')
        print(f'{len(cur)} findings recorded in {BASELINE}')
        return 0
    new = new_proven_findings(findings, baseline)
    for f in new:
        print(f'NEW PROVEN: {f["id"]}: {f["title"]} ({f.get("source", "")})')
    gone = [k for k, v in baseline.items() if v.get('status') == 'open' and v.get('cls') == 'proven'
            and k not in {f['id'] for f in findings}]
    for k in gone:
        print(f'RESOLVED (update baseline): {k}')
    print(f'narrative check: {len(new)} new proven findings, {len(gone)} resolved')
    return 1 if new else 0


if __name__ == '__main__':
    sys.exit(main())

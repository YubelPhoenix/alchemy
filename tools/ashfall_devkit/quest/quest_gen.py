#!/usr/bin/env python3
"""Ashfall quest/event generator v2 (host tool; it generates source: compile and emulator evidence come from the pipeline you run it in).
  quest_gen.py plan  CONFIG.json REPO --owner claude|gpt   print a reviewable unified diff; touches nothing
  quest_gen.py apply CONFIG.json REPO --owner claude|gpt   write the changes into REPO (use an isolated worktree/copy), all-or-nothing
Flags come only from the owner's range (docs/ashfall-master-tracker.json policy.collaboration.flag_ranges;
docs/ashfall-development-policy.md).
The Quest Factory front end (quest_factory.py) adds `check` and `test` (headless playthrough scenarios) on top of this.

Generates: flags (allocated in 0xa0d-0xee1, never reusing a used value, defined in flags.h; the define is the registration), append-only
messages (contiguous IDs at the end of games/tbs/text/en.po, paginated 27 cols x 3 rows), one scene include `quest_<id>.inc` (event
functions), one `#include` line, one trigger row per NPC and trigger kind (talk, Mind Read), and for quests with battles one call to
`Quest<Id>_OnEnter()` after the configured line of the scene's initializer.
Never edits an existing function body, message or trigger row (the enter hook is one added line, shown in the plan).

Trigger rule (Scene_FindTrigger = FIRST match per request and actor): our row is inserted at the TOP of the table, so it is always first
for that actor; the event then reproduces the actor's existing rows of the same kind in their order (CONDITION_ALWAYS, plain flag =
while clear, IF_FLAG_SET(flag) = while set) whenever the quest has nothing to say, so the original behaviour is preserved exactly.
Rows of other kinds that name the actor (TALK_TRIGGER_FACING, TALK_HALTED) or that cannot be parsed are rejected, never guessed at.
Symbolic actor ids (ACTOR_X) are resolved from #define/enum in the scene's sources and include/; an unresolvable one is rejected.

Battles: `battles` names existing encounter zones/formations (combat data is not generated); a `battle` step requests the formation
exactly as the campaign's scripted battles do (survey_cavern.c, gaol.c): pending flag, cleared victory count, after-battle destination;
the enter hook turns pending into `<key>_won` only for the exact defeated count on the exact return scene and entrance.
Mind Read: an NPC's `mind_read` block has the same shape as its talk block and is wired as a PSYNERGY_ON_ACTOR(ABILITY_MIND_READ) row.
Stages: `stages` declares stage flags; step {"stage": s} sets one, conditions {"stage": s}/{"not_stage": s} test it.
Items: give_item/take_item take `count`; giving more than one requires "stackable": true.
Multi-item gifts use a bounded synchronous inventory transaction before displaying the receipt or setting reward flags. Config schema: README.md and examples/*.json."""
import difflib, json, re, sys
from pathlib import Path
LO, HI = 0xa0d, 0xee1; RETIRED = {0xa03, 0xa06, 0xa08, 0xa09}
class Err(SystemExit): pass
def die(m): raise Err('quest_gen: ' + m)
def pascal(s): return ''.join(w.capitalize() for w in re.split(r'[^A-Za-z0-9]+', s) if w)
def camel(k):
    return ''.join(w.capitalize() for w in k.split('_'))
def upper(s): return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_').upper()
def flag_module(repo):
    """The target tree's own allocator is authoritative; fail closed when it is missing."""
    import importlib.util
    p = repo / 'tools/ashfall_qa/flag_registry.py'
    if not p.exists(): die('tools/ashfall_qa/flag_registry.py missing in the target tree: refusing to allocate persistent flags')
    sp = importlib.util.spec_from_file_location('flag_registry_tree', p); m = importlib.util.module_from_spec(sp); sys.modules['flag_registry_tree'] = m; sp.loader.exec_module(m); return m
def reserved_in_flags_h(repo):
    """Every 3-digit hex value mentioned anywhere in flags.h (defines AND comments like '0xa10 reserved') and every documented range 0xAAA-0xBBB is off limits."""
    t = (repo / 'games/tbs/include/flags.h').read_text(); out = {int(h, 16) for h in re.findall(r'\b0x([0-9a-fA-F]{3})\b', t)}
    for a, b in re.findall(r'0x([0-9a-fA-F]{3})\s*(?:-|–|to)\s*0x([0-9a-fA-F]{3})', t): out |= set(range(int(a, 16), int(b, 16) + 1))
    return out | RETIRED
def owner_ranges(repo):
    """The flag ranges each developer owns (docs/ashfall-master-tracker.json policy.collaboration.flag_ranges)."""
    p = repo / 'docs/ashfall-master-tracker.json'
    if not p.exists(): die('docs/ashfall-master-tracker.json missing: cannot read the flag ownership ranges')
    r = json.loads(p.read_text()).get('policy', {}).get('collaboration', {}).get('flag_ranges')
    if not r: die('the tracker policy has no collaboration.flag_ranges')
    return {k: (int(a, 16), int(b, 16)) for k, (a, b) in r.items()}
def allocate_values(repo, name, n, owner=None):
    """n new flag values; with an owner, only inside that owner's range (the working agreement), never elsewhere."""
    fr = flag_module(repo); banned = reserved_in_flags_h(repo); got = []; reg = {'allocations': {}}
    if owner is not None:
        ranges = owner_ranges(repo)
        if owner not in ranges: die(f'owner "{owner}" has no flag range; owners: {sorted(ranges)}')
        lo, hi = ranges[owner]
        # Everything outside the owner's range counts as taken, so the tree's allocator can only answer inside it.
        for v in list(range(LO, lo)) + list(range(hi + 1, HI + 1)): reg['allocations'][hex(v)] = {'owner': 'other developer'}
    for _ in range(n):
        for _try in range(4096):
            try: v = fr.allocate(repo, name, 1, '', reg)[0]
            except Exception as e: die(f'allocator failed: {e}')
            reg['allocations'][hex(v)] = {'owner': name}
            if owner is not None and not lo <= v <= hi: die(f'allocator answered {hex(v)} outside {owner}\'s range {hex(lo)}-{hex(hi)}')
            if v not in banned and v not in got: got.append(v); break
        else: die('could not find a flag outside reserved/retired values')
    return got
def wrap(text, width=27, rows=3):
    from dialogue_pagination import END, issues, paginate, plain_body
    # Preserve authored line/page breaks and special controls; refuse dangling
    # fragments in plain manually formatted prose rather than silently reflowing.
    if r'\n' in text or '{page_break}' in text or plain_body(text) is None:
        if any(kind == 'short_continuation' for _, kind in issues(text)):
            die('author-formatted dialogue has a short continuation page; reflow at a sentence or clause boundary')
        return text
    ending = END.search(text)
    try: result = paginate(plain_body(text), width, rows) + (ending[0] if ending else '')
    except ValueError as exc: die(str(exc))
    if any(kind == 'short_continuation' for _, kind in issues(result)):
        die('automatic pagination left a short continuation page; author review required')
    return result
ITEM = re.compile(r'^ITEM_[A-Z0-9_]+$'); KEY = re.compile(r'^[a-z][a-z0-9_]*$'); SYM = re.compile(r'^[A-Z][A-Z0-9_]*$')
STEPS = {'say', 'say_leader', 'ask', 'if', 'set', 'clear', 'stage', 'give_coins', 'take_coins', 'give_item', 'take_item', 'battle'}
KINDS = {'talk': 'TRIGGER_TALK', 'mind_read': 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ)'}
def posint(v): return isinstance(v, int) and not isinstance(v, bool) and v > 0
# What each step may say besides its action; anything else is a spelling mistake that would be silently ignored.
STEP_OPTIONS = {'ask': {'yes', 'no'}, 'if': {'then', 'else'}, 'give_coins': {'once_flag', 'repeatable'},
                'give_item': {'count', 'stackable', 'once_flag', 'full_say', 'repeatable'}, 'take_item': {'count'}}
def check_ops(ops, cfg, where, tail=True):
    """Validate a script. A battle step hands control to the battle, so it must be the last step of its branch."""
    if not isinstance(ops, list): die(f'{where}: script must be a list')
    for i, op in enumerate(ops):
        last = tail and i == len(ops) - 1
        if not isinstance(op, dict): die(f'{where}: step must be an object: {op!r}')
        if 'mind_read' in op: die(f'{where}: mind_read is an NPC block, not a step')
        main = set(op) & STEPS
        if len(main) != 1: die(f'{where}: step needs exactly one action of {sorted(STEPS)}: {sorted(op)}')
        extra = set(op) - main - STEP_OPTIONS.get(next(iter(main)), set()) - {'note'}
        if extra: die(f'{where}: {next(iter(main))} has no option {sorted(extra)}; it takes {sorted(STEP_OPTIONS.get(next(iter(main)), ())) or "none"}')
        if 'repeatable' in op and (op['repeatable'] is not True or 'once_flag' in op): die(f'{where}: "repeatable" is true or absent, and never beside a once_flag')
        for k in ('give_coins', 'take_coins'):
            if k in op and not posint(op[k]): die(f'{where}: {k} must be a positive integer')
        for k in ('give_item', 'take_item'):
            if k in op:
                if not ITEM.match(str(op[k])): die(f'{where}: {k} must look like ITEM_NAME')
                if 'count' in op and not posint(op['count']): die(f'{where}: {k} count must be a positive integer')
                if k == 'give_item' and op.get('count', 1) > 1 and op.get('stackable') is not True:
                    die(f'{where}: giving {op["count"]} x {op[k]} needs "stackable": true (multi-item gifts require a stackable native item)')
                if k == 'give_item' and op.get('count', 1) > 240:
                    die(f'{where}: a batch cannot exceed eight native stacks of 30')
        for k in ('say', 'say_leader', 'ask', 'full_say'):
            if k in op and op[k] not in cfg['messages']: die(f'{where}: unknown message "{op[k]}"')
        if 'stage' in op and op['stage'] not in cfg.get('stages', []): die(f'{where}: unknown stage "{op["stage"]}"')
        if 'battle' in op:
            if not isinstance(op['battle'], str) or op['battle'] not in cfg.get('battles', {}): die(f'{where}: battle must name an entry of "battles": {op["battle"]!r}')
            if not last: die(f'{where}: battle "{op["battle"]}" must be the last step of its branch (the battle starts when the event ends)')
        if 'if' in op:
            check_cond(op['if'], cfg, where); check_ops(op.get('then', []), cfg, where, last); check_ops(op.get('else', []), cfg, where, last)
        if 'ask' in op: check_ops(op.get('yes', []), cfg, where, last); check_ops(op.get('no', []), cfg, where, last)
CONDS = {'flag', 'not_flag', 'stage', 'not_stage', 'won', 'has_item', 'coins_at_least', 'all', 'any'}
def check_cond(c, cfg, where):
    if not isinstance(c, dict) or len(set(c) & CONDS) != 1: die(f'{where}: condition needs exactly one of {sorted(CONDS)}: {c!r}')
    if 'stage' in c or 'not_stage' in c:
        if c.get('stage', c.get('not_stage')) not in cfg.get('stages', []): die(f'{where}: unknown stage in {c}')
    if 'won' in c and c['won'] not in cfg.get('battles', {}): die(f'{where}: unknown battle in {c}')
    if 'has_item' in c and (not ITEM.match(str(c['has_item'])) or ('count' in c and not posint(c['count']))): die(f'{where}: bad has_item {c}')
    for k in ('all', 'any'):
        if k in c:
            if not isinstance(c[k], list) or not c[k]: die(f'{where}: {k} needs a non-empty list')
            for x in c[k]: check_cond(x, cfg, where)
def check_block(b, cfg, where):
    for g in b.get('when', []):
        if 'if' not in g or 'script' not in g: die(f'{where}: each "when" needs "if" and "script"')
        check_cond(g['if'], cfg, where); check_ops(g['script'], cfg, where)
    check_ops(b.get('script', []), cfg, where)
# Puzzle kinds and their fields. pillar_plate: Move a stone pillar onto a plate (Goma Cave, Altmiller Cave).
# growth_vine: Growth turns a sprout (SPRITE_SPROUT) into a vine; the cells it covers take climbable attributes kept
# at attrs_from (Alpine Crossing, AlpineCrossing_GrowSprout). frost_pillar: Frost turns a puddle (SPRITE_PUDDLE) into
# an ice pillar; the cells around it take the attributes kept at attrs_from (AlpineCrossing_FreezePuddle).
# reveal_hollow: Reveal anywhere in the scene uncovers a hidden way (Vale Cave's ValeCave_RevealHiddenTile copies a
# hidden cell over a wall cell while Reveal lasts); here the hollow stays open once found: its cells take the
# pictures and attributes kept at open_from, and the flag keeps it open. force_topple: Force on an actor (Mogall
# Forest's stumps answer PSYNERGY_ON_ACTOR(ABILITY_FORCE)) knocks it over: it lands at `land` and the cells it
# spans take the attributes kept at attrs_from (a fallen trunk or root as a bridge). flag_cells: no cast, a state
# another room or floor set: on entry to `scene`, if the flag is set, cells take what open_from keeps (a drained
# channel on floor 1 once floor 2's sluices are cleared). Any puzzle may name "requires": a flag that must be set
# before its cast does anything (a chain across rooms).
PUZZLE_KINDS = {
    'pillar_plate': ('table', 'actor', 'scene', 'target', 'gate', 'open_from', 'flag'),
    'growth_vine': ('table', 'actor', 'scene', 'cells', 'attrs_from', 'flag'),
    'frost_pillar': ('table', 'actor', 'scene', 'cells', 'attrs_from', 'flag'),
    'reveal_hollow': ('table', 'scene', 'cells', 'open_from', 'flag'),
    'force_topple': ('table', 'actor', 'scene', 'land', 'cells', 'attrs_from', 'flag'),
    'flag_cells': ('scene', 'cells', 'open_from', 'flag'),
}
ABILITY = {'pillar_plate': 'ABILITY_MOVE', 'growth_vine': 'ABILITY_GROWTH', 'frost_pillar': 'ABILITY_FROST',
           'reveal_hollow': 'ABILITY_REVEAL', 'force_topple': 'ABILITY_FORCE'}


def validate(cfg):
    if not isinstance(cfg, dict): die('config must be an object')
    for k in ('id', 'scene_file', 'include_after', 'messages', 'npcs'):
        if k not in cfg: die(f'config missing "{k}"')
    if not re.fullmatch(r'[a-z][a-z0-9_]{1,30}', str(cfg['id'])): die('id must be lowercase letters/digits/underscore, 2-31 chars')
    if not isinstance(cfg['messages'], dict) or not cfg['messages']: die('messages must be a non-empty object')
    for k, v in cfg['messages'].items():
        if not KEY.match(k) or not isinstance(v, str) or not v.strip(): die(f'bad message "{k}"')
    fl = cfg.get('flags', []); st = cfg.get('stages', []); bt = cfg.get('battles', {})
    if not isinstance(fl, list) or any(not KEY.match(str(k)) for k in fl) or len(set(fl)) != len(fl): die('flags must be a list of unique lowercase keys')
    if not isinstance(st, list) or any(not KEY.match(str(k)) for k in st) or len(set(st)) != len(st): die('stages must be a list of unique lowercase keys')
    if not isinstance(bt, dict): die('battles must be an object')
    generated = set(fl) | {f'stage_{s}' for s in st}
    for k, b in bt.items():
        if not KEY.match(k): die(f'bad battle key "{k}"')
        generated |= {f'{k}_pending', f'{k}_won'}
        for f in ('zone', 'formation', 'enemies', 'return_scene', 'return_entrance'):
            if f not in b: die(f'battle {k} missing "{f}"')
        if not SYM.match(str(b['zone'])) or not str(b['zone']).startswith('ENCOUNTER_ZONE_'): die(f'battle {k}: zone must be an ENCOUNTER_ZONE_* name')
        if not (posint(b['formation']) or SYM.match(str(b['formation']))): die(f'battle {k}: formation must be a FORMATION_* name or number')
        if not posint(b['enemies']): die(f'battle {k}: enemies (the defeated count that means victory) must be a positive integer')
        if not str(b['return_scene']).startswith('SceneId_'): die(f'battle {k}: return_scene must be a SceneId_* name')
        if not (isinstance(b['return_entrance'], int) or SYM.match(str(b['return_entrance']))): die(f'battle {k}: bad return_entrance')
        if not isinstance(b.get('slot', 0), int) or b.get('slot', 0) < 0: die(f'battle {k}: slot must be a non-negative integer')
    if len(generated) != len(fl) + len(st) + 2 * len(bt): die('a flag key collides with a generated stage/battle flag (stage_<s>, <battle>_pending, <battle>_won)')
    pz = cfg.get('puzzles', {})
    if not isinstance(pz, dict): die('puzzles must be an object')
    for k, p in pz.items():
        if not KEY.match(k): die(f'bad puzzle key "{k}"')
        kind = p.get('kind')
        if kind not in PUZZLE_KINDS:
            die(f'puzzle {k}: kind must be one of {", ".join(sorted(PUZZLE_KINDS))}')
        for f in PUZZLE_KINDS[kind]:
            if f not in p: die(f'puzzle {k} missing "{f}"')
        if p['flag'] not in fl: die(f'puzzle {k}: flag "{p["flag"]}" must be one of the quest\'s flags (it keeps the way open after a save)')
        if not str(p['scene']).startswith('SceneId_'): die(f'puzzle {k}: scene must be a SceneId_* name')
        if kind == 'pillar_plate' and not (len(p['target']) == 2 and len(p['gate']) == 4 and len(p['open_from']) == 2):
            die(f'puzzle {k}: target [x, y], gate [x, y, w, h], open_from [x, y] in cells')
        if kind in ('growth_vine', 'frost_pillar', 'force_topple') and not (len(p['cells']) == 4 and len(p['attrs_from']) == 2):
            die(f'puzzle {k}: cells [x, y, w, h] and attrs_from [x, y] in cells')
        if kind in ('reveal_hollow', 'flag_cells') and not (len(p['cells']) == 4 and len(p['open_from']) == 2):
            die(f'puzzle {k}: cells [x, y, w, h] and open_from [x, y] in cells')
        if kind == 'force_topple' and len(p['land']) != 2:
            die(f'puzzle {k}: land [x, y] in cells (where the toppled actor comes to rest)')
        if 'requires' in p and p['requires'] not in fl:
            die(f'puzzle {k}: requires "{p["requires"]}" must be one of the quest\'s flags')
    if bt or pz:
        h = cfg.get('enter_hook')
        if not isinstance(h, dict) or 'file' not in h or 'after' not in h: die('quests with battles or puzzles need "enter_hook": {"file": ..., "after": "<exact line in the scene initializer>"}')
    if not isinstance(cfg['npcs'], list) or not cfg['npcs']: die('npcs must be a non-empty list')
    seen = set()
    for n in cfg['npcs']:
        for k in ('name', 'table', 'actor'):
            if k not in n: die(f'npc missing "{k}"')
        if not isinstance(n['actor'], int) or isinstance(n['actor'], bool) or n['actor'] < 0: die(f'npc {n["name"]}: actor must be a non-negative integer')
        if (n['table'], n['actor']) in seen: die(f'duplicate npc entry for {n["table"]} actor {n["actor"]}')
        seen.add((n['table'], n['actor']))
        check_block(n, cfg, n['name'])
        if 'mind_read' in n:
            if not isinstance(n['mind_read'], dict) or not (n['mind_read'].get('when') or n['mind_read'].get('script')): die(f'npc {n["name"]}: mind_read needs "when" and/or "script"')
            check_block(n['mind_read'], cfg, n['name'] + ' (Mind Read)')
            for g in n['mind_read'].get('when', []) + [n['mind_read']]:
                if any('battle' in op for op in g.get('script', [])): die(f'npc {n["name"]}: no battle from Mind Read')
# ---- trigger tables ---------------------------------------------------------------------------------
def split_top(s):
    """Split on commas outside parentheses."""
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch == '(': depth += 1
        elif ch == ')': depth -= 1
        if ch == ',' and depth == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out
def table_rows(txt, tbl):
    m = re.search(r'struct Trigger ' + tbl + r'\[\] = \{(.*?)\n\};', txt, re.S)
    if not m: die(f'cannot parse table {tbl}')
    rows = []
    for r in re.finditer(r'\{([^{}]*)\}\s*,?', m.group(1)):
        f = split_top(r.group(1)); rows.append(dict(fields=f, text=r.group(0)))
    return rows
def resolver(texts):
    """ACTOR_* (and other) constants defined by #define or enum in the given sources."""
    vals = {}
    for t in texts:
        for k, v in re.findall(r'#define\s+([A-Z][A-Z0-9_]*)\s+\(?\s*(-?(?:0x[0-9a-fA-F]+|\d+))\s*\)?\s*(?://.*|/\*.*)?$', t, re.M): vals.setdefault(k, int(v, 0))
        for body in re.findall(r'\benum\b[^{;]*\{(.*?)\}', t, re.S):
            n = -1
            for item in re.sub(r'//[^\n]*|/\*.*?\*/', '', body, flags=re.S).split(','):
                item = item.strip()
                if not item: continue
                m = re.match(r'([A-Za-z_]\w*)\s*(?:=\s*(.+))?$', item, re.S)
                if not m: n = None; continue
                if m.group(2) is not None:
                    e = m.group(2).strip()
                    if re.fullmatch(r'-?(0x[0-9a-fA-F]+|\d+)', e): n = int(e, 0)
                    elif e in vals: n = vals[e]
                    else: n = None
                else: n = None if n is None else n + 1
                if n is not None: vals.setdefault(m.group(1), n)
    return vals
def self_rows(txt, tbl, actor, kind='talk', resolve=None):
    """The table's rows of `kind` for `actor`, in order. Fail closed on anything that could also be about this actor."""
    want = KINDS[kind]; resolve = resolve or {}; out = []
    for r in table_rows(txt, tbl):
        f = r['fields']
        if len(f) != 4: continue
        k, a, cond, h = f
        if not (k.startswith('TRIGGER_TALK') or 'TALK_TRIGGER' in k or 'MIND_READ' in k): continue
        if re.fullmatch(r'\d+', a): av = int(a)
        elif a in resolve: av = resolve[a]
        else: die(f'{tbl}: row with symbolic actor {a} that cannot be resolved; cannot prove it is not actor {actor}')
        if av != int(actor): continue
        if k != want:
            if k == 'TRIGGER_TALK' or k == KINDS['mind_read']: continue  # the other kind we handle
            die(f'{tbl} actor {actor}: a {k} row also answers this actor; wire it by hand')
        hm = re.fullmatch(r'(EVENT|MSGNO)\(\s*(\w+)\s*\)', h)
        if not hm: die(f'{tbl}: a {k} row for actor {actor} has a form that cannot be parsed: {r["text"].strip()}')
        if not re.fullmatch(r'CONDITION_ALWAYS|IF_FLAG_SET\(\s*\w+(\(\w+\))?\s*\)|FLAG_\w+(\(\w+\))?|0x[0-9a-fA-F]+|\d+', cond):
            die(f'{tbl}: a {k} row for actor {actor} has a condition that cannot be reproduced: {cond}')
        out.append(dict(cond=cond, kind=hm.group(1), name=hm.group(2), text=r['text']))
    return out
def cond_c(cond):
    """C for a trigger condition as GameFlag_IsConditionActive reads it."""
    if cond == 'CONDITION_ALWAYS': return '1'
    m = re.fullmatch(r'IF_FLAG_SET\(\s*(.+?)\s*\)', cond)
    if m: return f'GameFlag_Get({m.group(1)})'
    if re.fullmatch(r'0x[0-9a-fA-F]+|\d+', cond):
        v = int(cond, 0); return f'GameFlag_Get(0x{v & 0xfff:x})' if v & 0x1000 else f'!GameFlag_Get({cond})'
    return f'!GameFlag_Get({cond})'
# ---- generator --------------------------------------------------------------------------------------
class Gen:
    def __init__(s, cfg, repo, owner):
        s.cfg, s.repo, s.owner = cfg, repo, owner; s.files = {}; s.orig = {}
        s.qid = upper(cfg['id']); s.P = pascal(cfg['id']); s.flags = {}; s.msgs = {}; s.msgname = {}; s.fn = f'Quest{pascal(cfg["id"])}'
    def read(s, rel):
        if rel not in s.files: s.orig[rel] = s.files[rel] = (s.repo / rel).read_text(encoding='utf-8')
        return s.files[rel]
    def write(s, rel, txt):
        if rel not in s.orig: s.orig[rel] = (s.repo / rel).read_text(encoding='utf-8') if (s.repo / rel).exists() else ''
        s.files[rel] = txt
    def flag_keys(s):
        c = s.cfg; return list(c.get('flags', [])) + [f'stage_{x}' for x in c.get('stages', [])] + [f'{k}_{w}' for k in c.get('battles', {}) for w in ('pending', 'won')]
    def allocate_flags(s):
        names = set(re.findall(r'#define\s+(FLAG_\w+)', s.read('games/tbs/include/flags.h'))); keys = s.flag_keys()
        for k, v in zip(keys, allocate_values(s.repo, f'FLAG_{s.qid}', len(keys), s.owner)):
            nm = f'FLAG_{s.qid}_{upper(k)}'
            if nm in names: die(f'flag name already exists: {nm}')
            s.flags[k] = (nm, v)
        if not keys: return
        fl = s.read('games/tbs/include/flags.h'); block = f'\n/* Generated by quest_gen: quest {s.cfg["id"]} (owner {s.owner}). */\n' + ''.join(f'#define {nm:<48} 0x{v:03x}\n' for nm, v in s.flags.values())
        i = fl.rfind('#endif'); s.write('games/tbs/include/flags.h', (fl[:i] + block + '\n' + fl[i:]) if i != -1 else fl + block)
        # A flag defined in flags.h is registered by being named in source; flag_registry `allocations` are reservations for NOT-yet-defined flags (alloc_manifest rejects an overlap).
    def allocate_messages(s):
        po = s.read('games/tbs/text/en.po'); ids = [int(i) for i in re.findall(r'^msgid "(\d{5})"', po, re.M)]; ctxs = set(re.findall(r'^msgctxt "([^"]+)"', po, re.M))
        if ids != list(range(len(ids))): die('en.po IDs are not contiguous; refusing to append')
        nxt = len(ids); out = ''
        for k, text in s.cfg['messages'].items():
            nm = f'Msg{s.P}{pascal(k)}'
            if nm in ctxs: die(f'message name already exists: {nm}')
            end = '{end_now}' if k in s.asks else '{end_wait}'; body = wrap(text)
            if not re.search(r'\{end_(wait|now|keep)\}', body): body += end
            s.msgname[k] = nm; s.msgs[k] = nxt; out += f'\nmsgctxt "{nm}"\nmsgid "{nxt:05d}"\nmsgstr "{body.replace(chr(34), chr(92) + chr(34))}"\n'; nxt += 1
        s.write('games/tbs/text/en.po', po.rstrip('\n') + '\n' + out)
    # ---- script -> C
    def cond(s, c):
        if 'flag' in c: return f'GameFlag_Get({s.F(c["flag"])})'
        if 'not_flag' in c: return f'!GameFlag_Get({s.F(c["not_flag"])})'
        if 'stage' in c: return f'GameFlag_Get({s.F("stage_" + c["stage"])})'
        if 'not_stage' in c: return f'!GameFlag_Get({s.F("stage_" + c["not_stage"])})'
        if 'won' in c: return f'GameFlag_Get({s.F(c["won"] + "_won")})'
        if 'has_item' in c: return f'PartyInventory_CountItem({c["has_item"]}) >= {int(c.get("count", 1))}'
        if 'coins_at_least' in c: return f'gSaveBlock.coins >= {int(c["coins_at_least"])}'
        if 'all' in c: return ' && '.join('(' + s.cond(x) + ')' for x in c['all'])
        if 'any' in c: return ' || '.join('(' + s.cond(x) + ')' for x in c['any'])
        die(f'unknown condition {c}')
    def F(s, k): return s.flags[k][0] if k in s.flags else (k if k.startswith('FLAG_') else die(f'unknown flag "{k}" (declare it in flags or use FLAG_*)'))
    def M(s, k): return s.msgname[k] if k in s.msgname else die(f'unknown message "{k}"')
    def code(s, ops, actor, ind=1):
        P = '    ' * ind; o = []
        for op in ops:
            if 'say' in op: o.append(f'{P}{s.fn}_Say({actor}, {s.M(op["say"])});')
            elif 'say_leader' in op: o.append(f'{P}{s.fn}_Say(ACTOR_PARTY_LEADER, {s.M(op["say_leader"])});')
            elif 'ask' in op:
                y = s.code(op.get('yes', []), actor, ind + 1) or [P + '    /* yes: nothing */']; n_ = s.code(op.get('no', []), actor, ind + 1) or [P + '    /* no: nothing */']
                o += [f'{P}if ({s.fn}_Ask({actor}, {s.M(op["ask"])})) {{', *y, f'{P}}} else {{', *n_, f'{P}}}']
            elif 'if' in op:
                o.append(f'{P}if ({s.cond(op["if"])}) {{'); o += s.code(op.get('then', []), actor, ind + 1)
                if op.get('else'): o.append(f'{P}}} else {{'); o += s.code(op['else'], actor, ind + 1)
                o.append(f'{P}}}')
            elif 'set' in op: o.append(f'{P}GameFlag_Set({s.F(op["set"])});')
            elif 'clear' in op: o.append(f'{P}GameFlag_Clear({s.F(op["clear"])});')
            elif 'stage' in op: o.append(f'{P}GameFlag_Set({s.F("stage_" + op["stage"])});')
            elif 'give_coins' in op:
                once = f'!GameFlag_Get({s.F(op["once_flag"])})' if op.get('once_flag') else '1'
                o += [f'{P}if ({once}) {{', *([f'{P}    GameFlag_Set({s.F(op["once_flag"])});'] if op.get('once_flag') else []), f'{P}    {s.fn}_Coins({int(op["give_coins"])});', f'{P}}}']
            elif 'give_item' in op:
                full = s.code([{'say': op['full_say']}], actor, ind + 2) if op.get('full_say') else [P + '        /* no room: stay silent, nothing is marked given */']
                once = op.get('once_flag'); setf = [f'{P}        GameFlag_Set({s.F(once)});'] if once else []
                guard = f'!GameFlag_Get({s.F(once)})' if once else '1'; n = int(op.get('count', 1))
                if n > 1:
                    # No interactive gift routine inside the transaction: each native Add must
                    # succeed before flags or receipt text. A rejected batch restores all slots.
                    o += [f'{P}if ({guard}) {{', f'{P}    if (!{s.fn}_GiveBatch({op["give_item"]}, {n})) {{', *full, f'{P}    }} else {{', *setf,
                          f'{P}        {s.fn}_BatchReceipt({op["give_item"]});', f'{P}    }}', f'{P}}}']
                else:
                    o += [f'{P}if ({guard}) {{', f'{P}    if (PartyInventory_HasSpace() == 0) {{', *full, f'{P}    }} else if (PartyInventory_GiveItem({op["give_item"]}, 0) != -1) {{', *setf, f'{P}    }}', f'{P}}}']
            elif 'take_coins' in op: o.append(f'{P}Party_AdjustCoins(-{int(op["take_coins"])});')
            elif 'take_item' in op:
                n = int(op.get('count', 1))
                o += [f'{P}PartyInventory_Remove({op["take_item"]});'] if n == 1 else [f'{P}{s.fn}_Take({op["take_item"]}, {n});']
            elif 'battle' in op:
                if not isinstance(op['battle'], str) or op['battle'] not in s.cfg.get('battles', {}): die(f'unknown battle {op["battle"]!r}')
                o.append(f'{P}{s.fn}_Battle{pascal(op["battle"])}();')
            else: die(f'unknown step {op}')
        return o
    def walk(s, ops, fn):
        for op in ops:
            fn(op)
            for k in ('yes', 'no', 'then', 'else'): s.walk(op.get(k, []), fn)
    def blocks(s):
        for n in s.cfg['npcs']:
            yield n, 'talk', n
            if 'mind_read' in n: yield n, 'mind_read', n['mind_read']
    def all_ops(s):
        out = []
        for _n, _k, b in s.blocks():
            for g in b.get('when', []): s.walk(g['script'], out.append)
            s.walk(b.get('script', []), out.append)
        return out
    def scene_sources(s):
        """The scene file and the local includes it names (quote form), for constants and handler definitions."""
        scene = s.cfg['scene_file']; base = (s.repo / scene).parent; out = [s.read(scene)]
        for inc in re.findall(r'#include\s+"([^"]+)"', out[0]):
            p = base / inc
            if p.exists() and p.suffix in ('.inc', '.h', '.c'): out.append(s.read(str(p.relative_to(s.repo))))
        return out
    def resolve(s):
        if not hasattr(s, '_res'):
            texts = s.scene_sources() + [p.read_text(errors='replace') for p in sorted((s.repo / 'games/tbs/include').glob('*.h'))]
            s._res = resolver(texts)
        return s._res
    def chain(s, rows, ret=True):
        """Reproduce Scene_FindTrigger's first match over the actor's original rows of this kind, as an if/else-if chain."""
        src = '\n'.join(s.scene_sources()); o = []
        for i, r in enumerate(rows):
            if r['kind'] == 'EVENT':
                sig = re.search(r'\b' + r['name'] + r'\s*\(([^)]*)\)\s*\{', src)
                if not sig: die(f'cannot find the definition of existing handler {r["name"]} to chain to')
                call = [f'        {r["name"]}({"actor" if "s32" in sig.group(1) else ""});']
            else: call = ['        Event_Start();', f'        {s.fn}_Say(actor, {r["name"]});', '        Event_End();']
            c = cond_c(r['cond'])
            if c == '1': head = '    {' if i == 0 else '    } else {'
            else: head = ('    if' if i == 0 else '    } else if') + f' ({c}) {{'
            o += [head, *call, *(['        return;'] if ret else [])]
            if c == '1': break   # later rows can never match
        return o + ['    }'] if o else o
    def handler(s, n, kind, b, rows):
        name = f'{s.fn}_{"Talk" if kind == "talk" else "MindRead"}{pascal(n["name"])}'
        f = [f'static void {name}(s32 actor) {{']
        for g in b.get('when', []):
            f += [f'    if ({s.cond(g["if"])}) {{', '        Event_Start();', *s.code(g['script'], 'actor', 2), '        Event_End();', '        return;', '    }']
        if 'script' in b:
            # chain_first: the original line (its first matching row) first, then the quest.
            if b.get('chain_first'): f += s.chain(rows, ret=False)
            f += ['    Event_Start();', *s.code(b['script'], 'actor', 1), '    Event_End();']
        else: f += s.chain(rows)
        f.append('}'); return name, f
    def battle_fn(s, key, b):
        pend, scene = s.F(key + '_pending'), b['return_scene']
        backdrop = [f'        gSaveBlock.special = (u16)(s32)&{b["backdrop"]};'] if b.get('backdrop') else []
        music = [f'        gSaveBlock.battleMusic = {b["music"]};'] if b.get('music') else []
        return [f'/* Requests {b["formation"]} the way the campaign\'s scripted battles do; a refused request restores everything it touched. */',
                f'static void {s.fn}_Battle{pascal(key)}(void) {{', '    s16 oldSpecial, oldMusic;',
                '    if (gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;',
                '    oldSpecial = gSaveBlock.special;', '    oldMusic = gSaveBlock.battleMusic;',
                f'    Field_RequestBattleFromEncounterTable({b["zone"]}, {int(b.get("slot", 0))});',
                f'    if (gFieldWork->encounter == {b["formation"]}) {{', *backdrop, *music,
                '        /* Do not leave an unrelated previous victory count armed. */', '        gSaveBlock.sequenceResult = 0;',
                f'        GameFlag_Set({pend});', f'        Event_SetAfterBattleDestination((s32)&{scene}, {b["return_entrance"]});',
                '        Event_SetDefeatDestination(-1, -1);', '        Battle_SetType(BATTLE_TYPE_SCRIPTED);',
                '    } else {', '        gFieldWork->encounter = 0;', '        gSaveBlock.special = oldSpecial;', '        gSaveBlock.battleMusic = oldMusic;', '    }', '}']
    def puzzle_fn(s, key, p):
        name, lines = {'growth_vine': s.growth_fn, 'frost_pillar': s.frost_fn, 'reveal_hollow': s.reveal_fn,
                       'force_topple': s.force_fn, 'flag_cells': s.cells_fn}.get(p['kind'], s.pillar_fn)(key, p)
        if 'requires' in p and p['kind'] != 'flag_cells':
            # A chained puzzle: until the flag it requires is set, its cast changes nothing.
            i = next(j for j, l in enumerate(lines) if l.startswith('static void'))
            lines = lines[:i + 1] + [f'    if (!GameFlag_Get({s.F(p["requires"])})) return;'] + lines[i + 1:]
        return name, lines

    def reveal_fn(s, key, p):
        """Reveal's event, as ValeCave_RevealHiddenTile (MapGrid_CopyCells over the hidden cells), kept once found."""
        F = s.F(p['flag']); x, y, w, h = p['cells']; ox, oy = p['open_from']
        name = f'{s.fn}_Reveal{camel(key)}'
        return name, [f'/* Puzzle {key}: Reveal anywhere here uncovers the hollow at cells {x},{y} {w}x{h} (kept at {ox},{oy}). */',
                      f'static void {name}(void) {{', f'    if (GameFlag_Get({F})) return;',
                      f'    MapGrid_CopyCells({ox}, {oy}, {w}, {h}, {x}, {y});',
                      f'    GameFlag_Set({F});', '    Sound_PlaySong(SE_STONE_RUMBLE);', '}']

    def force_fn(s, key, p):
        """Force's event: the actor topples to `land` and the cells it spans take the attributes kept at attrs_from."""
        F = s.F(p['flag']); x, y, w, h = p['cells']; ax, ay = p['attrs_from']; lx, ly = p['land']
        name = f'{s.fn}_Topple{camel(key)}'
        return name, [f'/* Puzzle {key}: Force on actor {p["actor"]} topples it to {lx},{ly}; cells {x},{y} {w}x{h} become passable. */',
                      f'static void {name}(void) {{', '    Event_Start();',
                      f'    Import_ActorSetPosition({p["actor"]}, PIXELS({lx * 16 + 8}), PIXELS({ly * 16 + 8}));',
                      f'    Actor_GetById({p["actor"]})->collisionFlags = (u8)~ACTOR_SOLID;',
                      f'    MapGrid_CopyCellAttributes({ax}, {ay}, {w}, {h}, {x}, {y});',
                      '    Sound_PlaySong(SE_STONE_RUMBLE);', f'    GameFlag_Set({F});', '    Event_End();', '}']

    def cells_fn(s, key, p):
        """A state set elsewhere, shown here: cells take what open_from keeps (pictures and attributes)."""
        x, y, w, h = p['cells']; ox, oy = p['open_from']
        name = f'{s.fn}_State{camel(key)}'
        return name, [f'/* State {key}: once {p["flag"]} is set (elsewhere), cells {x},{y} {w}x{h} here show what {ox},{oy} keeps. */',
                      f'static void {name}(void) {{', f'    MapGrid_CopyCells({ox}, {oy}, {w}, {h}, {x}, {y});', '}']

    def growth_fn(s, key, p):
        """Growth's event, as AlpineCrossing_GrowSprout: the vine's cells take climbable attributes and the sprout stops
        blocking. Also run on entry when the flag is set, after the sprout is shown grown."""
        F = s.F(p['flag']); x, y, w, h = p['cells']; ax, ay = p['attrs_from']
        name = f'{s.fn}_Grow{camel(key)}'
        return name, [f'/* Puzzle {key}: Growth on the sprout (actor {p["actor"]}) grows a vine over cells {x},{y} {w}x{h}. */',
                      f'static void {name}(void) {{', '    Event_Start();',
                      f'    MapGrid_CopyCellAttributes({ax}, {ay}, {w}, {h}, {x}, {y});',
                      f'    Actor_GetById({p["actor"]})->collisionFlags = (u8)~ACTOR_SOLID;',
                      f'    GameFlag_Set({F});', '    Event_End();', '}']

    def frost_fn(s, key, p):
        """Frost's event, as AlpineCrossing_FreezePuddle: the ice pillar stops moving and can no longer be pushed, and
        the cells it opens take the attributes kept at attrs_from."""
        F = s.F(p['flag']); x, y, w, h = p['cells']; ax, ay = p['attrs_from']
        name = f'{s.fn}_Freeze{camel(key)}'
        return name, [f'/* Puzzle {key}: Frost on the puddle (actor {p["actor"]}) raises an ice pillar; cells {x},{y} {w}x{h} open. */',
                      f'static void {name}(void) {{', '    Event_Start();',
                      f'    Actor_GetById({p["actor"]})->collisionFlags &= (u8)~ACTOR_PUSHABLE;',
                      f'    Actor_GetById({p["actor"]})->motionFlags = 0;',
                      f'    MapGrid_CopyCellAttributes({ax}, {ay}, {w}, {h}, {x}, {y});',
                      '    WaitFrames(1);', f'    GameFlag_Set({F});', '    Event_End();', '}']

    def pillar_fn(s, key, p):
        """Move's after-cast event for a pillar_plate puzzle, as the campaign's own pillar events are written (Goma
        Cave, Altmiller Cave): the cast slides the pillar natively; this reads the cell it landed on and, on the plate,
        copies the open cells over the gate and sets the puzzle's flag."""
        F = s.F(p['flag']); tx, ty = p['target']; gx, gy, gw, gh = p['gate']; ox, oy = p['open_from']
        name = f'{s.fn}_Pillar{camel(key)}'
        return name, [f'/* Puzzle {key}: Move the stone pillar (actor {p["actor"]}) onto the plate at cell {tx},{ty} to open cells {gx},{gy} {gw}x{gh}. */',
                      f'static void {name}(void) {{',
                      f'    struct Actor *pillar = Actor_GetById({p["actor"]});',
                      f'    if (pillar && !GameFlag_Get({F}) && pillar->x.fixed >> 20 == {tx} && pillar->z.fixed >> 20 == {ty}) {{',
                      f'        MapGrid_CopyMetatileCellsRect({ox}, {oy}, {gw}, {gh}, {gx}, {gy});',
                      '        MapGrid_CenterOnFollowedPoint();    /* redraw the room: the bars vanish on screen at once */',
                      f'        GameFlag_Set({F});', '        Sound_PlaySong(SE_STONE_RUMBLE);', '    }', '}']
    def on_enter(s):
        f = [f'/* Called from the scene initializer: only the exact defeated count on the exact return entrance is a victory, never a retreat or a stale result. */',
             f'static void {s.fn}_OnEnter(void) {{']
        for key, p in s.cfg.get('puzzles', {}).items():
            F = s.F(p['flag'])
            if p['kind'] in ('reveal_hollow', 'flag_cells', 'force_topple'):
                name, _ = s.puzzle_fn(key, {k_: v_ for k_, v_ in p.items() if k_ != 'requires'})
                if p['kind'] == 'reveal_hollow':
                    x, y, w, h = p['cells']; ox, oy = p['open_from']
                    act = [f'        MapGrid_CopyCells({ox}, {oy}, {w}, {h}, {x}, {y});']
                elif p['kind'] == 'flag_cells':
                    act = [f'        {name}();']
                else:
                    x, y, w, h = p['cells']; ax, ay = p['attrs_from']; lx, ly = p['land']
                    act = [f'        if (Actor_GetById({p["actor"]})) {{ Import_ActorSetPosition({p["actor"]}, PIXELS({lx * 16 + 8}), PIXELS({ly * 16 + 8}));',
                           f'            Actor_GetById({p["actor"]})->collisionFlags = (u8)~ACTOR_SOLID; }}',
                           f'        MapGrid_CopyCellAttributes({ax}, {ay}, {w}, {h}, {x}, {y});']
                f += [f'    if (gSaveBlock.sceneId == (s32)&{p["scene"]} && GameFlag_Get({F})) {{'] + act + ['    }']
                continue
            if p['kind'] in ('growth_vine', 'frost_pillar'):
                # Shown grown / frozen, then the same event restores the cells (as Alpine Crossing's initializer).
                anim = f'{upper(s.cfg["id"])}_SPROUT_GROWN' if p['kind'] == 'growth_vine' else f'{upper(s.cfg["id"])}_PUDDLE_FROZEN'
                name, _ = s.puzzle_fn(key, p)
                f += [f'    if (gSaveBlock.sceneId == (s32)&{p["scene"]} && GameFlag_Get({F})) {{',
                      f'        Import_ActorSetAnimation({p["actor"]}, {anim});', f'        {name}();', '    }']
                continue
            # A solved puzzle stays solved: its way is reopened on every entry and the pillar stands on its plate.
            tx, ty = p['target']; gx, gy, gw, gh = p['gate']; ox, oy = p['open_from']
            f += [f'    if (gSaveBlock.sceneId == (s32)&{p["scene"]} && GameFlag_Get({F})) {{',
                  f'        MapGrid_CopyMetatileCellsRect({ox}, {oy}, {gw}, {gh}, {gx}, {gy});',
                  f'        if (Actor_GetById({p["actor"]})) Import_ActorSetPosition({p["actor"]}, PIXELS({tx * 16 + 8}), PIXELS({ty * 16 + 8}));',
                  '    }']
        for key, b in s.cfg.get('battles', {}).items():
            pend, won = s.F(key + '_pending'), s.F(key + '_won')
            f += [f'    if (gSaveBlock.sceneId == (s32)&{b["return_scene"]}) {{',
                  f'        if (GameFlag_Get({pend}) && !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&',
                  f'            gSaveBlock.entrance == {b["return_entrance"]} && gSaveBlock.sequenceResult == {int(b["enemies"])})',
                  f'            GameFlag_Set({won});', f'        GameFlag_Clear({pend});', '    }']
        return f + ['}']
    def check_symbols(s):
        """Names a battle uses must already exist: combat data is not generated here."""
        if s.cfg.get('battles'):
            # Quest completion compares the native defeated count exactly. Validate the
            # requested formation and count in the target checkout, before allocating.
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'battleforge'))
            from quest_binding import review
            try:
                s.battle_bindings = review(s.cfg['battles'], s.repo)
            except (OSError, ValueError, KeyError) as exc:
                die(str(exc))
        # staged copies first: a scene generated in the same transaction (Map Factory integrate) is declared there
        inc = '\n'.join(s.files.get(str(p.relative_to(s.repo))) or p.read_text(errors='replace')
                        for p in (s.repo / 'games/tbs/include').rglob('*.h')); src = '\n'.join(s.scene_sources())
        for key, b in s.cfg.get('battles', {}).items():
            for nm in (b['zone'], b['formation'], b.get('music'), b['return_entrance']):
                if isinstance(nm, str) and not re.search(r'\b' + nm + r'\b', inc + src): die(f'battle {key}: {nm} is not defined in include/ or the scene sources')
            for nm in (b['return_scene'], b.get('backdrop')):
                if nm and not re.search(r'\b' + nm + r'\b', src + inc): die(f'battle {key}: {nm} is not declared for this scene')
    def generate(s):
        s.asks = {op['ask'] for op in s.all_ops() if 'ask' in op}
        s.check_symbols(); s.allocate_flags(); s.allocate_messages(); fn = s.fn; ops = s.all_ops()
        body = [f'/* Generated by quest_gen from quest "{s.cfg["id"]}". Edit the config, not this file. */',
                f'static void {fn}_Say(s32 actor, s32 message) {{ Event_SetMessageId(message); Event_ShowMessageAndWait(actor, 0); }}']
        if s.asks: body.append(f'static s32 {fn}_Ask(s32 actor, s32 message) {{ Event_SetMessageId(message); Event_OpenMessage(actor, 0); return Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0; }}')
        if any('give_coins' in op for op in ops):
            body.append(f'static void {fn}_Coins(s32 coins) {{ s32 before = gSaveBlock.coins; s32 got = Party_AdjustCoins(coins) - before; if (got > 0) {{ MessageArgument_Push(got, MESSAGE_ARGUMENT_NUMBER); FieldMessage_Show(MsgGotCoins, FIELD_MESSAGE_ZOOM); }} }}')
        if any('give_item' in op and op.get('count', 1) > 1 for op in ops):
            body += gift_batch_source(fn).splitlines()
        if any('take_item' in op and op.get('count', 1) > 1 for op in ops):
            body.append(f'static void {fn}_Take(s32 item, s32 count) {{ while (count-- > 0) PartyInventory_Remove(item); }}')
        for key, b in s.cfg.get('battles', {}).items(): body += s.battle_fn(key, b)
        rows_to_add = []
        for key, p in s.cfg.get('puzzles', {}).items():
            name, f = s.puzzle_fn(key, p); body += f
            if p['kind'] == 'flag_cells':
                continue                     # no cast: shown on entry only
            rel, _ = s.find_table(p['table'])
            if p['kind'] == 'reveal_hollow':
                # As Vale Cave's row: Reveal anywhere in the scene, while it acts.
                rows_to_add.append((rel, p['table'], f'{{ PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS), 0, {s.F(p["flag"])}, EVENT({name}) }},'))
                continue
            # Growth, Frost and Force rows carry their flag as the condition, as Alpine Crossing's and Mogall Forest's do.
            cond = 'CONDITION_ALWAYS' if p['kind'] == 'pillar_plate' else s.F(p['flag'])
            rows_to_add.append((rel, p['table'], f'{{ PSYNERGY_ON_ACTOR({ABILITY[p["kind"]]}), {p["actor"]}, {cond}, EVENT({name}) }},'))
        kinds = {p['kind'] for p in s.cfg.get('puzzles', {}).values()}
        if kinds & {'growth_vine', 'frost_pillar'}:
            # Scene-local in the campaign (alpine_crossing_lama_temple.c): spr_238 frame 4 is the grown vine,
            # spr_227 frame 5 the still ice pillar. Named per quest so no scene's own enum collides.
            body.insert(1, f'enum {{ {upper(s.cfg["id"])}_SPROUT_GROWN = 4, {upper(s.cfg["id"])}_PUDDLE_FROZEN = 5 }};')
        if s.cfg.get('battles') or s.cfg.get('puzzles'): body += s.on_enter()
        for n, kind, b in s.blocks():
            rel, txt = s.find_table(n['table']); rows = self_rows(txt, n['table'], n['actor'], kind, s.resolve())
            name, f = s.handler(n, kind, b, rows); body += f
            rows_to_add.append((rel, n['table'], f'{{ {KINDS[kind]}, {n["actor"]}, CONDITION_ALWAYS, EVENT({name}) }},'))
        text = '\n'.join(body) + '\n'
        heads = [h for h, need in (('item_ids.h', 'ITEM_' in text), ('heart_campaign.h', 'FORMATION_' in text), ('songs.h', 'SE_' in text or 'MUS_TREASURE_FOUND' in text), ('game/item.h', '_GiveBatch(' in text)) if need and not re.search(r'#include\s+"' + h, '\n'.join(s.scene_sources()))]
        text = ''.join(f'#include "{h}"\n' for h in heads) + text
        s.write(f'games/tbs/src/scene/quest_{s.cfg["id"]}.inc', text)
        s.add_imports(text)
        scene = s.cfg['scene_file']; sc = s.read(scene); anchor = s.cfg['include_after']; line = f'#include "quest_{s.cfg["id"]}.inc"'
        if f'#include "{anchor}"' not in sc: die(f'include anchor {anchor} not found in {scene}')
        if line in sc: die(f'{scene} already includes quest_{s.cfg["id"]}.inc')
        sc = sc.replace(f'#include "{anchor}"', f'#include "{anchor}"\n{line}', 1); s.write(scene, sc)
        if ('ABILITY_MIND_READ' in ''.join(r for _, _, r in rows_to_add) or 'ABILITY_MOVE' in ''.join(r for _, _, r in rows_to_add)) and 'ability_ids.h' not in sc: die(f'{scene} does not include ability_ids.h (needed for the Mind Read row)')
        if s.cfg.get('battles') or s.cfg.get('puzzles'): s.add_hook(line)
        for rel, tbl, row in rows_to_add:
            txt = s.read(rel)
            # Top of the table: first match for this actor whatever rows follow.
            txt, n_ = re.subn(r'(static struct Trigger ' + tbl + r'\[\] = \{\n)', lambda m: m.group(1) + '    ' + row + '\n', txt, count=1)
            if n_ != 1: die(f'cannot insert into {tbl}')
            s.write(rel, txt)
    def add_hook(s, include_line):
        h = s.cfg['enter_hook']; rel = h['file']; txt = s.read(rel); after = h['after']
        if txt.count(after) != 1: die(f'enter_hook: "{after}" must occur exactly once in {rel} (found {txt.count(after)})')
        scene = s.cfg['scene_file']; sc = s.files[scene]
        if rel == scene:
            if sc.index(after) < sc.index(include_line): die('enter_hook line comes before the quest include; the call would precede its definition')
        else:
            inc = f'#include "{Path(rel).name}"'
            if inc not in sc or sc.index(inc) < sc.index(include_line): die(f'enter_hook file {rel} must be included by {scene} after the quest include')
        i = txt.index(after) + len(after); ind = re.match(r'[ \t]*', txt[txt.rfind('\n', 0, txt.index(after)) + 1:]).group(0)
        call = f'\n{ind}{s.fn}_OnEnter();'
        s.write(rel, txt[:i] + call + txt[i:])
    def add_imports(s, text):
        imp = f'games/tbs/src/scene/import/{Path(s.cfg["scene_file"]).stem}.s'
        if not (s.repo / imp).exists(): die(f'no overlay import file {imp}; cannot verify imports')
        it = s.read(imp); have = set(re.findall(r'\.set import\.(\w+)', it))
        importable = set(re.findall(r'^\s*import\s+(\w+),', (s.repo / 'games/tbs/src/system/overlay.inc').read_text(), re.M))
        called = set(re.findall(r'\b([A-Z]\w*_\w+)\s*\(', text))
        missing = sorted(c for c in called & importable if c not in have)
        if missing:
            ins = ''.join(f'\t.set import.{c}, 1\n' for c in missing); m = re.search(r'^\t\.include [^\n]*overlay\.inc[^\n]*\n', it, re.M)
            s.write(imp, (it[:m.start()] + ins + it[m.start():]) if m else it.rstrip('\n') + '\n' + ins)
    def find_table(s, tbl):
        for p in sorted((s.repo / 'games/tbs/src/scene').glob('*')):
            if p.suffix in ('.c', '.inc') and re.search(r'struct Trigger ' + tbl + r'\[\]', p.read_text(errors='replace')): rel = str(p.relative_to(s.repo)); return rel, s.read(rel)
        die(f'trigger table {tbl} not found')
def gift_batch_source(fn):
    """Use the real synchronous PartyInventory_Add; never guess remaining stack capacity.

    Inventory_AddItem changes only the packed inventory slots. No yielding event call,
    flag, sound or message occurs until the entire batch has succeeded. Preserve the
    existing full-bag refusal even if an existing stack could still accept items.
    """
    return f"""/* All-or-nothing multi-item reward; native Add handles stack caps and party order. */
static s32 {fn}_GiveBatch(s32 item, s32 count) {{
    s16 members[10];
    u16 previous[8][INVENTORY_SLOTS];
    s32 n, i, j;
    if (count < 2 || count > 240 || !(Item_GetDirect(item)->flags & ITEM_STACKABLE) || !PartyInventory_HasSpace()) return 0;
    n = Party_ListMembers(members);
    if (n < 1 || n > 8) return 0;
    for (i = 0; i < n; i++) {{
        struct Unit *unit = Unit_Get(members[i]);
        for (j = 0; j < INVENTORY_SLOTS; j++) previous[i][j] = unit->inventory[j];
    }}
    while (count-- > 0) {{
        if (PartyInventory_Add(item) == -1) {{
            for (i = 0; i < n; i++) {{
                struct Unit *unit = Unit_Get(members[i]);
                for (j = 0; j < INVENTORY_SLOTS; j++) unit->inventory[j] = previous[i][j];
            }}
            return 0;
        }}
    }}
    return 1;
}}
/* Receipt is deliberately noninteractive until the whole batch has been granted. */
static void {fn}_BatchReceipt(s32 item) {{
    Sound_PlaySong(MUS_TREASURE_FOUND);
    MessageArgument_Push(item, MESSAGE_ARGUMENT_ITEM);
    FieldMessage_Show(MsgColossoIsaacGotItem, 3);
}}"""

def build(cfg, repo, owner):
    validate(cfg); g = Gen(cfg, repo, owner); g.generate(); return g
def diff_of(g):
    d = ''
    for rel, new in g.files.items():
        if new != g.orig.get(rel, ''): d += ''.join(difflib.unified_diff(g.orig.get(rel, '').splitlines(True), new.splitlines(True), f'a/{rel}', f'b/{rel}'))
    return d
def run(argv):
    mode, cfgp, repo = argv[1], Path(argv[2]), Path(argv[3]).resolve()
    # The owner decides the flag range (claude 0xd00-0xebf, gpt 0xb13-0xcff); there is no default.
    owner = argv[argv.index('--owner') + 1] if '--owner' in argv else __import__('os').environ.get('ASHFALL_OWNER')
    if not owner: die('--owner claude|gpt is required (or ASHFALL_OWNER): flags are allocated only inside the owner\'s range')
    cfg = json.loads(cfgp.read_text())
    g = build(cfg, repo, owner)
    if 'progression_review' in cfg:
        from progression_review import review
        result = review(cfg)
        if result['status'] != 'static_pass':
            die('progression review refused ' + mode + ': ' + json.dumps(result))
    if mode == 'plan':
        print(diff_of(g)); print(f'# plan: {sum(1 for r, n in g.files.items() if n != g.orig.get(r, ""))} files; flags {[(n, hex(v)) for n, v in g.flags.values()]}; messages {g.msgs}'); return 0
    for rel, new in g.files.items():
        if new != g.orig.get(rel, ''): (repo / rel).write_text(new, encoding='utf-8')
    print(f'applied to {repo}: {len(g.files)} files; flags {[(n, hex(v)) for n, v in g.flags.values()]}'); return 0
if __name__ == '__main__': sys.exit(run(sys.argv))

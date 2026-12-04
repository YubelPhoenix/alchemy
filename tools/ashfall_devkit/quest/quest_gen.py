#!/usr/bin/env python3
"""Ashfall quest/event generator v1 (host tool; evidence: generates source, compile/emulator evidence comes from the pipeline you run it in).
  quest_gen.py plan  CONFIG.json REPO [--owner WHO]         print a reviewable unified diff; touches nothing
  quest_gen.py apply CONFIG.json REPO [--owner WHO]         write the changes into REPO (use an isolated worktree/copy), all-or-nothing
Generates: flags (allocated in 0xa0d-0xee1, never reusing a used value, defined in flags.h; the define is the registration), append-only messages (contiguous IDs at the end of games/tbs/text/en.po,
wrapped to 27 cols x 3 rows), one generated scene include `quest_<id>.inc` (event functions), one `#include` line and one trigger row per NPC.
Never edits an existing function, message or trigger row. Trigger rule (Scene_FindTrigger = FIRST match): per NPC actor the existing TALK rows are inspected:
  none                       -> insert our row
  exactly one, CONDITION_ALWAYS -> insert ours BEFORE it and CHAIN to the original handler when the quest has nothing to say (behaviour preserved)
  anything else               -> REJECT with a clear message (conditional multi-row actors need manual wiring)
Overlay imports: every engine symbol the generated code uses is added to games/tbs/src/scene/import/<scene>.s as `.set import.X, 1` when missing (an unimported symbol is a link error).
Not implemented in v1 (rejected, never silently skipped): battle steps, Mind Read, gold-cap reward text beyond the native receipt, item-count>1 deliveries.
Chain semantics: with "chain_first" the NPC's ORIGINAL conversation (message or service handler) runs first, then the quest script; without it the quest script replaces it only when
a "script" is given (guards in "when" fall through to the original). Flags come from the target tree's tools/ashfall_qa/flag_registry.py and skip every value named in flags.h text (comments, ranges).
Reward flags are set only after the item/coins are confirmed given. Config schema: see example_*.json."""
import difflib, json, re, sys
from pathlib import Path
LO, HI = 0xa0d, 0xee1; RETIRED = {0xa03, 0xa06, 0xa08, 0xa09}
class Err(SystemExit): pass
def die(m): raise Err('quest_gen: ' + m)
def pascal(s): return ''.join(w.capitalize() for w in re.split(r'[^A-Za-z0-9]+', s) if w)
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
def allocate_values(repo, name, n):
    fr = flag_module(repo); banned = reserved_in_flags_h(repo); got = []; reg = {'allocations': {}}
    for _ in range(n):
        for _try in range(4096):
            try: v = fr.allocate(repo, name, 1, '', reg)[0]
            except Exception as e: die(f'allocator failed: {e}')
            reg['allocations'][hex(v)] = {'owner': name}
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
ITEM = re.compile(r'^ITEM_[A-Z0-9_]+$'); KEY = re.compile(r'^[a-z][a-z0-9_]*$')
STEPS = {'say', 'say_leader', 'ask', 'if', 'set', 'clear', 'give_coins', 'take_coins', 'give_item', 'take_item'}
def check_ops(ops, cfg, where):
    if not isinstance(ops, list): die(f'{where}: script must be a list')
    for op in ops:
        if not isinstance(op, dict): die(f'{where}: step must be an object: {op!r}')
        if any(k in op for k in ('battle', 'mind_read')): die(f'{where}: step {sorted(op)} is not implemented in v1')
        main = set(op) & STEPS
        if len(main) != 1: die(f'{where}: step needs exactly one action of {sorted(STEPS)}: {sorted(op)}')
        for k in ('give_coins', 'take_coins'):
            if k in op and (not isinstance(op[k], int) or isinstance(op[k], bool) or op[k] <= 0): die(f'{where}: {k} must be a positive integer')
        for k in ('give_item', 'take_item'):
            if k in op and not ITEM.match(str(op[k])): die(f'{where}: {k} must look like ITEM_NAME')
        for k in ('say', 'say_leader', 'ask', 'full_say'):
            if k in op and op[k] not in cfg['messages']: die(f'{where}: unknown message "{op[k]}"')
        if 'if' in op: check_ops(op.get('then', []), cfg, where); check_ops(op.get('else', []), cfg, where)
        if 'ask' in op: check_ops(op.get('yes', []), cfg, where); check_ops(op.get('no', []), cfg, where)
def validate(cfg):
    if not isinstance(cfg, dict): die('config must be an object')
    for k in ('id', 'scene_file', 'include_after', 'messages', 'npcs'):
        if k not in cfg: die(f'config missing "{k}"')
    if not re.fullmatch(r'[a-z][a-z0-9_]{1,30}', str(cfg['id'])): die('id must be lowercase letters/digits/underscore, 2-31 chars')
    if not isinstance(cfg['messages'], dict) or not cfg['messages']: die('messages must be a non-empty object')
    for k, v in cfg['messages'].items():
        if not KEY.match(k) or not isinstance(v, str) or not v.strip(): die(f'bad message "{k}"')
    fl = cfg.get('flags', [])
    if not isinstance(fl, list) or any(not KEY.match(str(k)) for k in fl) or len(set(fl)) != len(fl): die('flags must be a list of unique lowercase keys')
    if not isinstance(cfg['npcs'], list) or not cfg['npcs']: die('npcs must be a non-empty list')
    seen = set()
    for n in cfg['npcs']:
        for k in ('name', 'table', 'actor'):
            if k not in n: die(f'npc missing "{k}"')
        if not isinstance(n['actor'], int) or isinstance(n['actor'], bool) or n['actor'] < 0: die(f'npc {n["name"]}: actor must be a non-negative integer')
        if (n['table'], n['actor']) in seen: die(f'duplicate npc entry for {n["table"]} actor {n["actor"]}')
        seen.add((n['table'], n['actor']))
        for g in n.get('when', []):
            if 'if' not in g or 'script' not in g: die(f'npc {n["name"]}: each "when" needs "if" and "script"')
            check_ops(g['script'], cfg, n['name'])
        check_ops(n.get('script', []), cfg, n['name'])
class Gen:
    def __init__(s, cfg, repo, owner):
        s.cfg, s.repo, s.owner = cfg, repo, owner; s.files = {}; s.orig = {}
        s.qid = upper(cfg['id']); s.P = pascal(cfg['id']); s.flags = {}; s.msgs = {}; s.msgname = {}
    def read(s, rel):
        if rel not in s.files: s.orig[rel] = s.files[rel] = (s.repo / rel).read_text(encoding='utf-8')
        return s.files[rel]
    def write(s, rel, txt):
        if rel not in s.orig: s.orig[rel] = (s.repo / rel).read_text(encoding='utf-8') if (s.repo / rel).exists() else ''
        s.files[rel] = txt
    def allocate_flags(s):
        names = set(re.findall(r'#define\s+(FLAG_\w+)', s.read('games/tbs/include/flags.h'))); keys = s.cfg.get('flags', [])
        for k, v in zip(keys, allocate_values(s.repo, f'FLAG_{s.qid}', len(keys))):
            nm = f'FLAG_{s.qid}_{upper(k)}'
            if nm in names: die(f'flag name already exists: {nm}')
            s.flags[k] = (nm, v)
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
        if 'has_item' in c: return f'PartyInventory_CountItem({c["has_item"]}) > 0'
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
            elif 'give_coins' in op:
                once = f'!GameFlag_Get({s.F(op["once_flag"])})' if op.get('once_flag') else '1'
                o += [f'{P}if ({once}) {{', *( [f'{P}    GameFlag_Set({s.F(op["once_flag"])});'] if op.get('once_flag') else []), f'{P}    {s.fn}_Coins({int(op["give_coins"])});', f'{P}}}']
            elif 'give_item' in op:
                full = s.code([{'say': op['full_say']}], actor, ind + 2) if op.get('full_say') else [P + '        /* no room: stay silent, nothing is marked given */']
                once = op.get('once_flag'); setf = [f'{P}        GameFlag_Set({s.F(once)});'] if once else []
                guard = f'!GameFlag_Get({s.F(once)})' if once else '1'
                # the once-flag is set only after PartyInventory_GiveItem confirms (!= -1); a full bag or a failure leaves the reward claimable
                o += [f'{P}if ({guard}) {{', f'{P}    if (PartyInventory_HasSpace() == 0) {{', *full, f'{P}    }} else if (PartyInventory_GiveItem({op["give_item"]}, 0) != -1) {{', *setf, f'{P}    }}', f'{P}}}']
            elif 'take_coins' in op: o.append(f'{P}Party_AdjustCoins(-{int(op["take_coins"])});')
            elif 'take_item' in op: o.append(f'{P}PartyInventory_Remove({op["take_item"]});')
            elif any(k in op for k in ('battle', 'mind_read')): die(f'step {list(op)[0]} is not implemented in v1')
            else: die(f'unknown step {op}')
        return o
    def collect_asks(s, ops):
        for op in ops:
            if 'ask' in op: s.asks.add(op['ask']); s.collect_asks(op.get('yes', [])); s.collect_asks(op.get('no', []))
            if 'if' in op: s.collect_asks(op.get('then', [])); s.collect_asks(op.get('else', []))
    def generate(s):
        s.asks = set(); [(s.collect_asks(n.get('script', [])), [s.collect_asks(g['script']) for g in n.get('when', [])]) for n in s.cfg['npcs']]
        s.allocate_flags(); s.allocate_messages(); s.fn = f'Quest{s.P}'; body = [f'/* Generated by quest_gen from quest "{s.cfg["id"]}". Edit the config, not this file. */',
         f'static void {s.fn}_Say(s32 actor, s32 message) {{ Event_SetMessageId(message); Event_ShowMessageAndWait(actor, 0); }}',
         f'static s32 {s.fn}_Ask(s32 actor, s32 message) {{ Event_SetMessageId(message); Event_OpenMessage(actor, 0); return Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0; }}',
         f'static void {s.fn}_Coins(s32 coins) {{ s32 before = gSaveBlock.coins; s32 got = Party_AdjustCoins(coins) - before; if (got > 0) {{ MessageArgument_Push(got, MESSAGE_ARGUMENT_NUMBER); FieldMessage_Show(MsgGotCoins, FIELD_MESSAGE_ZOOM); }} }}']
        tag = {}
        for n in s.cfg['npcs']:
            tbl = n['table']; rel, txt = s.find_table(tbl); rows = self_rows(txt, tbl, n['actor'])
            handler = f'{s.fn}_Talk{pascal(n["name"])}'; chain_call = ''; chain_say = ''
            if len(rows) == 1 and rows[0]['cond'].strip() == 'CONDITION_ALWAYS':
                r = rows[0]
                if r['kind'] == 'EVENT':
                    sig = re.search(r'\b' + r['name'] + r'\s*\(([^)]*)\)\s*\{', s.scene_text())
                    if not sig: die(f'cannot find the definition of existing handler {r["name"]} to chain to')
                    chain_call = f'    {r["name"]}({"actor" if "s32" in sig.group(1) else ""});'
                else: chain_say = f'{s.fn}_Say({n["actor"]}, {r["name"]});'
            elif rows: die(f'{tbl} actor {n["actor"]}: {len(rows)} existing TALK row(s) {[r["cond"] for r in rows]}; v1 only chains a single CONDITION_ALWAYS row (would shadow or be shadowed)')
            fnb = [f'static void {handler}(s32 actor) {{']
            for g in n.get('when', []):
                fnb += [f'    if ({s.cond(g["if"])}) {{', '        Event_Start();', *s.code(g['script'], 'actor', 2), '        Event_End();', '        return;', '    }']
            if 'script' in n:
                if n.get('chain_first') and chain_call: fnb.append(chain_call)
                fnb.append('    Event_Start();')
                if n.get('chain_first') and chain_say: fnb.append('    ' + chain_say)
                fnb += [*s.code(n['script'], 'actor', 1), '    Event_End();']
            elif chain_call: fnb.append(chain_call)
            elif chain_say: fnb += ['    Event_Start();', '    ' + chain_say, '    Event_End();']
            fnb.append('}'); body += fnb
            tag[(tbl, n['actor'])] = (rel, n['actor'], handler, rows[0] if rows else None, tbl)
        text = '\n'.join(body) + '\n'
        if 'ITEM_' in text: text = '#include "item_ids.h"\n' + text
        s.write(f'games/tbs/src/scene/quest_{s.cfg["id"]}.inc', text)
        imp = f'games/tbs/src/scene/import/{Path(s.cfg["scene_file"]).stem}.s'
        if (s.repo / imp).exists():
            it = s.read(imp); have = set(re.findall(r'\.set import\.(\w+)', it))
            cand = ['Event_SetMessageId', 'Event_ShowMessageAndWait', 'Event_OpenMessage', 'Event_AskYesNoWithActorAnimation', 'Event_Start', 'Event_End', 'GameFlag_Get', 'GameFlag_Set', 'GameFlag_Clear',
                    'Party_AdjustCoins', 'MessageArgument_Push', 'FieldMessage_Show', 'PartyInventory_GiveItem', 'PartyInventory_HasSpace', 'PartyInventory_CountItem', 'PartyInventory_Remove', 'Actor_GetById']
            missing = [c for c in cand if re.search(r'\b' + c + r'\(', text) and c not in have]
            if missing:
                ins = ''.join(f'\t.set import.{c}, 1\n' for c in missing); m = re.search(r'^\t\.include [^\n]*overlay\.inc[^\n]*\n', it, re.M)
                s.write(imp, (it[:m.start()] + ins + it[m.start():]) if m else it.rstrip('\n') + '\n' + ins)
        else: die(f'no overlay import file {imp}; cannot verify imports')
        scene = s.cfg['scene_file']; sc = s.read(scene); anchor = s.cfg['include_after']
        if f'#include "{anchor}"' not in sc: die(f'include anchor {anchor} not found in {scene}')
        s.write(scene, sc.replace(f'#include "{anchor}"', f'#include "{anchor}"\n#include "quest_{s.cfg["id"]}.inc"', 1))
        for (_t, _a), (rel, actor, handler, first, tbl) in tag.items():
            txt = s.read(rel); row = f'{{ TRIGGER_TALK, {actor}, CONDITION_ALWAYS, EVENT({handler}) }},'
            if first: txt = txt.replace(first['text'], row + '\n    ' + first['text'], 1)
            else: txt = re.sub(r'(static struct Trigger ' + tbl + r'\[\] = \{\n)', lambda m: m.group(1) + '    ' + row + '\n', txt, 1)
            s.write(rel, txt)
    def scene_text(s): return s.read(s.cfg['scene_file']) + ''.join(s.read(str(p.relative_to(s.repo))) for p in (s.repo / 'games/tbs/src/scene').glob('alderwatch_*.inc') if s.cfg['scene_file'].endswith('alderwatch.c'))
    def find_table(s, tbl):
        for p in sorted((s.repo / 'games/tbs/src/scene').glob('*')):
            if p.suffix in ('.c', '.inc') and re.search(r'struct Trigger ' + tbl + r'\[\]', p.read_text(errors='replace')): rel = str(p.relative_to(s.repo)); return rel, s.read(rel)
        die(f'trigger table {tbl} not found')
def self_rows(txt, tbl, actor):
    m = re.search(r'struct Trigger ' + tbl + r'\[\] = \{(.*?)\n\};', txt, re.S)
    if not m: die(f'cannot parse table {tbl}')
    body = m.group(1)
    for r in re.finditer(r'\{\s*TRIGGER_TALK\s*,\s*([A-Za-z_]\w*)\s*,', body): die(f'{tbl}: TALK row with symbolic actor {r.group(1)}; v1 cannot prove it is not actor {actor}')
    if len(re.findall(r'TRIGGER_TALK\b', body)) != len(re.findall(r'\{\s*TRIGGER_TALK\s*,\s*\d+\s*,\s*[^,]+?\s*,\s*(?:EVENT|MSGNO)\(\s*\w+\s*\)\s*\}', body)): die(f'{tbl}: a TALK row has a form v1 cannot parse')
    out = []
    for r in re.finditer(r'\{\s*TRIGGER_TALK\s*,\s*(\d+)\s*,\s*([^,]+?)\s*,\s*(EVENT|MSGNO)\(\s*(\w+)\s*\)\s*\}\s*,?', m.group(1)):
        if int(r.group(1)) == int(actor): out.append(dict(cond=r.group(2), kind=r.group(3), name=r.group(4), text=r.group(0)))
    return out
def run(argv):
    mode, cfgp, repo = argv[1], Path(argv[2]), Path(argv[3]).resolve(); owner = argv[argv.index('--owner') + 1] if '--owner' in argv else 'QUEST_GEN'
    cfg = json.loads(cfgp.read_text()); validate(cfg); g = Gen(cfg, repo, owner); g.generate()
    diff = ''.join(difflib.unified_diff(*( [], [] ))) 
    for rel, new in g.files.items():
        if new != g.orig.get(rel, ''): diff += ''.join(difflib.unified_diff(g.orig.get(rel, '').splitlines(True), new.splitlines(True), f'a/{rel}', f'b/{rel}'))
    if mode == 'plan': print(diff); print(f'# plan: {sum(1 for r, n in g.files.items() if n != g.orig.get(r, ""))} files; flags {[ (n, hex(v)) for n, v in g.flags.values()]}; messages {g.msgs}'); return 0
    for rel, new in g.files.items():
        if new != g.orig.get(rel, ''): (repo / rel).write_text(new, encoding='utf-8')
    print(f'applied to {repo}: {len(g.files)} files; flags {[ (n, hex(v)) for n, v in g.flags.values()]}'); return 0
if __name__ == '__main__': sys.exit(run(sys.argv))

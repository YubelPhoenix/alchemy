#!/usr/bin/env python3
"""Ashfall Quest Factory: one quest config -> source, static checks and headless playthrough scenarios.

  quest_factory.py connected PLAN.json REPO --json OUT   shared source-bound NPC model; no native completion
  quest_factory.py check CONFIG.json REPO --owner claude|gpt [--json OUT]   validate, generate in memory, lint; touches nothing
  quest_factory.py plan  CONFIG.json REPO --owner claude|gpt                the reviewable diff (quest_gen plan)
  quest_factory.py apply CONFIG.json REPO --owner claude|gpt                write it (an isolated worktree), all-or-nothing
--owner picks the flag range from the working agreement (claude 0xd00-0xebf, gpt 0xb13-0xcff); there is no default.
  quest_factory.py test  CONFIG.json REPO --out DIR        after apply: write runner scenarios for the quest's paths

`test` reads the flag values the apply step allocated (flags.h) and message names, then simulates the quest:
  golden    every offer accepted, NPCs revisited in order until nothing changes; each battle fought; Mind Read lines
            checked; ends with a native save, a power-cycle reload, and a second round of talks that must change nothing
            (no duplicate rewards).
  decline   the first offer refused (cursor RIGHT = No), then accepted on a second talk (retry).
  full_bag  every party member's bag full at the first item reward: the reward must stay claimable.
Scenarios are DIAGNOSTIC starts (patched save: scene/position/flags/coins), ordinary key input afterwards; they are
evidence that the generated quest plays as configured, never natural campaign acceptance.

The `test` block of the config (all positions in pixels):
  "test": {"start": {"scene": "SceneId_X", "entrance": 1, "flags": [...], "coins": 100},
           "npcs": {"<npc name>": {"scene": "SceneId_X", "stand": [x, z], "face": "UP"}},
           "mind_read_shortcut": "0x88d", "items_not_held": ["ITEM_X"], "base_save": "goma-bridge-early.sav"}
`stand` is where the leader stands to talk (`tol`, default 10 px, how close the walker must get; `map`, the map
label such as "alderwatch/exterior", routes the walk around walls with the collision model) (the runner walks there with walk_to inside one scene; a different scene
starts a new diagnostic segment carrying the flags, and a segment that would need carried items is refused, not faked)."""
import copy, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import quest_gen as qg

def die(m): raise SystemExit('quest_factory: ' + m)

# ---- static checks --------------------------------------------------------------------------------------
def lint(cfg, g):
    """Problems in the quest graph that compile fine but play wrong. Returns (errors, warnings)."""
    err, warn = [], []
    used_msgs, set_flags, read_flags = set(), set(), set()
    def cond_flags(c):
        for k in ('flag', 'not_flag'):
            if k in c: read_flags.add(c[k])
        for k in ('stage', 'not_stage'):
            if k in c: read_flags.add('stage_' + c[k])
        if 'won' in c: read_flags.add(c['won'] + '_won')
        for k in ('all', 'any'):
            for x in c.get(k, []): cond_flags(x)
    def ops_walk(ops):
        for op in ops:
            for k in ('say', 'say_leader', 'ask', 'full_say'):
                if k in op: used_msgs.add(op[k])
            for k in ('set', 'clear'):
                if k in op: (set_flags if k == 'set' else read_flags).add(op[k])
            if 'stage' in op: set_flags.add('stage_' + op['stage'])
            if 'once_flag' in op: set_flags.add(op['once_flag']); read_flags.add(op['once_flag'])
            if 'battle' in op: set_flags.add(op['battle'] + '_won')
            if 'if' in op: cond_flags(op['if'])
            for k in ('yes', 'no', 'then', 'else'): ops_walk(op.get(k, []))
    for n, kind, b in g.blocks():
        guards = b.get('when', [])
        for i, gd in enumerate(guards):
            cond_flags(gd['if']); ops_walk(gd['script'])
            # A guard identical to an earlier one can never run.
            if any(guards[j]['if'] == gd['if'] for j in range(i)): err.append(f'{n["name"]} ({kind}): "when" #{i + 1} repeats an earlier condition and can never run')
            if not gd['script']: warn.append(f'{n["name"]} ({kind}): "when" #{i + 1} has an empty script (it silences the NPC)')
        ops_walk(b.get('script', []))
    for k in cfg['messages']:
        if k not in used_msgs: err.append(f'message "{k}" is never shown')
    declared = set(g.flag_keys())
    for f in sorted(declared):
        if f.endswith('_pending'): continue
        if f not in set_flags: err.append(f'flag "{f}" is read but never set' if f in read_flags else f'flag "{f}" is never used')
        elif f not in read_flags: warn.append(f'flag "{f}" is set but never read (fine for a record flag)')
    for st in cfg.get('stages', []):
        if 'stage_' + st not in read_flags: warn.append(f'stage "{st}" is set but nothing tests it')
    for key, b in cfg.get('battles', {}).items():
        if key + '_won' not in read_flags: err.append(f'battle "{key}": nothing reacts to winning it')
    err += unpaid_costs(cfg) + farmable(cfg)
    return err, warn

def blocks_of(cfg):
    for n in cfg['npcs']:
        yield n['name'], n
        if n.get('mind_read'): yield n['name'] + ' (Mind Read)', n['mind_read']

def unpaid_costs(cfg):
    """Coins or items taken where nothing on the way there made sure the party has them."""
    out = []
    def sure(c, have):
        """What a true condition guarantees; `any` guarantees nothing."""
        have = dict(have)
        if 'coins_at_least' in c: have['coins'] = max(have.get('coins', 0), c['coins_at_least'])
        if 'has_item' in c: have[c['has_item']] = max(have.get(c['has_item'], 0), c.get('count', 1))
        for x in c.get('all', []): have = sure(x, have)
        return have
    def ops(steps, have, where):
        have = dict(have)
        for op in steps:
            if 'if' in op: ops(op.get('then', []), sure(op['if'], have), where); ops(op.get('else', []), have, where)
            elif 'ask' in op: ops(op.get('yes', []), have, where); ops(op.get('no', []), have, where)
            key, n = ('coins', op['take_coins']) if 'take_coins' in op else (op.get('take_item'), op.get('count', 1))
            if key:
                if have.get(key, 0) < n:
                    out.append(f'{where}: takes {n} {key} without checking the party has them (put it under {"coins_at_least" if key == "coins" else "has_item"})')
                have[key] = max(0, have.get(key, 0) - n)
    for where, b in blocks_of(cfg):
        for g in b.get('when', []): ops(g['script'], sure(g['if'], {}), where)
        ops(b.get('script', []), {}, where)
    return out

def farmable(cfg):
    """Rewards an NPC hands out again and again for nothing. Every NPC is asked in turn, both answers tried, until the
    quest's flags settle; a reward that costs nothing and still comes after that is a fault unless marked "repeatable"."""
    marked = set()
    def mark(steps):
        for op in steps:
            if op.get('repeatable'): marked.add((('coins', op['give_coins']) if 'give_coins' in op else (op['give_item'], op.get('count', 1))))
            for k in ('yes', 'no', 'then', 'else'): mark(op.get(k, []))
    for _, b in blocks_of(cfg):
        for g in b.get('when', []): mark(g['script'])
        mark(b.get('script', []))
    out = []
    for answer in (True, False):
        st = State(coins=10 ** 6)
        for _ in range(40):
            before = frozenset(st.flags)
            for _, b in blocks_of(cfg):
                st, info = visit(b, st, lambda k: answer)
                if info['battle']: st = finish_battle(st, info['battle'])
            if frozenset(st.flags) == before: break
        for where, b in blocks_of(cfg):
            after, info = visit(b, st, lambda k: answer)
            paid = after.coins - st.coins < sum(n for k, n in info['awards'] if k == 'coins') or any(after.items.get(k, 0) < v for k, v in st.items.items())
            free = [a for a in info['awards'] if a not in marked]
            if free and not paid and after.flags == st.flags:
                msg = f'{where}: gives {free} again on every talk (add a once_flag, or "repeatable": true if that is meant)'
                if msg not in out: out.append(msg)
    return out

def check(cfg, repo, owner):
    g = qg.build(cfg, repo, owner); e, w = lint(cfg, g)
    files = sorted(r for r, n in g.files.items() if n != g.orig.get(r, ''))
    rep = dict(quest=cfg['id'], files=files, flags={k: hex(v) for k, (n, v) in g.flags.items()}, messages=g.msgs,
               errors=e, warnings=w, ok=not e)
    if cfg.get('battles'):
        rep['battle_bindings'] = g.battle_bindings
    if 'progression_review' in cfg:
        from progression_review import review
        rep['progression_review'] = review(cfg)
        if rep['progression_review']['status'] != 'static_pass':
            rep['errors'].append('progression review: ' + rep['progression_review']['status'])
            rep['ok'] = False
    if 'test' in cfg:
        try: rep['paths'] = {k: len(v['visits']) for k, v in simulate_paths(cfg).items()}
        except SystemExit as x: rep['errors'].append(str(x)); rep['ok'] = False
    return rep

# ---- simulation -----------------------------------------------------------------------------------------
class State:
    def __init__(s, flags=(), coins=0, external=()):
        s.flags = set(flags); s.coins = coins; s.items = {}; s.external = set(external); s.bag_full = False
    def copy(s): return copy.deepcopy(s)
    def key(s): return (frozenset(s.flags), s.coins, tuple(sorted(s.items.items())))
def holds(c, st):
    if 'flag' in c: return (c['flag'] in st.external) if c['flag'].startswith('FLAG_') else c['flag'] in st.flags
    if 'not_flag' in c: return not holds({'flag': c['not_flag']}, st)
    if 'stage' in c: return 'stage_' + c['stage'] in st.flags
    if 'not_stage' in c: return 'stage_' + c['not_stage'] not in st.flags
    if 'won' in c: return c['won'] + '_won' in st.flags
    if 'has_item' in c: return st.items.get(c['has_item'], 0) >= c.get('count', 1)
    if 'coins_at_least' in c: return st.coins >= c['coins_at_least']
    if 'all' in c: return all(holds(x, st) for x in c['all'])
    if 'any' in c: return any(holds(x, st) for x in c['any'])
    die(f'unknown condition {c}')
def run_ops(ops, st, answer, out):
    for op in ops:
        if 'ask' in op:
            out['messages'].append(op['ask'])
            out['asks'] += 1; yes = answer(out['asks'])
            out['answers'].append('yes' if yes else 'no'); run_ops(op.get('yes' if yes else 'no', []), st, answer, out)
        elif 'if' in op: run_ops(op.get('then' if holds(op['if'], st) else 'else', []), st, answer, out)
        elif 'set' in op: st.flags.add(op['set'])
        elif 'clear' in op: st.flags.discard(op['clear'])
        elif 'stage' in op: st.flags.add('stage_' + op['stage'])
        elif 'give_coins' in op:
            if not op.get('once_flag') or op['once_flag'] not in st.flags:
                if op.get('once_flag'): st.flags.add(op['once_flag'])
                st.coins += op['give_coins']; out['awards'].append(('coins', op['give_coins']))
        elif 'take_coins' in op:
            if st.coins < op['take_coins']: out['unsafe_costs'].append('coins')
            st.coins -= op['take_coins']
        elif 'give_item' in op:
            if op.get('once_flag') and op['once_flag'] in st.flags: continue
            if st.bag_full:
                out['bag_full_hit'] = True
                out.setdefault('blocked_awards', []).append((op['give_item'], op.get('count', 1)))
                if 'full_say' in op: out['messages'].append(op['full_say'])
                continue
            st.items[op['give_item']] = st.items.get(op['give_item'], 0) + op.get('count', 1)
            if op.get('once_flag'): st.flags.add(op['once_flag'])
            out['awards'].append((op['give_item'], op.get('count', 1)))
        elif 'take_item' in op:
            if st.items.get(op['take_item'], 0) < op.get('count', 1): out['unsafe_costs'].append(op['take_item'])
            st.items[op['take_item']] = max(0, st.items.get(op['take_item'], 0) - op.get('count', 1))
        elif 'battle' in op: out['battle'] = op['battle']
        elif any(k in op for k in ('say', 'say_leader')): out['messages'].append(op.get('say', op.get('say_leader')))
        else: die(f'cannot simulate {op}')
def visit(block, st, answer):
    """One talk (or Mind Read): which part runs and what it changes. Returns (new state, info)."""
    st = st.copy(); out = dict(asks=0, answers=[], battle=None, part=None, quest=True, messages=[], awards=[], unsafe_costs=[])
    for i, gd in enumerate(block.get('when', [])):
        if holds(gd['if'], st): out['part'] = f'when#{i + 1}'; run_ops(gd['script'], st, answer, out); return st, out
    if 'script' in block: out['part'] = 'script'; run_ops(block['script'], st, answer, out); return st, out
    out['part'] = 'original'; out['quest'] = False; return st, out
def finish_battle(st, key):
    st = st.copy(); st.flags.add(key + '_won'); st.flags.discard(key + '_pending'); return st

def simulate_paths(cfg):
    t = cfg.get('test')
    if not t: die('config has no "test" block')
    for n in cfg['npcs']:
        if n['name'] not in t.get('npcs', {}): die(f'test.npcs has no stand position for "{n["name"]}"')
    start = State(coins=t['start'].get('coins', 0), external=t['start'].get('external_flags', []))
    paths = {}
    yes = lambda k: True
    def walk(bag_full=False, limit=24):
        st = start.copy(); visits = []; seen_mind = set(); st.bag_full = bag_full
        for _ in range(limit):
            progressed = False
            for n in cfg['npcs']:
                mr = n.get('mind_read')
                if mr:
                    s2, info = visit(mr, st, yes)
                    if info['quest'] and (n['name'], info['part']) not in seen_mind:
                        seen_mind.add((n['name'], info['part'])); visits.append(dict(npc=n['name'], kind='mind_read', info=info, before=st, after=s2)); st = s2
                s2, info = visit(n, st, yes)
                if s2.key() != st.key() or info['battle'] or info.get('bag_full_hit'):
                    visits.append(dict(npc=n['name'], kind='talk', info=info, before=st, after=s2)); st = s2; progressed = True
                    if bag_full and info.get('bag_full_hit'): return visits, st
                    if info['battle']:
                        st = finish_battle(st, info['battle']); visits.append(dict(npc=n['name'], kind='fight', battle=info['battle'], after=st))
            if not progressed: break
        return visits, st
    v, st = walk(); paths['golden'] = dict(visits=v, final=st)
    if not v: die('the golden path changes nothing: check the test start flags')
    # Decline: the golden path up to its first offer, refused there (first question No, any later ones Yes), then asked again and accepted.
    idx = next((i for i, x in enumerate(v) if x['kind'] == 'talk' and x['info']['asks']), None)
    if idx is not None:
        n = next(x for x in cfg['npcs'] if x['name'] == v[idx]['npc']); before = v[idx]['before']
        s_no, i_no = visit(n, before, lambda k: k != 1)
        if i_no['battle']: die(f'{n["name"]}: refusing the first question still starts a battle; the decline path cannot be generated')
        s_yes, i_yes = visit(n, s_no, yes)
        dv = v[:idx] + [dict(npc=n['name'], kind='talk', info=i_no, before=before, after=s_no), dict(npc=n['name'], kind='talk', info=i_yes, before=s_no, after=s_yes)]
        fin = s_yes
        if i_yes['battle']: fin = finish_battle(s_yes, i_yes['battle']); dv.append(dict(npc=n['name'], kind='fight', battle=i_yes['battle'], after=fin))
        paths['decline'] = dict(visits=dv, final=fin)
    if any('give_item' in op for op in qg.Gen(cfg, Path('.'), 'x').all_ops()):
        v3, st3 = walk(bag_full=True)
        if v3 and v3[-1]['kind'] == 'talk' and v3[-1]['info'].get('bag_full_hit'): paths['full_bag'] = dict(visits=v3, final=st3)
    return paths

# ---- scenario writing -----------------------------------------------------------------------------------
def tree_values(cfg, repo):
    qid = qg.upper(cfg['id']); fl = (repo / 'games/tbs/include/flags.h').read_text(); g = qg.Gen(cfg, repo, 'x')
    vals = {}
    for k in g.flag_keys():
        m = re.search(r'#define\s+FLAG_' + qid + '_' + qg.upper(k) + r'\s+(0x[0-9a-fA-F]+)', fl)
        if not m: die(f'FLAG_{qid}_{qg.upper(k)} is not in flags.h: run apply on this tree first')
        vals[k] = m.group(1)
    items = {}
    ih = '\n'.join(p.read_text(errors='replace') for p in (repo / 'games/tbs/include').glob('item*.h'))
    for op in g.all_ops():
        for k in ('give_item', 'take_item'):
            if k in op: items[op[k]] = None
    for it in list(items) + list(cfg.get('test', {}).get('items_not_held', [])):
        m = re.search(r'\b' + it + r'\s*=\s*(0x[0-9a-fA-F]+|\d+)', ih) or re.search(r'#define\s+' + it + r'\s+(0x[0-9a-fA-F]+|\d+)', ih)
        if not m: die(f'cannot find the value of {it} in include/item*.h')
        items[it] = hex(int(m.group(1), 0))
    return vals, items

def scenarios(cfg, repo):
    t = cfg['test']; vals, items = tree_values(cfg, repo); paths = simulate_paths(cfg); out = {}
    all_flags = sorted(vals.values(), key=lambda v: int(v, 16))
    def flags_of(st): return {vals[k]: int(k in st.flags) for k in vals}
    def base_start(scene, stand, extra_flags=()):
        s = dict(mode='diagnostic', scene=scene, entrance=t['start'].get('entrance', 1), xz=list(stand),
                 flags=list(t['start'].get('flags', [])) + list(extra_flags), clear=[v for v in all_flags if v not in extra_flags],
                 coins=t['start'].get('coins', 0))
        if t.get('mind_read_shortcut'): s['shortcut_l'] = t['mind_read_shortcut']
        return s
    tracked = sorted(it for it in items if it in [o.get('give_item') or o.get('take_item') for o in qg.Gen(cfg, Path('.'), 'x').all_ops()] or it in t.get('items_not_held', []))
    for name, p in paths.items():
        segs = []; cur = None; scene_now = None; coin_base = [None]   # model coins at the last remember_coins (after a battle's own reward)
        def coins(st): return dict(coins=st.coins) if coin_base[0] is None else dict(coins_delta=st.coins - coin_base[0])
        def new_seg(n_name, st):
            pos = t['npcs'][n_name]; held = {k: v for k, v in st.items.items() if v}
            if cur is not None and held: die(f'{name}: going to {n_name} in another scene would need {held} carried across a diagnostic start; put the NPCs in one scene or split the quest test')
            on = [vals[k] for k in st.flags if k in vals]
            sc = dict(name=f'Quest {cfg["id"]}: {name} path, segment {len(segs) + 1}',
                      note=f'Generated by quest_factory from {cfg["id"]}. DIAGNOSTIC start (patched save), ordinary keys afterwards; not natural campaign acceptance.',
                      requires_symbols=sorted({f'Msg{qg.pascal(cfg["id"])}{qg.pascal(k)}' for k in cfg['messages']})[:3],
                      start=base_start(pos['scene'], pos['stand'], on), steps=[])
            if name == 'full_bag': sc['start']['fill_inventory'] = 'party'
            sc['steps'].append(dict(expect=dict(scene=pos['scene'], flags=flags_of(st), coins=st.coins, dialogue='closed'), label='start state'))
            if tracked: sc['steps'].append(dict(remember_items=[items[i] for i in tracked]))
            for it in t.get('items_not_held', []):
                sc['steps'].append(dict(expect=dict(item_count={items[it]: 0}), label=f'assumption: the party holds no {it}'))
            segs.append(sc); return sc, pos['scene']
        for v in p['visits']:
            if v['kind'] == 'fight':
                b = cfg['battles'][v['battle']]
                cur['steps'] += [dict(fight=dict(ending='victory')),
                                 dict(expect=dict(scene=b['return_scene'], sequence_result=b['enemies'], flags=flags_of(v['after'])), label=f'battle {v["battle"]} won and recorded'),
                                 dict(remember_coins=True)]
                coin_base[0] = v['after'].coins
                if b['return_scene'] != scene_now: scene_now = b['return_scene']
                continue
            pos = t['npcs'][v['npc']]
            if cur is None or pos['scene'] != scene_now: cur, scene_now = new_seg(v['npc'], v['before'])
            else: cur['steps'].append(dict(walk_to=list(pos['stand']), tol=pos.get('tol', 10), budget=60, expect_scene=pos['scene'], **({'map': pos['map']} if pos.get('map') else {})))
            cur['steps'].append(dict(press=pos.get('face', 'UP'), hold=0.08, wait=0.4))
            label = f'{v["npc"]} {v["kind"].replace("_", " ")}: {v["info"]["part"]}'
            if v['kind'] == 'mind_read':
                cur['steps'] += [dict(press='L', hold=0.3, wait=3.0), dict(expect=dict(dialogue='open'), label=label + ' opened'), dict(free=True, max=25)]
            else:
                cur['steps'] += [dict(press='A', wait=1.0), dict(expect=dict(dialogue='open'), label=label + ' opened')]
                free = dict(free=True, max=40)
                if 'no' in v['info']['answers']: free['pre'] = 'RIGHT'
                if v['info']['battle']: free['or_battle'] = True
                cur['steps'].append(free)
            if v['kind'] == 'talk' and v['info']['battle']: continue   # the fight step checks the state after the battle
            exp = dict(dialogue='closed', flags=flags_of(v['after']), **coins(v['after']))
            if tracked: exp['item_delta'] = {items[i]: v['after'].items.get(i, 0) for i in tracked}
            cur['steps'].append(dict(expect=exp, label=label + ' done'))
        if name == 'golden' and cur is not None:
            fin = p['final']; on = [vals[k] for k in fin.flags if k in vals]
            cur['steps'] += [dict(native_save=dict(flags=on)), dict(reload=dict(flags=flags_of(fin), **coins(fin)))]
            # After the reload: every NPC once more must change nothing (no duplicate rewards, no reset).
            for n in cfg['npcs']:
                pos = t['npcs'][n['name']]
                if pos['scene'] != scene_now: continue
                s2, info = visit(n, fin, lambda k: True)
                if s2.key() != fin.key() or info['battle']: continue
                cur['steps'] += [dict(walk_to=list(pos['stand']), tol=pos.get('tol', 10), budget=60, expect_scene=pos['scene'], **({'map': pos['map']} if pos.get('map') else {})), dict(press=pos.get('face', 'UP'), hold=0.08, wait=0.4),
                                 dict(press='A', wait=1.0), dict(free=True, max=40),
                                 dict(expect=dict(dialogue='closed', flags=flags_of(fin), **coins(fin)), label=f'{n["name"]} after reload: nothing changes')]
        for i, sc in enumerate(segs): out[f'quest-{cfg["id"].replace("_", "-")}-{name}{"" if len(segs) == 1 else f"-{i + 1}"}.json'] = sc
    return out

def main(argv):
    if len(argv) > 1 and argv[1] == 'connected':
        from connected_review import main as connected_main
        return connected_main(argv[2:])
    if len(argv) < 4 or argv[1] not in ('check', 'plan', 'apply', 'test'): print(__doc__); return 2
    mode, cfgp, repo = argv[1], Path(argv[2]), Path(argv[3]).resolve(); cfg = json.loads(cfgp.read_text())
    if mode in ('plan', 'apply'): return qg.run([argv[0], mode, str(cfgp), str(repo)] + argv[4:])
    if mode == 'check':
        owner = argv[argv.index('--owner') + 1] if '--owner' in argv else __import__('os').environ.get('ASHFALL_OWNER')
        if not owner: die('--owner claude|gpt is required (or ASHFALL_OWNER)')
        try:
            rep = check(cfg, repo, owner)
        except qg.Err as exc:
            rep = dict(quest=cfg.get('id'), ok=False, errors=[str(exc)], warnings=[], files=[], flags={}, messages={})
        if '--json' in argv: Path(argv[argv.index('--json') + 1]).write_text(json.dumps(rep, indent=1))
        print(f'quest {rep["quest"]}: {"OK" if rep["ok"] else "FAIL"}; {len(rep["files"])} files, {len(rep["flags"])} flags, {len(rep["messages"])} messages; paths {rep.get("paths")}')
        for e in rep['errors']: print('  error:', e)
        for w in rep['warnings']: print('  warning:', w)
        return 0 if rep['ok'] else 1
    if '--out' not in argv: die('test needs --out DIR')
    out = Path(argv[argv.index('--out') + 1]); out.mkdir(parents=True, exist_ok=True)
    for fn, sc in scenarios(cfg, repo).items(): (out / fn).write_text(json.dumps(sc, indent=1)); print(out / fn)
    return 0
if __name__ == '__main__': sys.exit(main(sys.argv))

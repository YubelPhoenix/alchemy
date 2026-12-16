"""Bounded review of authored NPC quest contracts using Quest Factory's simulator.

No native movement, inventory capacity simulation, external handlers or physical puzzle
casts. A passing result means only the declared abstract scenarios were exhausted.
"""
from collections import defaultdict, deque
from pathlib import Path
import json
import sys
import quest_factory as f
import quest_gen as qg


class NeedChoice(Exception):
    pass


class Limit(Exception):
    pass


def choices(block, state):
    pending = [()]
    while pending:
        prefix = pending.pop()
        def answer(i):
            if i > len(prefix):
                raise NeedChoice()
            return prefix[i - 1]
        try:
            yield f.visit(block, state, answer)
        except NeedChoice:
            if len(prefix) >= 8:
                raise Limit('more than eight questions in a visit')
            pending.extend([prefix + (False,), prefix + (True,)])


def review(cfg):
    """Explore declared initial cases, all modeled choices and battle outcomes.

    Goals are alternative completion conditions. Rules are implications checked at
    every reached state; clue requirements precede a newly acquired flag. Reward
    limits count total awards, not the current wallet (spending cannot hide repeats).
    """
    spec = cfg.get('progression_review')
    result = dict(status='unverified', cases=[], errors=[], limits=[],
                  scope='abstract NPC interactions only; not native progression')
    def invalid(message):
        raise ValueError(message)
    try:
        if not isinstance(spec, dict) or set(spec) - {'cases', 'goals', 'invariants', 'clues', 'award_limits', 'max_states', 'required_routes'}:
            invalid('invalid progression_review fields')
        if cfg.get('puzzles'):
            invalid('physical puzzle operations are not modeled by this NPC review; use solve.py separately')
        cases, goals = spec.get('cases'), spec.get('goals')
        if not isinstance(cases, list) or not cases or len(cases) > 16 or not isinstance(goals, dict) or not goals:
            invalid('declare 1–16 initial cases and named alternative goals')
        max_states = spec.get('max_states', 1024)
        if type(max_states) is not int or not 1 <= max_states <= 8192:
            invalid('max_states must be 1–8192')
        inv = spec.get('invariants', [])
        clues = spec.get('clues', {})
        caps = spec.get('award_limits', {})
        if not isinstance(inv, list) or not isinstance(clues, dict) or not isinstance(caps, dict):
            invalid('invalid invariant, clue or award limit collection')
        g = qg.Gen(cfg, Path('.'), 'x')
        flags = set(g.flag_keys())
        def condition(c):
            qg.check_cond(c, cfg, 'progression_review')
            for k in ('flag', 'not_flag'):
                if k in c and c[k] not in flags and not str(c[k]).startswith('FLAG_'):
                    invalid('unknown condition flag ' + str(c[k]))
            if 'coins_at_least' in c and (type(c['coins_at_least']) is not int or c['coins_at_least'] < 0):
                invalid('invalid coins_at_least')
            for k in ('all', 'any'):
                for sub in c.get(k, []): condition(sub)
        for c in goals.values(): condition(c)
        for rule in inv:
            if not isinstance(rule, dict) or set(rule) != {'if', 'requires'}: invalid('invalid invariant')
            condition(rule['if']); condition(rule['requires'])
        for flag, messages in clues.items():
            if flag not in flags or not isinstance(messages, list) or not messages or any(m not in cfg['messages'] for m in messages):
                invalid('invalid clue requirement: ' + str(flag))
        for k, v in caps.items():
            if (k != 'coins' and not qg.ITEM.fullmatch(k)) or type(v) is not int or v < 0:
                invalid('invalid award limit: ' + str(k))
        for op in g.all_ops():
            if any(str(op.get(k, '')).startswith('FLAG_') for k in ('set', 'clear', 'once_flag')):
                invalid('external flag mutations are not modeled')
        routes = spec.get('required_routes', [])
        if not isinstance(routes, list) or len(routes) > 8:
            invalid('declare at most eight required routes')
        case_names = {c.get('name') for c in cases if isinstance(c, dict) and isinstance(c.get('name'), str)}
        route_names = set()
        for route in routes:
            if not isinstance(route, dict) or set(route) != {'name', 'case', 'goal', 'steps'}:
                invalid('invalid required route fields')
            name, case, goal, steps = (route[k] for k in ('name', 'case', 'goal', 'steps'))
            if (not isinstance(name, str) or not name or name in route_names
                or not isinstance(case, str) or case not in case_names
                or not isinstance(goal, str) or goal not in goals
                or not isinstance(steps, list) or not 1 <= len(steps) <= 8):
                invalid('invalid required route identity, case, goal or steps')
            route_names.add(name)
            for step in steps:
                if not isinstance(step, dict) or not isinstance(step.get('event'), str):
                    invalid('invalid required route step')
                event = step['event']
                if event in ('defeat', 'victory'):
                    if set(step) != {'event', 'battle'} or not isinstance(step['battle'], str) or step['battle'] not in cfg.get('battles', {}):
                        invalid('required route battle must name a declared battle')
                elif event in ('award', 'bag_full'):
                    if (set(step) != {'event', 'reward', 'count'} or not isinstance(step['reward'], str)
                        or (step['reward'] != 'coins' and not qg.ITEM.fullmatch(step['reward']))
                        or (event == 'bag_full' and step['reward'] == 'coins')
                        or type(step['count']) is not int or step['count'] <= 0):
                        invalid('required route award or blocked item must specify exact positive count')
                elif event == 'make_space':
                    if set(step) != {'event'}: invalid('invalid required route event fields')
                else: invalid('unknown required route event: ' + event)
        # Only required clues and capped award counters are part of the state key.
        needed = {m for ms in clues.values() for m in ms}
        names = set()
        for case in cases:
            if not isinstance(case, dict) or set(case) - {'name', 'coins', 'flags', 'external_flags', 'items', 'bag_full'}:
                invalid('invalid initial case')
            name = case.get('name')
            if not isinstance(name, str) or not name or name in names: invalid('missing or duplicate case name')
            names.add(name)
            coins = case.get('coins', 0); local = case.get('flags', []); external = case.get('external_flags', [])
            items = case.get('items', {}); bag = case.get('bag_full', False)
            if (type(coins) is not int or coins < 0 or not isinstance(local, list) or not set(local) <= flags
                or not isinstance(external, list) or any(not isinstance(x, str) or not x.startswith('FLAG_') for x in external)
                or not isinstance(items, dict) or any(not qg.ITEM.fullmatch(k) or type(v) is not int or v < 0 for k,v in items.items())
                or type(bag) is not bool): invalid('invalid initial state: ' + name)
            start = f.State(local, coins, external); start.items = items.copy(); start.bag_full = bag
            result['cases'].append(explore(cfg, name, start, goals, inv, clues, caps, needed, max_states, [r for r in routes if r['case'] == name]))
        for case in result['cases']:
            result['errors'].extend(case['errors']); result['limits'].extend(case['limits'])
        achieved = {g for c in result['cases'] for g in c['goals_reached']}
        if not result['limits']:
            for goal in goals.keys() - achieved: result['errors'].append('goal never reached: ' + goal)
        result['status'] = 'failed' if result['errors'] else 'unverified' if result['limits'] else 'static_pass'
    except (ValueError, TypeError, KeyError, SystemExit) as exc:
        result['errors'].append(str(exc)); result['status'] = 'failed'
    return result


def explore(cfg, name, start, goals, inv, clues, caps, needed, limit, routes=()):
    nodes, edges, reverse, previous, errors = [], defaultdict(set), defaultdict(set), {}, {}
    index, queue, reached, goal_nodes = {}, deque(), set(), set()
    limits = []; transitions = 0; goal_witnesses = {}
    labeled = defaultdict(list)
    route_results = []
    def key(st, heard, awards):
        return st.key(), st.bag_full, heard, awards
    def add(st, heard, awards, parent=None, action=None, events=()):
        k = key(st, heard, awards)
        if k not in index:
            if len(nodes) >= limit: raise Limit('state budget exhausted')
            index[k] = len(nodes); nodes.append((st, heard, awards)); queue.append(index[k])
            if parent is not None: previous[index[k]] = (parent, action)
        i = index[k]
        if parent is not None:
            edges[parent].add(i); reverse[i].add(parent)
            if routes: labeled[parent].append((i, action, tuple(events)))
        return i
    def witness(i):
        path = []
        while i in previous:
            i, action = previous[i]; path.append(action)
        return list(reversed(path))
    def fail(reason, i, action=None):
        if reason not in errors:
            errors[reason] = dict(case=name, reason=reason, witness=witness(i) + ([action] if action else []))
    add(start, frozenset(), tuple(0 for _ in caps))
    try:
        while queue:
            i = queue.popleft(); st, heard, awards = nodes[i]
            for label, cond in goals.items():
                if f.holds(cond, st):
                    reached.add(label); goal_nodes.add(i)
                    goal_witnesses.setdefault(label, witness(i))
            for n, rule in enumerate(inv):
                if f.holds(rule['if'], st) and not f.holds(rule['requires'], st): fail(f'invariant {n + 1} violated', i)
            if st.bag_full:
                clear = st.copy(); clear.bag_full = False
                add(clear, heard, awards, i, 'make inventory space (assumed available)', ({'event':'make_space'},))
            for npc in cfg['npcs']:
                for kind, block in [('talk', npc), ('mind_read', npc.get('mind_read'))]:
                    if block is None: continue
                    for nxt, info in choices(block, st):
                        transitions += 1
                        if transitions > limit * 128: raise Limit('transition budget exhausted')
                        action = dict(npc=npc['name'], kind=kind, answers=info['answers'], messages=info['messages'])
                        for cost in info['unsafe_costs']: fail('unguarded cost: ' + cost, i, action)
                        if info.get('bag_full_hit') and (nxt.coins < st.coins or any(nxt.items.get(k, 0) < v for k,v in st.items.items())):
                            fail('cost consumed despite full-bag reward failure', i, action)
                        h = heard | (set(info['messages']) & needed)
                        for flag, required in clues.items():
                            # A clue in the same visit is not a prior discoverable hint.
                            if flag in nxt.flags - st.flags and not set(required) <= heard:
                                fail('missing prior clue for ' + flag, i, action)
                        totals = dict(zip(caps, awards))
                        for reward, count in info['awards']:
                            if reward in caps:
                                totals[reward] = min(caps[reward] + 1, totals[reward] + count)
                                if totals[reward] > caps[reward]: fail('award limit exceeded: ' + reward, i, action)
                        a = tuple(totals.values())
                        events = [{'event':'award', 'reward': reward, 'count': count} for reward, count in info['awards']]
                        events.extend({'event':'bag_full', 'reward': reward, 'count': count} for reward, count in info.get('blocked_awards', []))
                        if info['battle']:
                            for outcome in ('victory', 'defeat'):
                                end = f.finish_battle(nxt, info['battle']) if outcome == 'victory' else nxt.copy()
                                end.flags.discard(info['battle'] + '_pending')
                                add(end, h, a, i, dict(action, outcome=outcome), events + [{'event':outcome, 'battle':info['battle']}])
                        else: add(nxt, h, a, i, action, events)
    except Limit as exc:
        limits.append(str(exc))
    if not limits:
        # Existential recovery: every reachable state must have a route to some allowed goal.
        recoverable = set(goal_nodes); work = deque(goal_nodes)
        while work:
            for parent in reverse[work.popleft()] - recoverable:
                recoverable.add(parent); work.append(parent)
        for i in range(len(nodes)):
            if i not in recoverable: fail('reachable state has no route to any declared goal', i)
        for route in routes:
            rr = route_witness(route, nodes, labeled, goals[route['goal']])
            route_results.append(rr)
            if not rr['reached']:
                fail('required route never completed: ' + route['name'], 0)
    else:
        route_results = [dict(name=r['name'], reached=None, reason='exploration incomplete') for r in routes]
    return dict(name=name, states=len(nodes), transitions=transitions, goals_reached=sorted(reached),
                errors=list(errors.values()), limits=limits, required_routes=route_results, goal_witnesses=goal_witnesses)


def route_witness(route, nodes, labeled, goal):
    """BFS over (state, matched prefix), including self-loop interactions.

    Each specified event needs a distinct edge; arbitrary intervening actions
    are allowed. The declared completion goal must hold after the sequence.
    """
    steps = route['steps']; start = (0, 0)
    work = deque([start]); previous = {start: None}
    while work:
        i, n = cur = work.popleft()
        if n == len(steps) and f.holds(goal, nodes[i][0]):
            path = []
            while previous[cur] is not None:
                cur, action, matched, events = previous[cur]
                path.append(dict(action=action, matched_step=matched, events=list(events)))
            return dict(name=route['name'], reached=True, witness=list(reversed(path)))
        for j, action, events in labeled[i]:
            advance = n < len(steps) and steps[n] in events
            nxt = (j, n + int(advance))
            if nxt not in previous:
                previous[nxt] = ((i,n), action, n + 1 if advance else None, events)
                work.append(nxt)
    return dict(name=route['name'], reached=False, witness=[])


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text()); qg.validate(cfg)
    result = review(cfg); print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'static_pass' else 1


if __name__ == '__main__':
    sys.exit(main())

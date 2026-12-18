#!/usr/bin/env python3
"""Ashfall scene generator v1 (host tool; generates source - compile/emulator evidence comes from the build + ashfall_runner).
  scene_gen.py plan  CONFIG.json REPO     print a unified diff, touch nothing
  scene_gen.py apply CONFIG.json REPO     write the changes (use an isolated clone), all-or-nothing

Adds NEW scenes to an existing native scene family (an overlay such as Northroad that dispatches by SceneId) that REUSE the approved map of an existing scene
("reuse_map_of"): no new art, no new overlay. Per scene it generates, append-only: the gScenes row (end of games/tbs/src/field/scenes.s, so saved scene IDs never
shift), the `extern char SceneId_X;` line, entrance/exit/actor/trigger tables, the four dispatch lines, an optional no-encounter flag, and its dialogue messages
(appended contiguously to en.po, 27x3 wrapped).  Never edits an existing table, row or message.
Checks (fail closed): names unique; reuse_map_of exists and belongs to the family's scene code; exit targets exist; for exits between generated scenes the target
entrance exists AND the target has an exit back (reciprocity; "one_way": true opts out); entrance/actor coordinates are integers; one NPC speaks one message.
Config: see examples/*.json.  A map is the approved art of its source: exits/doors are the SOURCE map's exit regions, so keep exit ids that the source scene uses."""
import difflib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'quest'))
import quest_gen as q
die = q.die
FACING = {'NORTH', 'SOUTH', 'EAST', 'WEST'}
NAME = re.compile(r'^[A-Z][A-Za-z0-9]{2,40}$'); KEY = re.compile(r'^[a-z][a-z0-9_]*$')

def validate(cfg):
    if not isinstance(cfg, dict): die('config must be an object')
    for k in ('id', 'family', 'scenes'):
        if k not in cfg: die(f'config missing "{k}"')
    if not re.fullmatch(r'[a-z][a-z0-9_]{1,30}', str(cfg['id'])): die('id must be lowercase letters/digits/underscore')
    f = cfg['family']
    for k in ('prefix', 'scene_file', 'tables', 'dispatch'):
        if k not in f: die(f'family missing "{k}"')
    sc = cfg['scenes']
    if not isinstance(sc, list) or not sc: die('scenes must be a non-empty list')
    names = [s.get('name') for s in sc]
    if len(set(names)) != len(names): die('duplicate scene name')
    for s in sc:
        if not NAME.match(str(s.get('name', ''))): die(f'bad scene name {s.get("name")!r}')
        if ('reuse_map_of' in s) == ('map_index' in s): die(f'{s["name"]}: give exactly one of reuse_map_of or map_index (a map row the Map Factory registered)')
        if not s.get('entrances'): die(f'{s["name"]}: needs at least one entrance')
        eids = set()
        for e in s['entrances']:
            for k in ('id', 'x', 'z', 'facing'):
                if k not in e: die(f'{s["name"]}: entrance missing "{k}"')
            if not all(isinstance(e[k], int) and not isinstance(e[k], bool) for k in ('id', 'x', 'z')) or e['id'] < 1 or e['x'] < 0 or e['z'] < 0: die(f'{s["name"]}: entrance id/x/z must be integers >= 0 (id >= 1)')
            if e['facing'] not in FACING: die(f'{s["name"]}: facing must be one of {sorted(FACING)}')
            if e['id'] in eids: die(f'{s["name"]}: duplicate entrance id {e["id"]}')
            eids.add(e['id'])
        xids = set()
        for x in s.get('exits', []):
            if not all(k in x for k in ('id', 'to', 'entrance')): die(f'{s["name"]}: exit needs id/to/entrance')
            if x['id'] in xids: die(f'{s["name"]}: duplicate exit id {x["id"]}')
            xids.add(x['id'])
        for a in s.get('actors', []):
            for k in ('sprite', 'x', 'z', 'say'):
                if k not in a: die(f'{s["name"]}: actor missing "{k}"')
            if not re.fullmatch(r'SPRITE_[A-Z0-9_]+', a['sprite']): die(f'{s["name"]}: sprite must look like SPRITE_NAME')
            if a['say'] not in cfg.get('messages', {}): die(f'{s["name"]}: unknown message "{a["say"]}"')
            if a.get('facing', 'SOUTH') not in FACING: die(f'{s["name"]}: bad actor facing')
    for k, v in cfg.get('messages', {}).items():
        if not KEY.match(k) or not isinstance(v, str) or not v.strip(): die(f'bad message "{k}"')
    by = {s['name']: s for s in sc}
    for s in sc:                                         # reciprocity between generated scenes
        for x in s.get('exits', []):
            t = by.get(x['to'])
            if not t: continue
            if x['entrance'] not in {e['id'] for e in t['entrances']}: die(f'{s["name"]} exit {x["id"]} -> {x["to"]} entrance {x["entrance"]}: target has no such entrance')
            if not s.get('one_way') and not any(y['to'] == s['name'] for y in t.get('exits', [])): die(f'{x["to"]} has no exit back to {s["name"]} (set "one_way": true to allow)')

class Gen:
    def __init__(s, cfg, repo): s.cfg, s.repo = cfg, repo; s.files = {}; s.orig = {}
    def read(s, rel):
        if rel not in s.files: s.orig[rel] = s.files[rel] = (s.repo / rel).read_text(encoding='utf-8')
        return s.files[rel]
    def write(s, rel, txt): s.read(rel); s.files[rel] = txt
    def generate(s):
        cfg, F = s.cfg, s.cfg['family']; P = F['prefix']; macro = F.get('is_macro', P.upper() + '_SCENE_IS')
        scn = s.read('games/tbs/src/field/scenes.s'); rows = {m.group(1): m.groups() for m in re.finditer(r'^\tscene (\w+),\s*(0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+),\s*(\d+),\s*(\w+)', scn, re.M)}
        fam = [n for n in rows if n.startswith(P)]
        if not fam: die(f'no existing scene starts with family prefix {P}')
        code = {rows[n][1] for n in fam}
        if len(code) != 1:
            # A historical scene-id prefix can span dedicated overlays. Select
            # the overlay from the entrances actually defined in this family.
            local_tables = s.read(F['tables'])
            fam = [n for n in fam if re.search(r'\bs' + re.escape(n) + r'Entrances\s*\[', local_tables)]
            code = {rows[n][1] for n in fam}
        if len(code) != 1: die(f'family {P} scenes use several scene codes {sorted(code)}')
        code = code.pop(); new_rows = ''; externs = ''
        for sc in cfg['scenes']:
            if sc['name'] in rows or f'SceneId_{sc["name"]}' in s.read('games/tbs/include/scene_ids.h'): die(f'scene {sc["name"]} already exists')
            if 'map_index' in sc:                          # a new map (Map Factory): the family's area and scene type
                first = rows[fam[0]]; mi = sc['map_index']
                if not isinstance(mi, int) or mi < 2: die(f'{sc["name"]}: map_index must be a gMaps row >= 2')
                new_rows += f'\tscene {sc["name"]}, {code}, {first[2]}, {first[3]}, {mi:#x}\n'; externs += f'extern char SceneId_{sc["name"]};\n'
                continue
            src = rows.get(sc['reuse_map_of'])
            if not src: die(f'reuse_map_of {sc["reuse_map_of"]}: no such scene')
            if src[1] != code: die(f'{sc["reuse_map_of"]} is not in the {P} family (code {src[1]} != {code}); its map would load without this overlay')
            new_rows += f'\tscene {sc["name"]}, {code}, {src[2]}, {src[3]}, {src[4]}\n'; externs += f'extern char SceneId_{sc["name"]};\n'
        marker = '@ Ashfall: one past the last row.'
        if marker not in scn: die('scenes.s end-of-table marker comment not found')
        s.write('games/tbs/src/field/scenes.s', scn.replace(marker, new_rows + marker, 1))
        ids = s.read('games/tbs/include/scene_ids.h'); last = [m for m in re.finditer(r'^extern char SceneId_' + P + r'\w*;\n', ids, re.M)][-1]
        s.write('games/tbs/include/scene_ids.h', ids[:last.end()] + externs + ids[last.end():])
        # messages through the quest generator's append-only allocator
        g = q.Gen({'id': cfg['id'], 'messages': cfg.get('messages', {})}, s.repo, 'SCENE_GEN'); g.files, g.orig = s.files, s.orig; g.asks = set(); g.allocate_messages(); s.msgname = g.msgname
        T = F['tables']; tbl = s.read(T); blocks = ''
        for sc in cfg['scenes']:
            n = sc['name']; blocks += f'\n/* {n} (scene_gen {cfg["id"]}: ' + (f'reuses the map of {sc["reuse_map_of"]}' if 'reuse_map_of' in sc else f'Map Factory map row {sc["map_index"]}') + ') */\n'
            blocks += f'static struct SceneEntrance s{n}Entrances[] = {{\n' + ''.join(f'{{ {e["id"]}, CONDITION_ALWAYS, {e["x"]}, 0, {e["z"]}, FACING_{e["facing"]}, 0, -1, -1, -1, -1, 0 }},\n' for e in sc['entrances']) + '{ SCENE_TABLE_END },\n};\n'
            blocks += f'static u32 s{n}Exits[] = {{\nSCENE_EXITS({n}),\n' + ''.join(f'SCENE_EXIT({x["id"]}, {x["to"]}, {x["entrance"]}),\n' for x in sc.get('exits', [])) + 'SCENE_EXITS_END,\n};\n'
            blocks += f'static struct ActorTemplate s{n}Actors[] = {{\n' + ''.join(f'    {{ {a["sprite"]}, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS({a["x"]}), PIXELS(0), PIXELS({a["z"]}), FACING_{a.get("facing", "SOUTH")}, TALK_FACING_PARTY, 0 }},\n' for a in sc.get('actors', [])) + '    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },\n};\n'
            blocks += f'static struct Trigger s{n}Triggers[] = {{\n' + ''.join(f'    {{ TRIGGER_EXIT, {x["id"]}, CONDITION_ALWAYS, {x["id"]} }},\n' for x in sc.get('exits', [])) + ''.join(f'    {{ TRIGGER_TALK, {8 + i}, CONDITION_ALWAYS, MSGNO({s.msgname[a["say"]]}) }},\n' for i, a in enumerate(sc.get('actors', []))) + '    { TRIGGERS_END },\n};\n'
        s.write(T, tbl.rstrip('\n') + '\n' + blocks)
        D = F['dispatch']; d = s.read(D); end = '    /* scene_gen rows end */\n'; table = end in d
        if table:                                  # one row a scene; every scene in the table is free of encounters
            loud = [sc['name'] for sc in cfg['scenes'] if not sc.get('no_encounters', True)]
            if loud: die(f'{loud}: every scene in {D} is free of encounters; clear the flag by hand for an exception')
            d = d.replace(end, ''.join(f'    {macro.replace("_SCENE_IS", "_SCENE")}({sc["name"]}),\n' for sc in cfg['scenes']) + end, 1)
        for fn_tail, sfx in (('Entrance', 'Entrances'), ('Exit', 'Exits'), ('Actor', 'Actors'), ('Trigger', 'Triggers')) if not table else ():
            pat = re.compile(r'(\n    return s' + P + r'(?:Fallback' + fn_tail + r'|No' + sfx + r')\w*;)')
            m = pat.search(d)
            if not m: die(f'dispatch fallback for {sfx} not found in {D}')
            ins = ''.join(f'\n    if ({macro}({sc["name"]})) return s{sc["name"]}{sfx};' for sc in cfg['scenes'])
            d = d[:m.start()] + ins + d[m.start():]
        s.write(D, d)
        sf = s.read(F['scene_file']); flags = ''.join(f'    if ({macro}({sc["name"]})) {{ GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); }}\n' for sc in cfg['scenes'] if sc.get('no_encounters', True) and not table)
        m = re.search(r'(s32 ' + P + r'_Initialize\(void\) \{.*?)(    return 0;\n\})', sf, re.S)
        if flags:
            if not m: die(f'{P}_Initialize not found in {F["scene_file"]}')
            sf = sf[:m.start(2)] + flags + sf[m.start(2):]; s.write(F['scene_file'], sf)

def run(argv):
    mode, cfgp, repo = argv[1], Path(argv[2]), Path(argv[3]).resolve(); cfg = json.loads(cfgp.read_text()); validate(cfg)
    g = Gen(cfg, repo); g.generate(); diff = ''
    for rel, new in g.files.items():
        if new != g.orig.get(rel, ''): diff += ''.join(difflib.unified_diff(g.orig.get(rel, '').splitlines(True), new.splitlines(True), f'a/{rel}', f'b/{rel}'))
    if mode == 'plan': print(diff); return 0
    for rel, new in g.files.items():
        if new != g.orig.get(rel, ''): (repo / rel).write_text(new, encoding='utf-8')
    print(f'applied to {repo}: {len([1 for r, n in g.files.items() if n != g.orig.get(r, "")])} files; scenes {[s["name"] for s in cfg["scenes"]]}'); return 0
if __name__ == '__main__': sys.exit(run(sys.argv))

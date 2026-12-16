#!/usr/bin/env python3
"""Read-only TBS flash inspection and scoped before/after persistence contracts.
Not a save repair, runtime migration, or emulator save-state compatibility check.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import re
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.ashfall_devkit.runner import save_patch as sp

GAME = ROOT / 'games/tbs'
SOURCES = ('include/save.h', 'include/save_block.h', 'include/battle/battle_unit.h',
           'include/flags.h', 'src/runtime/runtime/save.c', 'src/window/screens/save.c',
           'src/system/ewram.s')
# Payload offsets (record header excluded); second copy is at +0x100 of
# the second payload, NOT at +0x110. See Save_BuildFileSummary.
SECOND_TIME = sp.PAY + 0x100
SB = sp.SAVEBLOCK_OFF
UNIT_BASE, UNIT_SIZE, INVENTORY, UNIT_COUNT = SB + 0x2c0, 0x14c, 0xd8, 8


def require(ok, message):
    if not ok:
        raise ValueError(message)


def num(b, off, size=4):
    return int.from_bytes(b[off:off+size], 'little')


def checksum(b):
    return sum(struct.unpack_from('<968I', b, sp.FLAGS_OFF)) & 0xffffffff


def inspect(data):
    require(len(data) == 16*sp.SECTOR, 'expected exact 64 KiB TBS flash image')
    sav = sp.Sav(data)
    sectors, warnings, errors = [], [], []
    candidates = {}
    for i, rec, ck, counter in sav.sectors():
        valid = sav._ok(i)
        sectors.append(dict(sector=i, record=rec, counter=counter, checksum_valid=valid))
        if rec >= 16:
            warnings.append(f'sector {i}: invalid record ID {rec}')
        elif not valid:
            warnings.append(f'sector {i}: bad sector checksum')
        elif counter == 0:
            warnings.append(f'sector {i}: zero counter is not loadable')
        else:
            candidates.setdefault(rec, []).append((counter, i))
            if rec >= 6:
                warnings.append(f'sector {i}: record {rec} outside ordinary file pairs')
    files = {}
    for slot in range(3):
        halves = [candidates.get(r, []) for r in (slot, slot+3)]
        if not any(halves):
            continue
        if not all(halves):
            errors.append(f'file {slot}: incomplete record pair')
            continue
        chosen = [max(h, key=lambda x:(x[0], -x[1])) for h in halves]
        for rec, h in zip((slot, slot+3), halves):
            if len(h)>1:
                warnings.append(f'record {rec}: {len(h)} valid copies; native newest/earliest tie selection')
        b = bytes(sav.buffer(slot))
        summary_time, block_time, second_time = num(b, 0x10), num(b, SB+4), num(b, SECOND_TIME)
        # Diagnostic patchers may not regenerate the summary. Report the
        # discrepancy; do not silently repair it or claim native rejection.
        if len({summary_time,block_time,second_time}) != 1:
            errors.append(f'file {slot}: play time mismatch across summary/block/second record')
        if num(b,0x2c) != checksum(b):
            errors.append(f'file {slot}: summary checksum mismatch')
        coins = num(b,SB+0x10)
        if coins > 999999 or coins != num(b,0x14):
            errors.append(f'file {slot}: coin count invalid or summary differs')
        if num(b,0x26,2) != num(b,SB,2):
            errors.append(f'file {slot}: build stamp summary mismatch')
        files[slot] = dict(sectors=[x[1] for x in chosen], counters=[x[0] for x in chosen],
                           play_time=block_time, coins=coins, build_stamp=num(b,SB),
                           scene=sp.sb_get(b,'sceneId'), entrance=sp.sb_get(b,'entrance'),
                           restart_scene=num(b,SB+0x1c4,2), buffer=b)
    return dict(sectors=sectors, files=files, warnings=warnings, errors=errors)


def resolve(name, definitions):
    require(isinstance(name,str) and name in definitions, f'unknown flag {name!r}')
    val=definitions[name]
    require(0<=val<4096, f'flag outside persisted 12-bit range: {name}')
    return val


def inventory(b):
    # Compare raw packed slots to retain equipment/broken/quantity bits.
    return [list(struct.unpack_from('<15H',b,UNIT_BASE+u*UNIT_SIZE+INVENTORY)) for u in range(UNIT_COUNT)]


REWARD_FIELDS = {'before_flags', 'coin_delta', 'item_deltas', 'require_items'}


def reward_source(source):
    """Resolve named items from the same game source as the save layout."""
    encoding = ' '.join(source['include/game/item.h'].decode().split())
    require(all(t in encoding for t in ('INVENTORY_ITEM_ID_MASK = 0x1ff',
        'INVENTORY_QUANTITY_SHIFT = 11', 'INVENTORY_SLOTS = 15')), 'unsupported inventory encoding')
    defs = {}
    for name, value in re.findall(r'^\s*(ITEM_\w+)\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)\s*,', source['include/item_ids.h'].decode(), re.M):
        require(name not in defs, 'duplicate item definition: '+name)
        defs[name] = int(value, 0)
    require(defs, 'no named items')
    return defs


def item_count(b, item):
    # Deliberately all eight serialized unit inventories, not just active party.
    return sum((entry >> 11) + 1 for unit in inventory(b) for entry in unit
               if entry & 0x1ff == item)


def persistence(before, after, contract, defs, items=None):
    require(isinstance(contract, dict), 'invalid persistence contract')
    require(set(contract) <= {'preserve_flags','require_flags','preserve_coins','preserve_inventory','preserve_restart'} | REWARD_FIELDS, 'unknown persistence field')
    require(bool(contract), 'empty persistence contract')
    errors=[]
    a,b=before['buffer'],after['buffer']
    names=contract.get('preserve_flags',[])
    require(isinstance(names,list) and all(isinstance(n,str) for n in names) and len(names)==len(set(names)), 'invalid preserve_flags')
    for name in names:
        n=resolve(name,defs)
        if sp.flag_get(a,n)!=sp.flag_get(b,n): errors.append(f'flag changed: {name}')
    required=contract.get('require_flags',{})
    require(isinstance(required,dict), 'invalid require_flags')
    for name,val in required.items():
        require(type(val) is bool,'required flag state must be boolean')
        if sp.flag_get(b,resolve(name,defs))!=val: errors.append(f'flag state differs: {name}')
    for key in ('preserve_coins','preserve_inventory','preserve_restart'):
        if key in contract: require(type(contract[key]) is bool, f'{key} must be boolean')
    if contract.get('preserve_coins') and before['coins']!=after['coins']: errors.append('coins changed')
    if contract.get('preserve_inventory') and inventory(a)!=inventory(b): errors.append('packed inventory changed')
    if contract.get('preserve_restart') and a[SB+0x1c4:SB+0x1c8]!=b[SB+0x1c4:SB+0x1c8]: errors.append('restart destination changed')
    prior = contract.get('before_flags', {})
    require(isinstance(prior, dict), 'invalid before_flags')
    for name, val in prior.items():
        require(type(val) is bool, 'before flag state must be boolean')
        if sp.flag_get(a, resolve(name, defs)) != val: errors.append(f'before flag state differs: {name}')
    if 'coin_delta' in contract:
        delta = contract['coin_delta']
        require(type(delta) is int and -999999 <= delta <= 999999, 'invalid coin delta')
        if after['coins'] - before['coins'] != delta: errors.append('coin delta differs')
    for field in ('item_deltas', 'require_items'):
        if field not in contract: continue
        values = contract[field]
        require(isinstance(values, dict) and values and items is not None, 'invalid or unresolved '+field)
        for name, val in values.items():
            require(name in items and 0 < items[name] <= 0x1ff, 'unknown item: '+name)
            require(type(val) is int and (-3840 if field == 'item_deltas' else 0) <= val <= 3840, 'invalid item count: '+name)
            actual = item_count(b, items[name])
            if field == 'item_deltas': actual -= item_count(a, items[name])
            if actual != val: errors.append(f'{field} differs: {name}')
    return errors


def check_layout(source):
    # Fail closed if a later build changes the known serialization contract.
    # These are source assertions, not a compiled ABI proof.
    checks = {
        'include/save.h': ('sizeof(struct SaveSectorHeader) == 0x10', 'sizeof(struct SaveFileSummary) == 64', 'offsetof(struct SaveFileSummary, checksum) == 0x3c'),
        'include/save_block.h': ('sizeof(struct SaveBlock) == 0xd20', 'offsetof(struct SaveBlock, units) == 0x2c0', 'offsetof(struct SaveBlock, coins) == 0x10', 'offsetof(struct SaveBlock, entrance) == 0x1c2', 'struct Unit units[8]'),
        'include/battle/battle_unit.h': ('BATTLE_UNIT_SIZE = 0x14c', 'offsetof(struct Unit, inventory) == 0x0d8', 'u16 inventory[15]'),
        'src/runtime/runtime/save.c': ('SAVE_CHECKSUM_BYTES = 0xfe8', 'SAVE_RECORD_NONE = 16', 'SAVE_FILE_COUNT = 3'),
    }
    for path, tokens in checks.items():
        text=' '.join(source[path].decode().split())
        require(all(token in text for token in tokens), f'unsupported source layout: {path}')
    # Resolve relative EWRAM offsets from the actual assembly reservations.
    text=source['src/system/ewram.s'].decode()
    offsets={}; off=0
    for line in text.splitlines():
        m=re.fullmatch(r'\s*(g\w+):\s*',line)
        if m: offsets[m[1]]=off
        m=re.fullmatch(r'\s*\.space\s+(0x[0-9a-fA-F]+|[0-9]+)\s*',line)
        if m: off+=int(m[1],0)
        if 'gActorSnapshot:' in line: break
    require(all(offsets.get(k)==v for k,v in {'gSaveBuffer':0,'gGameFlagBytes':sp.FLAGS_OFF,'gSaveBlock':SB,'gSceneLocalState':0x1000}.items()),'unsupported EWRAM save layout')


# Source-only cross-build review, pinned to immutable local Git commits. Never
# infer a compiled build or emulator provenance from a source commit alone.
MIGRATION_SOURCES = tuple(dict.fromkeys((*SOURCES, 'include/actor.h',
    'src/field/scenes.s', 'src/menu/file_screen.c')))


def scene_rows(raw):
    text = raw.decode()
    require('\ngScenes:' in text and '.global SceneId_Count' in text, 'unsupported scene table format')
    text = text.split('\ngScenes:', 1)[1].split('.global SceneId_Count', 1)[0]
    rows = []
    for line in text.splitlines():
        line = line.split('@', 1)[0].strip()
        if not line: continue
        m = re.fullmatch(r'scene\s+(\w+)\s*,\s*(.+)', line)
        require(m is not None, f'unrecognized scene table row: {line}')
        rows.append((m[1], re.sub(r'\s+', '', m[2])))
    require(rows and len({n for n, _ in rows}) == len(rows), 'empty or duplicate scene table')
    return rows


def named_flags(raw):
    result = {}
    for name, value in re.findall(r'^#define\s+(FLAG_\w+)\s+\(?\s*(0x[0-9a-fA-F]+|\d+)\b', raw.decode(), re.M):
        require(name not in result, f'duplicate flag definition: {name}')
        result[name] = int(value, 0)
        require(0 <= result[name] < 4096, f'out of range flag: {name}')
    require(result, 'no persisted flags found')
    return result


def normalized(raw):
    return re.sub(r'\s+', '', re.sub(r'/\*.*?\*/|//[^\n]*', '', raw.decode(), flags=re.S))


def migration_sources(old, new):
    check_layout(old); check_layout(new)
    old_rows, new_rows = scene_rows(old['src/field/scenes.s']), scene_rows(new['src/field/scenes.s'])
    old_flags, new_flags = named_flags(old['include/flags.h']), named_flags(new['include/flags.h'])
    errors, warnings = [], []
    for i, (name, row) in enumerate(old_rows):
        if i >= len(new_rows) or new_rows[i][0] != name:
            errors.append(f'scene identity changed at row {i}: {name}')
        elif new_rows[i][1] != row:
            warnings.append(f'scene row resources changed: {name}; entrance and position review required')
    for name, value in old_flags.items():
        if new_flags.get(name) != value: errors.append(f'flag moved or removed: {name}')
    old_values = set(old_flags.values())
    for name in new_flags.keys() - old_flags.keys():
        if new_flags[name] in old_values: errors.append(f'new flag aliases existing persistent value: {name}')
    # Conservative exact normalized checks on full serialization headers,
    # including nested Unit layout and the actual actor snapshot definition.
    for path in ('include/save.h','include/save_block.h','include/battle/battle_unit.h','include/actor.h',
                 'src/system/ewram.s','src/runtime/runtime/save.c','src/menu/file_screen.c','src/window/screens/save.c'):
        if normalized(old[path]) != normalized(new[path]):
            errors.append(f'serialization or load source changed; manual ABI review required: {path}')
    return dict(errors=errors, warnings=warnings, old_scenes=len(old_rows), new_scenes=len(new_rows),
                old_flags=len(old_flags), new_flags=len(new_flags), rows=new_rows, definitions=new_flags)


def snapshot(commit, root):
    require(isinstance(commit,str) and re.fullmatch(r'[0-9a-f]{40}',commit), 'migration requires full commit hashes')
    def git(*args):
        try: return subprocess.check_output(['git',*args],cwd=root,stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as e: raise ValueError(f'cannot read pinned source {commit}: {e.stderr.decode().strip()}') from e
    require(git('rev-parse',commit+'^{commit}').decode().strip()==commit,'not exact commit')
    return {path:git('show',f'{commit}:games/tbs/{path}') for path in MIGRATION_SOURCES}


def resume_destination(file, rows, target_stamp):
    require(type(target_stamp) is int and 0 <= target_stamp <= 0xffff, 'invalid declared target build stamp')
    ids = {name:i for i,(name,_) in enumerate(rows)}
    require('Title' in ids and 'FileScreen' in ids,'missing title/file screen rows')
    scene, entrance = file['scene'],file['entrance']
    fallback = file['build_stamp'] != target_stamp or scene in (ids['Title'],ids['FileScreen']) or not 0 <= scene < len(rows)
    if fallback: scene,entrance = struct.unpack_from('<hh',file['buffer'],SB+0x1c4)
    require(0 <= scene < len(rows) and scene not in (ids['Title'],ids['FileScreen']) and entrance >= 0,
            'invalid predicted Continue destination')
    return dict(scene=scene,scene_name=rows[scene][0],entrance=entrance,restart_fallback=fallback,
                target_stamp_declared=target_stamp, native_status='unverified')


def review(plan, root=ROOT):
    schema=plan.get('schema'); common={'schema','name','before','after','slot','contract'}
    require(schema in (1,2) and set(plan)==(common if schema==1 else common|{'migration'}) and isinstance(plan['name'],str), 'expected schema-1 save review or schema-2 migration review')
    slot=plan['slot']; require(type(slot) is int and 0<=slot<3,'invalid slot')
    inputs={}
    def read(p):
        p=Path(p); p=(root/p).resolve() if not p.is_absolute() else p.resolve()
        raw=p.read_bytes(); inputs[str(p)]=hashlib.sha256(raw).hexdigest(); return raw
    migration=None
    reward_observations=None
    item_defs=None
    if schema==1:
        source={s:read(root/'games/tbs'/s) for s in SOURCES}; check_layout(source)
        defs=named_flags(source['include/flags.h'])
        if REWARD_FIELDS & set(plan['contract']):
            item_defs=reward_source({p:read(root/'games/tbs'/p) for p in ('include/game/item.h','include/item_ids.h')})
    else:
        require(not REWARD_FIELDS & set(plan['contract']), 'reward contracts currently require same-build schema 1')
        m=plan['migration']; require(isinstance(m,dict) and set(m)=={'old_commit','new_commit','target_stamp','save_at_resume'},'invalid migration contract')
        require(type(m['save_at_resume']) is bool,'save_at_resume must be boolean')
        require(type(m['target_stamp']) is int and 0<=m['target_stamp']<=0xffff,'invalid declared target build stamp')
        old,new=(snapshot(m[k],root) for k in ('old_commit','new_commit'))
        migration=migration_sources(old,new); defs=migration.pop('definitions'); rows=migration.pop('rows')
        migration['source_commits']={k:m[k] for k in ('old_commit','new_commit')}
        migration['source_hashes']={k:{p:hashlib.sha256(v).hexdigest() for p,v in src.items()} for k,src in (('old',old),('new',new))}
    results={k:inspect(read(plan[k])) for k in ('before','after')}
    errors=[f'{k}: {e}' for k,r in results.items() for e in r['errors']]
    for k,r in results.items():
        if slot not in r['files']: errors.append(f'{k}: required file {slot} missing')
    if migration: errors.extend(migration['errors'])
    if all(slot in r['files'] for r in results.values()):
        before,after=(results[k]['files'][slot] for k in ('before','after'))
        errors.extend(persistence(before,after,plan['contract'],defs,item_defs))
        if REWARD_FIELDS & set(plan['contract']):
            c=plan['contract']
            if before['build_stamp'] != after['build_stamp']: errors.append('reward review requires same save build stamp')
            reward_observations=dict(scope='all eight serialized inventories; packed counts, not active party',
                coins=[before['coins'],after['coins']],
                items={name:[item_count(f['buffer'],item_defs[name]) for f in (before,after)]
                    for name in sorted(set(c.get('item_deltas',{}))|set(c.get('require_items',{})))},
                flags={name:[sp.flag_get(f['buffer'],resolve(name,defs)) for f in (before,after)]
                    for name in sorted(set(c.get('before_flags',{}))|set(c.get('require_flags',{})))})
        if migration:
            destination=resume_destination(before,rows,m['target_stamp']); migration['predicted_continue']=destination
            if after['build_stamp'] != m['target_stamp']: errors.append('after save does not carry declared target build stamp')
            if m['save_at_resume'] and (after['scene'],after['entrance']) != (destination['scene'],destination['entrance']):
                errors.append('after save destination differs from modeled immediate Continue destination')
    for r in results.values():
        for f in r['files'].values(): del f['buffer']
    report=dict(schema=schema,status='failed' if errors else 'static_pass', name=plan['name'],
                inputs=inputs, checks=results, errors=errors, contract=plan['contract'],
                native_status='unverified', migration_acceptance='not_evaluated')
    if migration: report['migration']=migration
    if reward_observations is not None: report['reward_observations']=reward_observations
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('plan'); p.add_argument('--out',required=True); a=p.parse_args()
    try: r=review(json.loads(Path(a.plan).read_text()))
    except (OSError,ValueError,TypeError,KeyError,struct.error) as e:
        r=dict(status='failed',errors=[str(e)],native_status='unverified',migration_acceptance='not_evaluated')
    # Never overwrite a save, manifest, or existing report.
    with Path(a.out).open('x') as out: out.write(json.dumps(r,indent=2)+'\n')
    print(r['status']); return int(r['status']!='static_pass')


if __name__=='__main__': sys.exit(main())

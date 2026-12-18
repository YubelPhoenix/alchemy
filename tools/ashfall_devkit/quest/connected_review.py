"""Compose source-bound NPC quest contracts. Abstract visits, not physical progression."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
import quest_gen as qg
from progression_review import review

SCOPE = 'abstract NPC interactions only; not native progression'


def connected(plan, repo, plan_path=None):
    repo = Path(repo).resolve()
    inputs = {}
    result = dict(schema=1, status='failed', inputs=inputs, changed_inputs=[], inventory={},
                  selected=[], external_assumptions=[], review={}, native_status='unverified', scope=SCOPE, errors=[])
    def read(rel):
        p = (repo / rel).resolve()
        if not p.is_relative_to(repo): raise ValueError('input escapes source root')
        raw = p.read_bytes(); inputs[str(p)] = hashlib.sha256(raw).hexdigest()
        return raw.decode()
    def fail(msg): raise ValueError(msg)
    try:
        if plan_path:
            p = Path(plan_path).resolve(); inputs[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
        if set(plan) != {'schema','selected','external_flags','progression_review'} or plan['schema'] != 1:
            fail('invalid connected plan')
        flags_text = read('games/tbs/include/flags.h')
        definitions = {}
        for name, value in re.findall(r'^\s*#define\s+(FLAG_\w+)\s+(0x[0-9a-fA-F]+|[0-9]+)\s*(?://[^\n]*|/\*[^\n]*\*/)?$', flags_text, re.M):
            v = int(value, 16 if value.startswith('0x') else 10)
            if name in definitions and definitions[name] != v: fail('conflicting flag definition '+name)
            definitions[name] = v
        configs, producers, records, referenced, deps = {}, {}, {}, set(), []
        def flag(qid, key): return 'FLAG_' + qg.upper(qid) + '_' + qg.upper(key)
        def collect(obj):
            if isinstance(obj, dict):
                for k,v in obj.items():
                    if k in ('flag','not_flag') and isinstance(v,str) and v.startswith('FLAG_'): yield k,v
                    else: yield from collect(v)
            elif isinstance(obj,list):
                for item in obj: yield from collect(item)
        for p in sorted((repo/'docs/quests').glob('*.json')):
            cfg = json.loads(read(p)); qid = cfg['id']
            if qid in configs or p.stem != qid: fail('duplicate or mismatched quest identity '+qid)
            configs[qid] = cfg
            inc = Path(cfg['scene_file']).parent / ('quest_'+qid+'.inc')
            source, scene = read(inc), read(cfg['scene_file'])
            if not re.search(r'#include\s+"'+re.escape(inc.name)+r'"',scene): fail('missing scene include '+qid)
            records[qid] = dict(config=str(p.relative_to(repo)), include=str(inc), scene=cfg['scene_file'], physical_puzzles=bool(cfg.get('puzzles')), battles=bool(cfg.get('battles')))
            for k in qg.Gen(cfg,repo,'x').flag_keys():
                name=flag(qid,k)
                if name in producers: fail('duplicate producer '+name)
                if name not in definitions or not re.search(r'\b'+re.escape(name)+r'\b',source): fail('unbound local flag '+name)
                producers[name]=(qid,k); referenced.add(name)
            for kind,name in sorted(set(collect(cfg['npcs']))):
                if name not in definitions or not re.search(r'\b'+re.escape(name)+r'\b',source): fail('unbound external flag '+name)
                deps.append(dict(consumer=qid,flag=name,kind=kind,source_reference=True)); referenced.add(name)
        numbers={}
        for name in sorted(referenced):
            v=definitions[name]
            if v in numbers and numbers[v]!=name: fail('numeric flag alias: '+name+' / '+numbers[v])
            numbers[v]=name
        for d in deps: d['producer']=producers.get(d['flag'],(None,None))[0]
        result['inventory']=dict(quests=records, dependencies=deps, flags_sha256=inputs[str(repo/'games/tbs/include/flags.h')])
        selected=plan['selected']; external=plan['external_flags']
        if not isinstance(selected,list) or not selected or len(set(selected))!=len(selected) or not set(selected)<=configs.keys(): fail('invalid selected quests')
        if not isinstance(external,list) or len(set(external))!=len(external) or not set(external)<=definitions.keys(): fail('invalid external declarations')
        internal_values={definitions[n] for n,(q,k) in producers.items() if q in selected}
        if any(definitions[n] in internal_values for n in external): fail('internal flag or numeric alias cannot be external')
        if len({definitions[n] for n in external}) != len(external): fail('numeric alias among external declarations')
        result.update(selected=selected,external_assumptions=external)
        def resolve(name):
            if name in producers and producers[name][0] in selected:
                q,k=producers[name]; return q+'__'+k
            if name not in external: fail('undeclared external dependency '+name)
            return name
        merged=dict(id='connected',flags=[],messages={},npcs=[],progression_review=copy.deepcopy(plan['progression_review']))
        dispatch=set()
        for qid in selected:
            cfg=configs[qid]
            if any(cfg.get(k) for k in ('puzzles','battles','stages','enter_hook')): fail('unsupported physical, battle, stage or entry scope '+qid)
            local=set(cfg['flags']); pre=qid+'__'
            def localflag(v):
                if v not in local: fail('unknown local flag '+str(v))
                return pre+v
            def transform(obj):
                if isinstance(obj,list): return [transform(x) for x in obj]
                if not isinstance(obj,dict): return obj
                out={}
                for k,v in obj.items():
                    if k in ('flag','not_flag'): out[k]=resolve(v) if v.startswith('FLAG_') else localflag(v)
                    elif k in ('set','clear','once_flag'): out[k]=localflag(v)
                    elif k in ('say','say_leader','ask','full_say'):
                        if v not in cfg['messages']: fail('undeclared message '+v)
                        out[k]=pre+v
                    else: out[k]=transform(v)
                return out
            merged['flags'] += [pre+k for k in cfg['flags']]
            merged['messages'].update({pre+k:v for k,v in cfg['messages'].items()})
            for n in cfg['npcs']:
                key=(cfg['scene_file'],n['table'],n['actor'])
                if key in dispatch: fail('duplicate NPC dispatch '+str(key))
                dispatch.add(key); nxt=transform(n); nxt['name']=pre+n['name']; merged['npcs'].append(nxt)
        spec=merged['progression_review']
        # External assumptions must be explicit, including in the goal/guard specification.
        for _, name in collect(spec):
            if name not in external: fail('undeclared or internal external condition '+name)
        for c in spec.get('cases',[]):
            if c.get('flags'): fail('seeded internal flags are not allowed')
            if not set(c.get('external_flags',[]))<=set(external): fail('undeclared external seed')
        result['review']=review(merged)
        result['status']=result['review']['status']
    except (ValueError,TypeError,KeyError,AttributeError,OSError,SystemExit) as exc:
        result['errors'].append(str(exc)); result['status']='failed'
    result['changed_inputs']=[p for p,h in inputs.items() if not Path(p).is_file() or hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]
    if result['changed_inputs']: result['status']='failed'
    return result


def main(argv):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('plan',type=Path); p.add_argument('repo',type=Path); p.add_argument('--json',type=Path,required=True)
    a=p.parse_args(argv); r=connected(json.loads(a.plan.read_text()),a.repo,a.plan); a.json.write_text(json.dumps(r,indent=2)+'\n'); print('connected:',r['status'],r['errors']); return {'static_pass':0,'failed':1,'unverified':2}[r['status']]

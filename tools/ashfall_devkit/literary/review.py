"""Read-only literary diagnostics. No prose score or automatic rewrites.
Source order within a function is not a complete runtime conversation. C-flow
conditions are retained, and incompatible paths never count as adjacent lines.
"""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from narrative.catalogue import Catalogue, plain, PO, parse_po, git
from narrative.cflow import SceneModel, AND, PARTY
from narrative.engine import VANILLA
import beat_validator
import encounter_ledger
from . import pagination

PROFILE = 'docs/narrative/literary-profiles.json'
PLAN = 'docs/narrative/literary-scope.json'
RULES = {
    'speech': 'N2', 'voice': 'N2', 'conversation': 'N3', 'repetition': 'N3',
    'emotion': 'N1', 'exposition': 'N4', 'continuity': 'N6', 'pacing': 'N8',
    'payoff': 'N7', 'choices': 'N5', 'compare': 'N9', 'dramatic': 'N8', 'pagination': 'N8',
}
SPEECH = re.compile(r"\b(?:cannot|can not|(?:do|does|did|is|are|was|were|has|have|had|will|would|shall|should|could|must) not|I (?:am|will|have|would)|(?:you|we|they) (?:are|will|have|would)|(?:he|she|it|that|there|what|who) (?:is|will|has|would)|let us)\b", re.I)
ADMIN = re.compile(r'\b(?:ledger|petition|registry|manifest|docket|corroborat\w*|dispatch|records?|filing|authorization|permit|testimony|documentation|certif\w*)\b', re.I)
NEG = set('death dead die dying grief despair suffer suffering fear afraid pain hurt lost alone cruel hopeless blood'.split())
POS = set('laugh joke funny smile glad happy thanks thank welcome home feast play friend love relief safe hope'.split())
STOP = set('a an the of to and in is it i you we they he she that this for at on as but with be have has do not are was were will would can could should my your our their me him her them'.split())

def full_entries(text):
    """Compatibility name for the shared, lossless numeric catalogue parser."""
    return parse_po(text)

class LiteraryCatalogue(Catalogue):
    def __init__(self,root,vanilla_rev=VANILLA):
        self.root=Path(root);self.entries=full_entries((self.root/PO).read_text());self.by_id={mid:k for k,(mid,_) in self.entries.items()}
        old=git(self.root,'show',f'{vanilla_rev}:{PO}');self.vanilla=full_entries(old) if old else {};self.vanilla_available=bool(self.vanilla)
        self.vanilla_by_id={mid:(k,t) for k,(mid,t) in self.vanilla.items()}
    def is_vanilla(self,ctx):
        mid,raw=self.entries[ctx];return self.vanilla_by_id.get(mid)==(ctx,raw)
    def is_new(self,ctx):return self.mid(ctx) not in self.vanilla_by_id

def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def filehash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def words(s):
    return re.findall(r"[a-z]+(?:'[a-z]+)?", s.lower())

def terms(s):
    return set(words(s)) - STOP

def similarity(a,b):
    a,b=terms(a),terms(b)
    return len(a&b)/len(a|b) if a and b else 0

def paths(dnf):
    return sorted([sorted([list(l) for l in t]) for t in dnf])

def profile_bindings(plan):
    out = {}
    for v in plan['voice_samples']:
        key = (v['scene'],v['function'])
        if key in out and out[key] != v['speakers']:
            raise ValueError(f'conflicting voice mappings for {key}')
        out[key] = v['speakers']
    return out

def actor(raw):
    return raw.split('|')[0].strip() if isinstance(raw,str) else None

def speaker_for(d, bindings):
    token=actor(d.speaker)
    return bindings.get((d.file,d.func),{}).get(token) or ((PARTY.get(token) or '').lower() or None if token and token.startswith('ACTOR_') else None)

def finding(module, rule, anchor, payload, reason, severity='review'):
    # Text and conditions in payload form the revision signature. Stable ID
    # identifies the review location, not the current wording.
    return dict(id=digest([module,rule,anchor])[:24], module=module, concern=RULES[module],
                rule=rule, anchor=anchor, fingerprint=digest(payload), severity=severity,
                reason=reason, evidence=payload, disposition='unreviewed')

def event_paths(beats, limit=256):
    """Expand authored yes/no paths, retaining staging operations and branch keys."""
    out=[([],[])]
    for i,b in enumerate(beats):
        if 'ask' in b:
            new=[]
            for k,seq in out:
                for ans in ('yes','no'):
                    for subkeys, sub in event_paths(b.get(ans,[]),limit):
                        new.append((k+[(i,ans)]+[((i,ans,j),v) for j,v in subkeys],seq+[b]+sub))
            out=new
        else:
            out=[(k,seq+[b]) for k,seq in out]
        if len(out)>limit: raise ValueError('Eventforge branch expansion exceeds budget')
    return out

def event_review(root, plan_path, cat, occurrences, native_scene=None):
    ev=json.loads(plan_path.read_text()); cli=root/'tools/ashfall_devkit/scene/eventforge.py'
    receipt={'plan':str(plan_path.relative_to(root)),'sha256':filehash(plan_path),'scope':'authored plan; generated C not integration proof','commands':[]}
    binding=native_scene or ev.get('scene')
    receipt['scene_binding']={'scene':binding,'map':ev.get('map'),'required':bool(native_scene),'status':'unverified'}
    args=['--scene',native_scene,'--require-scene-binding'] if native_scene else []
    for op in ('check','c'):
        r=subprocess.run([sys.executable,str(cli),op,str(plan_path),*args],cwd=root,capture_output=True,text=True,timeout=60)
        receipt['commands'].append(dict(op=op,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr))
        if r.returncode: break
    receipt['status']='static_pass' if len(receipt['commands'])==2 and all(r['returncode']==0 for r in receipt['commands']) else 'failed'
    if native_scene:
        receipt['scene_binding']['status']='static_pass' if receipt['status']=='static_pass' else 'failed'
    receipt['shot_contract']='shots' in ev
    variants=[]
    if receipt['status']=='static_pass':
        for k,bs in event_paths(ev['beats']):
            line=[]
            for b in bs:
                if 'say' in b or 'ask' in b:
                    s=b.get('say',b.get('ask')); ctx=b['msg']
                    line.append(dict(speaker=s,context=ctx,text=plain(cat.text(ctx)),
                                     matching_display_sites=[r for r in occurrences.get(ctx,[]) if r['actor']==s]))
            variants.append(dict(branch=k,dialogue=line,ordered_beats=bs,operations=[b for b in bs if 'say' not in b and 'ask' not in b],
                                 mechanical_consequence='requires source/flag and native review'))
    receipt['paths']=variants
    return receipt

def audit(root=ROOT, scenes=None, event_plans=()):
    root=Path(root).resolve()
    event_plans=[p.resolve() for p in event_plans]
    plan=json.loads((root/PLAN).read_text()); profiles=json.loads((root/PROFILE).read_text())
    if profiles['schema']!=1: raise ValueError('unsupported profile schema')
    profiles=profiles['characters']; bindings=profile_bindings(plan)
    cat=LiteraryCatalogue(root,VANILLA)
    if not cat.vanilla_available: raise ValueError('vanilla baseline not available')
    led=json.loads((root/'docs/narrative/encounters.json').read_text()); beats=json.loads((root/'docs/narrative/beats.json').read_text())
    protected={int(v['id']) for v in json.loads((root/'tools/dark_story/heart_canon_pass14.json').read_text())['messages'].values()}
    paths_c=sorted((root/'games/tbs/src/scene').glob('*.c')) if scenes is None else [root/'games/tbs/src/scene'/s for s in scenes]
    if not paths_c or any(p.parent!=root/'games/tbs/src/scene' or not p.is_file() for p in paths_c): raise ValueError('invalid scene scope')
    model=SceneModel(root,files=paths_c,mixed_predicates=True)
    occurrences=collections.defaultdict(list); byfn=collections.defaultdict(list); bychar=collections.defaultdict(list)
    unresolved=[]; choices=[]; findings=[]; regions=collections.defaultdict(list)
    for d,reach,f in model.displays():
        ctx=cat.resolve(d.symbol,d.offset)
        if not ctx or not reach:
            if not ctx: unresolved.append(dict(scene=d.file,function=d.func,line=d.line,symbol=d.symbol,offset=d.offset))
            continue
        text=plain(cat.text(ctx)); char=speaker_for(d,bindings)
        row=dict(scene=d.file,function=d.func,line=d.line,context=ctx,message_id=cat.mid(ctx),actor=actor(d.speaker),character=char,text=text,conditions=paths(reach),kind=d.kind,answer=d.answer)
        if row not in occurrences[ctx]: occurrences[ctx].append(row)
        byfn[(d.file,d.func)].append((row,reach))
        regions[d.file].append(row)
        if char: bychar[char].append(row)
        if 'ask' in str(d.kind).lower() or d.answer is not None:
            choices.append(row)
    for ctx,(mid,raw) in cat.entries.items():
        text=plain(raw); w=words(text)
        if not w or not re.search(r'\{(?:end_wait|end_now|page_break|line_break)\}',raw): continue
        loc=occurrences.get(ctx, []); vanilla=cat.is_vanilla(ctx)
        data=dict(context=ctx,message_id=mid,text=text,raw=raw,origin='vanilla' if vanilla else 'new' if cat.is_new(ctx) else 'modified',protected=mid in protected,scope='source_display' if loc else 'unmapped_dialogue_range' if mid>=4800 else 'system_or_unmapped',locations=loc)
        if SPEECH.search(text):
            findings.append(finding('speech','contraction_candidate',ctx,{**data,'matches':[m.group() for m in SPEECH.finditer(text)]},'Review spoken cadence in context; original wording, emphasis and non-speech can be intentional.'))
        if len(ADMIN.findall(text))>=2 and not vanilla and mid>=4800:
            findings.append(finding('exposition','administrative_density',ctx,data,'Check whether this information is better conveyed through action or human consequences.'))
        if not vanilla and ctx in cat.vanilla and mid>=4800:
            old=plain(cat.vanilla[ctx][1]); sim=similarity(old,text)
            if sim>=.60 and old!=text:
                findings.append(finding('compare','near_vanilla_rewrite',ctx,{**data,'vanilla':old,'lexical_similarity':round(sim,3)},'Review whether the rewrite adds value; do not restore automatically.'))
        chars=sorted({r['character'] for r in loc if r['character']})
        for char in chars:
            profile=profiles.get(char,{})
            hits=[t for t in profile.get('review_terms',[]) if re.search(r'\b'+re.escape(t)+r'\b',text,re.I)]
            if hits and not vanilla:
                findings.append(finding('voice','profile_review_terms',f'{ctx}:{char}',{**data,'character':char,'matches':hits,'profile':profile},'Possible voice mismatch; term usage alone does not establish a defect.'))
    # Catalogue-wide explicit page audit; source pairs restricted to the selected
    # scene files and their recursive local includes.
    page_paths = set(paths_c)
    pending = list(paths_c)
    while pending:
        parent = pending.pop()
        for name in re.findall(r'^[ \t]*#include "([^"]+\.inc)"', parent.read_text(), re.M):
            child = (parent.parent / name).resolve()
            if child.is_file() and child not in page_paths:
                page_paths.add(child)
                pending.append(child)
    page_sources = {str(p.relative_to(root)): p.read_text() for p in page_paths}
    page_report = pagination.audit(cat.entries, page_sources)
    for item in page_report['findings']:
        anchor = ':'.join(str(item.get(k, '')) for k in ('context','page','source','previous_context'))
        evidence = {k:v for k,v in item.items() if k != 'line'}
        findings.append(finding('pagination', item['rule'], anchor, evidence,
                                'Review textbox context; preserve intentional short utterances and reflow accidental fragments.',
                                severity=item['severity']))
    groups=[]
    for (scene,fn),items in sorted(byfn.items()):
        # Distinguish adjacent source locations from guaranteed runtime adjacency.
        rows=sorted(items,key=lambda t:(t[0]['line'],t[0]['message_id'],str(t[0]['answer'])))
        if len(rows)>1:
            groups.append(dict(scene=scene,function=fn,scope='source order, helpers/loops/branch joins not reconstructed',lines=[r for r,_ in rows]))
        seen=set()
        for (a,ar),(b,br) in zip(rows,rows[1:]):
            if a['line']==b['line'] or a['answer'] is not None or b['answer'] is not None or not AND(ar,br): continue
            if a['context']==b['context']: continue
            sim=similarity(a['text'],b['text'])
            if sim>=.55 and min(len(terms(a['text'])),len(terms(b['text'])))>=3:
                key=(a['context'],b['context'])
                if key not in seen:
                    findings.append(finding('conversation','compatible_source_neighbor_overlap',f'{scene}:{fn}:{key}',{'left':a,'right':b,'similarity':round(sim,3)},'Review whether this nearby exchange repeats the same idea. Runtime adjacency is not proven.'));seen.add(key)
        total=sum(len(words(r['text'])) for r,_ in rows)
        if total>=180 and len(rows)>=6:
            findings.append(finding('pacing','function_dialogue_volume',f'{scene}:{fn}',dict(lines=len(rows),words=total,contexts=sorted({r['context'] for r,_ in rows})), 'Upper-bound source volume includes alternative paths; review actual Eventforge paths and native delivery.'))
    # Global exact and repeated four-word phrases, distinct catalogue entries only.
    phrase=collections.defaultdict(set)
    for ctx in occurrences:
        if cat.is_vanilla(ctx): continue
        ws=words(plain(cat.text(ctx)))
        for i in range(len(ws)-3):
            gram=tuple(ws[i:i+4])
            if len(set(gram)-STOP)>=2: phrase[' '.join(gram)].add(ctx)
    for gram,cs in sorted(phrase.items()):
        if len(cs)>=4:
            findings.append(finding('repetition','shared_fourgram',gram,{'phrase':gram,'contexts':sorted(cs)},'Review repeated language across distinct rewritten messages; motifs may be intentional.'))
    regional=[]
    for scene,rows in sorted(regions.items()):
        unique={r['context']:r for r in rows}; w=[w for r in unique.values() for w in words(r['text'])]
        neg=sum(t in NEG for t in w); pos=sum(t in POS for t in w)
        r=dict(scene=scene,unique_messages=len(unique),words=len(w),negative_cues=neg,positive_cues=pos)
        regional.append(r)
        if len(unique)>=10 and neg>=8 and neg>3*max(1,pos):
            findings.append(finding('emotion','tone_cue_imbalance',scene,r,'Lexical tone cue only; review contrast, setting and earned relief in chronological context.'))
    for row in choices:
        if row['answer'] is None:
            unit=model.units[row['scene']];fn=unit.functions.get(row['function'])
            setters=[];clearers=[];calls=[]
            if fn:
                setters=[dict(flag=k,conditions=paths(r),line=l) for k,r,l in fn.sets if r]
                clearers=[dict(flag=k,conditions=paths(r),line=l) for k,r,l in fn.clears if r]
                calls=[dict(function=k,conditions=paths(r),line=l) for k,r,l in fn.calls if r]
            row['consequence_evidence']=dict(setters=setters,clearers=clearers,calls=calls,scope='whole function; ownership by this answer not proven')
            findings.append(finding('choices','choice_source_review',f"{row['scene']}:{row['function']}:{row['line']}:{row['context']}",row,'Trace both responses, persistent flags, gates and Save/Continue. Dialogue difference is not a mechanical consequence.'))
    for m in led['meetings']:
        findings.append(finding('continuity','relationship_review',m['id'],m,'Review emotional progression and earned callbacks; indexed co-participation is not acceptance.'))
    for t in beats['threads']:
        findings.append(finding('payoff','thread_review',t['id'],t,'Review actual setup, partial answers and consequences; protected mysteries must remain concealed.'))
    event_results=[event_review(root,p.resolve(),cat,occurrences) for p in event_plans]
    for r in event_results:
        findings.append(finding('dramatic','eventforge_delivery_review',r['plan'],r,'Inspect actual source integration, branch timing and native framing; generated C is not runtime proof.'))
    errors=encounter_ledger.audit(led,root)+beat_validator.audit(beats,beat_validator.po_messages((root/PO).read_text()),root)
    errors.extend(f"Eventforge failed: {e['plan']}" for e in event_results if e['status']!='static_pass')
    # Fingerprint source, local includes, headers and the exact profile and plan inputs.
    files=set(paths_c)|{root/PO,root/PROFILE,root/PLAN,root/'docs/narrative/encounters.json',root/'docs/narrative/beats.json',root/'tools/dark_story/heart_canon_pass14.json'}
    files.update((root/'games/tbs/src/scene').rglob('*.inc'));files.update((root/'games/tbs/include').rglob('*.h'))
    files.update([Path(__file__),Path(pagination.__file__),root/'tools/qa/narrative/cflow.py',root/'tools/qa/narrative/catalogue.py',root/'tools/qa/beat_validator.py',root/'tools/qa/encounter_ledger.py',root/'tools/ashfall_devkit/scene/eventforge.py',root/'tools/ashfall_devkit/scene/shot_review.py',*event_plans])
    files.update(root/p['path'] for p in beats['protected'])
    fingerprints={str(p.relative_to(root)):filehash(p) for p in sorted(files)}
    # Dedupe same source finding identity while retaining variant evidence.
    unique={}
    for f in findings:
        if f['id'] not in unique: unique[f['id']]=f
    findings=sorted(unique.values(),key=lambda f:(f['concern'],f['module'],f['anchor']))
    return dict(schema=2,status='failed' if errors else 'static_review_required',literary_acceptance='not_evaluated',native_status='unverified',errors=errors,source_commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),inputs=fingerprints,scope=dict(catalogue=len(cat.entries),scene_files=len(paths_c),scene_names=[p.name for p in paths_c],mapped_messages=len(occurrences),unmapped_messages=len(cat.entries)-len(occurrences),unresolved_displays=unresolved,protected=len(protected),event_plans=len(event_results)),counts=dict(collections.Counter(f['module'] for f in findings)),findings=findings,conversations=groups,character_profiles={c:dict(profile=profiles.get(c),messages=len({r['context'] for r in rs}),mapped_lines=rs) for c,rs in sorted(bychar.items())},region_metrics=regional,choice_inventory=choices,relationships=led['meetings'],threads=beats['threads'],concealed=beats['concealed'],eventforge=event_results)

def gate(report, decisions, root=ROOT, baseline=None):
    """Fail on stale inputs, invalid dispositions, and new/reopened reviewed IDs.
    Unreviewed legacy candidates remain visible. Gate never certifies prose quality.
    """
    current={f['id']:f for f in report['findings']}; failures=list(report['errors']); accepted=set(); seen=set()
    for path,h in report['inputs'].items():
        p=Path(root)/path
        if not p.is_file() or filehash(p)!=h: failures.append('stale input: '+path)
    for d in decisions:
        fid=d.get('id'); f=current.get(fid)
        if fid in seen: failures.append('duplicate decision: '+str(fid));continue
        seen.add(fid)
        if not f or d.get('fingerprint')!=f['fingerprint'] or d.get('disposition') not in ('intentional','defer','confirmed_defect') or not str(d.get('reason','')).strip():
            failures.append('stale or invalid decision: '+str(fid));continue
        if d['disposition']=='intentional': accepted.add(fid)
    new=[]
    if baseline is not None:
        if report['scope'].get('scene_names')!=baseline['scope'].get('scene_names') or [r['plan'] for r in report.get('eventforge',[])]!=[r['plan'] for r in baseline.get('eventforge',[])]: failures.append('audit scope differs from baseline')
        old={f['id']:f['fingerprint'] for f in baseline['findings']}
        new=[f['id'] for f in current.values() if old.get(f['id'])!=f['fingerprint'] and f['id'] not in accepted]
    return dict(status='failed' if failures or new else 'static_gate_pass',errors=failures,new_or_changed_candidates=new,remaining_review=len(current)-len(accepted),accepted_intentional=len(accepted),literary_acceptance='not_evaluated',native_status='unverified')

def source_bound_speech(report):
    """Explicit source-only editorial queue; never certify excluded text."""
    if not report.get('scope', {}).get('scene_names'):
        raise ValueError('source-bound speech requires a named scene scope')
    candidates=[f for f in report['findings'] if f['module']=='speech']
    selected=[f for f in candidates if f['evidence'].get('locations') and
              f['evidence'].get('scope')=='source_display']
    return dict(status=report['status'], errors=report['errors'], scope=report['scope'],
                literary_acceptance='not_evaluated', native_status=report['native_status'],
                source_commit=report['source_commit'], findings=selected,
                selection=dict(kind='source_bound_speech', total_candidates=len(candidates),
                               selected=len(selected), excluded_unmapped=len(candidates)-len(selected),
                               note='Excluded candidates remain in full speech audit; no literary or native acceptance.'))

def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['audit','voice','conversation','repetition','emotion','exposition','continuity','pacing','payoff','choices','compare','dramatic','review','gate','timeline','speech']);p.add_argument('--out',type=Path);p.add_argument('--report',type=Path);p.add_argument('--baseline',type=Path);p.add_argument('--decisions',type=Path);p.add_argument('--scene',action='append');p.add_argument('--event',type=Path,action='append',default=[]);p.add_argument('--character');p.add_argument('--source-bound',action='store_true',help='Speech only: select actual display sites in explicit scene scope; retain omitted counts and audit errors');a=p.parse_args(argv)
    try:
        if a.source_bound and (a.command!='speech' or not a.scene or a.report):
            raise ValueError('--source-bound requires speech with explicit --scene and live source audit')
        r=json.loads(a.report.read_text()) if a.report else audit(ROOT,a.scene,a.event)
        if a.source_bound: r=source_bound_speech(r)
        elif a.command=='gate': r=gate(r,json.loads(a.decisions.read_text()) if a.decisions else [],baseline=json.loads(a.baseline.read_text()) if a.baseline else None)
        elif a.command not in ('audit','review'):
            module='continuity' if a.command=='timeline' else a.command
            out=dict(status=r['status'],errors=r['errors'],scope=r['scope'],literary_acceptance=r['literary_acceptance'],findings=[f for f in r['findings'] if f['module']==module])
            key={'voice':'character_profiles','conversation':'conversations','emotion':'region_metrics','choices':'choice_inventory','payoff':'threads','continuity':'relationships','dramatic':'eventforge'}.get(module)
            if key: out[key]=r[key]
            if a.character and module=='voice': out[key]={a.character:r[key].get(a.character)};out['findings']=[f for f in out['findings'] if f['evidence'].get('character')==a.character]
            r=out
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as e: r=dict(status='failed',errors=[str(e)])
    body=json.dumps(r,indent=2,ensure_ascii=False)+'\n'
    if a.out: a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(body)
    else: print(body,end='')
    return int(r['status']=='failed')

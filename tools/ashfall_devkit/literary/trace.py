"""Bounded source-ordered conversation candidates, not a C interpreter.

Enumerates syntactic if/else paths and returns; never combines alternatives into
one exchange. Unsupported constructs, unresolved cursors and helper boundaries
are explicit gaps. A structural path is NOT proof of runtime feasibility.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import sys

from literary import review as r
from narrative.cflow import SceneModel, SHOW, ASK3
from narrative.catalogue import decoded_ability_names

MAX_PATHS = 128

class Unsupported(ValueError):
    pass


def parse(tokens):
    """Small structural parser. Fail closed on control flow we cannot order."""
    def balanced(i, opening, closing):
        if tokens[i][0] != opening:
            raise Unsupported('expected '+opening)
        depth = 1
        j = i + 1
        while j < len(tokens):
            depth += tokens[j][0] == opening
            depth -= tokens[j][0] == closing
            if not depth:
                return j
            j += 1
        raise Unsupported('unclosed '+opening)

    def stmt(i):
        word, line = tokens[i]
        if word == '{':
            j = balanced(i, '{', '}')
            return ('block', block(i+1, j)), j+1
        if word == 'if':
            j = balanced(i+1, '(', ')')
            cond = tokens[i+2:j]
            yes, k = stmt(j+1)
            no = ('block', [])
            if k < len(tokens) and tokens[k][0] == 'else':
                no, k = stmt(k+1)
            return ('if', line, cond, yes, no), k
        if word in {'for','while','do','switch','goto','break','continue','case','default'} or (i+1<len(tokens) and tokens[i+1][0]==':'):
            raise Unsupported(f'{line}: {word} not reconstructed')
        k, depth = i, 0
        while k < len(tokens):
            t = tokens[k][0]
            if t == ';' and depth == 0:
                return ('return' if word=='return' else 'statement', tokens[i:k]), k+1
            depth += t in ('(', '[', '{')
            depth -= t in (')', ']', '}')
            k += 1
        raise Unsupported(f'{line}: incomplete statement')

    def block(i, end):
        result=[]
        while i < end:
            node, j = stmt(i)
            if j <= i or j > end:
                raise Unsupported('invalid statement boundary')
            result.append(node); i=j
        return result
    return ('block', block(0,len(tokens)))


def token_text(tokens):
    return ' '.join(x[0] for x in tokens)


def build_trace(unit, fn, cat, bindings, limit=MAX_PATHS, focus_line=None, helpers=None, stack=(), tree_override=None, partition=True):
    """Retain display/operation ordering, branch conditions and explicit gaps.

    The C-flow reader supplies message IDs and conditions, not execution order.
    Only unique display identities at a source site may be emitted. Multiple
    cursor alternatives at a join remain unresolved instead of being guessed.
    """
    if type(limit) is not int or not 1 <= limit <= MAX_PATHS:
        raise ValueError('invalid path budget')
    graph=None
    stack=(*stack,fn.name)
    def result(status, paths, gaps):
        return dict(scene=unit.name,function=fn.name,status=status,paths=paths,gaps=sorted(set(gaps)),
                    focus_line=focus_line,control_tree=graph,
                    scope='syntactic paths; reachability, native timing and external calls not proven',line_coordinates='preprocessed translation unit with local includes expanded')
    try:
        tree=parse(fn.toks) if tree_override is None else tree_override
    except (Unsupported, IndexError) as e:
        return result('unsupported',[],[str(e)])
    def nodes(n):
        yield n
        if n[0]=='block':
            for sub in n[1]: yield from nodes(sub)
        elif n[0]=='if':
            yield from nodes(n[3]); yield from nodes(n[4])
    if focus_line is not None:
        found=[n for n in nodes(tree) if n[0]=='if' and n[1]==focus_line]
        if len(found)!=1: raise ValueError(f'focus must identify exactly one if: {unit.name}:{fn.name}:{focus_line}')
        tree=found[0]
    # The tree itself survives the path budget, preserving nested control order.
    graph=tree
    # The existing C reader identifies sites by line, not token offset. Reject
    # ambiguous same-line statement associations rather than duplicating a line.
    line_use=collections.Counter()
    for node in nodes(tree):
        if node[0] in ('statement','return'):
            line_use.update({line for _,line in node[1]})
    helpers=helpers or {}
    sites=collections.defaultdict(list)
    for d in fn.displays:
        ctx=cat.resolve(d.symbol,d.offset)
        if d.dnf:
            row=dict(kind='dialogue',line=d.line,function=fn.name,context=ctx,message_id=cat.mid(ctx),actor=r.actor(d.speaker),character=r.speaker_for(d,bindings),
                     text=r.plain(cat.text(ctx)) if ctx else None,answer=d.answer,display_kind=d.kind)
            if row not in sites[d.line]: sites[d.line].append(row)
    calls=collections.defaultdict(set)
    for name,reach,line in fn.calls:
        if reach: calls[line].add(name)
    direct=collections.defaultdict(set)
    for symbol,reach,line,name in fn.direct_messages:
        if reach: direct[line].add((symbol,name))
    subtraces={}
    def statement(tokens, states):
        if not tokens: return states
        line=tokens[0][1]; text=token_text(tokens)
        lines=sorted({n for _,n in tokens})
        found=[x for n in lines for x in sites[n]]
        local_calls=set().union(*(calls[n] for n in lines))
        refs=set().union(*(direct[n] for n in lines))
        names={v for i,(v,_) in enumerate(tokens[:-1]) if tokens[i+1][0]=='('}
        op=dict(kind='source',line=line,code=text,function=fn.name)
        base_gaps=[]
        if any(line_use[n]>1 and sites[n] for n in lines):
            base_gaps.append(f'{line}: multiple source statements share a display line')
            found=[]
        # Reviewed wrapper contracts bind literal arguments to the display.
        # Hash validation is performed before trace construction; dynamic
        # arguments deliberately stay unknown.
        explicit=None
        call=re.fullmatch(r'([A-Za-z_]\w*) \( ([A-Za-z_]\w*) , ([A-Za-z_]\w*) \)',text)
        if call and call[1] in helpers and not found:
            contract=helpers[call[1]]
            args=call.groups()[1:]
            ctx=cat.resolve(args[contract.get('message_index',0)])
            actor=args[contract.get('actor_index',1)]
            if ctx and actor.startswith('ACTOR_'):
                explicit=dict(kind='dialogue',line=line,function=fn.name,context=ctx,message_id=cat.mid(ctx),actor=actor,
                              character=bindings.get((unit.name,fn.name),{}).get(actor),text=r.plain(cat.text(ctx)),
                              answer=None,display_kind='line',evidence='reviewed literal wrapper',wrapper=call[1])
                local_calls.discard(call[1]);refs={pair for pair in refs if pair[1]!=call[1]}
        # Only standalone zero-argument local calls; callee return is not caller return.
        simple=re.fullmatch(r'([A-Za-z_]\w*) \( \)',text)
        nested=None
        if simple and simple[1] in local_calls and not found:
            name=simple[1];callee=unit.functions.get(name)
            if callee and (callee.displays or callee.direct_messages or callee.calls) and name not in stack and len(stack)<8:
                if name not in subtraces:
                    subtraces[name]=build_trace(unit,callee,cat,bindings,limit=limit,helpers=helpers,stack=stack,partition=False)
                candidate=subtraces[name]
                if candidate['paths']:
                    nested=candidate;local_calls.discard(name)
        byline=collections.defaultdict(list)
        for x in found: byline[x['line']].append(x)
        if not found and names & (SHOW|ASK3|{'SARAH_SAYS','SARAH_ISAAC_SAYS'}):
            base_gaps.append(f'{line}: display has no resolved source cursor')
        unknown_calls=[]
        for name in sorted(local_calls):
            helper=unit.functions.get(name)
            if not helper or (not found and (helper.displays or helper.direct_messages or helper.calls or any(v in SHOW|ASK3 for v,_ in helper.toks))):
                base_gaps.append(f'{line}: unexpanded helper {name}');unknown_calls.append(name)
        if refs and not found:
            base_gaps.append(f'{line}: message passed through unresolved helper {sorted(refs)}')
        # Menu assignment: preserve the response domain, not an automatic
        # correlation with arbitrary C expressions. The actual engine returns
        # 0=yes / 1=no; only literal comparison of the assigned variable is
        # annotated below, and any subsequent write invalidates the binding.
        menu=re.fullmatch(r'([A-Za-z_]\w*) = Event_AskYesNoWithActorAnimation \( [^;]+ \)',text)
        if any('AskYesNo' in n for n in names) and not any(x['display_kind']=='ask' for x in found) and not menu:
            base_gaps.append(f'{line}: response value not interpreted')
        if '?' in [t for t,_ in tokens] and found:
            base_gaps.append(f'{line}: conditional expression at display site')
        ternary=re.fullmatch(r'Event_SetMessageId \( (.+) \? (Msg[A-Za-z0-9_]+) : (Msg[A-Za-z0-9_]+) \)',text)
        setter=re.fullmatch(r'Event_SetMessageId \( (Msg[A-Za-z0-9_]+|[0-9]+)(?: \+ ([0-9]+))? \)',text)
        out=[]
        for st in states:
            if st['returned']:out.append(st);continue
            if nested:
                for child in nested['paths']:
                    out.append(dict(st,conditions=st['conditions']+[dict(c,callee=nested['function'],call_line=line) for c in child['conditions']],
                        steps=st['steps']+[op,dict(kind='call_enter',line=line,function=nested['function'])]+child['steps']+[dict(kind='call_exit',line=line,function=nested['function'])],
                        gaps=st['gaps']+base_gaps+[f'{line}: {nested["function"]}: {g}' for g in child['gaps']],cursor=None,answers={}))
                continue
            cursor=st['cursor']; answers=dict(st['answers']);gaps=list(base_gaps)
            # Invalidate any tracked variable on an unmodeled write or address use.
            for v in list(answers):
                if re.search(r'\b'+re.escape(v)+r' (?:=|\+\+|--|\+=|-=)|& '+re.escape(v)+r'\b',text):answers.pop(v)
            if ternary and not found:
                for taken,symbol in ((True,ternary[2]),(False,ternary[3])):
                    ctx=cat.resolve(symbol)
                    out.append(dict(st,conditions=st['conditions']+[dict(line=line,expression=ternary[1],taken=taken)],steps=st['steps']+[op],
                        cursor=cat.mid(ctx),answers=answers,gaps=st['gaps']+gaps+([] if ctx else [f'{line}: unknown conditional message {symbol}'])))
                continue
            if setter:
                ctx=cat.resolve('#'+setter[1] if setter[1].isdigit() else setter[1],int(setter[2] or 0))
                cursor=cat.mid(ctx)
            elif 'Event_SetMessageId' in names or 'Event_SkipMessages' in names or unknown_calls:
                cursor=None
            variants=[([],cursor)]
            if explicit:variants=[([explicit],None)]
            for n, rows in sorted(byline.items()):
                next_variants=[]
                for seq,cursor in variants:
                    primary=[x for x in rows if x['answer'] is None]
                    if len(primary)>1 and cursor is not None:
                        primary=[x for x in primary if x['message_id']==cursor]
                    if len(primary)!=1 or not primary[0]['context']:
                        gaps.append(f'{n}: ambiguous display cursor or multiple displays');next_variants.append((seq,None));continue
                    p=primary[0]
                    if p['display_kind']=='ask':
                        replies=[x for x in rows if x['answer'] is not None and x['message_id']==p['message_id']+(1 if x['answer']=='yes' else 2)]
                        if len(replies)!=2 or {x['answer'] for x in replies}!={'yes','no'} or not all(x['context'] for x in replies):
                            gaps.append(f'{n}: unresolved question answers');next_variants.append((seq,None));continue
                        next_variants.extend((seq+[p,a],p['message_id']+3) for a in replies)
                    elif not any(x['answer'] is not None for x in rows):
                        next_variants.append((seq+[p],p['message_id']+1))
                    else:
                        gaps.append(f'{n}: unresolved display variants');next_variants.append((seq,None))
                variants=next_variants
            for v,cursor in variants:
                if menu:
                    # No dialogue cursor advance is inferred from this command.
                    for answer in (0,1):
                        out.append(dict(conditions=st['conditions'],steps=st['steps']+[op]+v+[dict(kind='menu_response',line=line,variable=menu[1],value=answer,answer='yes' if answer==0 else 'no')],returned=False,gaps=st['gaps']+gaps,cursor=None,answers={**answers,menu[1]:answer}))
                else:
                    out.append(dict(conditions=st['conditions'],steps=st['steps']+[op]+v,returned=False,gaps=st['gaps']+gaps,cursor=cursor,answers=answers))
        return out
    def run(node, states):
        kind=node[0]
        if kind=='block':
            for sub in node[1]: states=run(sub,states)
        elif kind=='if':
            _,line,cond,yes,no=node
            active=[s for s in states if not s['returned']]
            done=[s for s in states if s['returned']]
            # Conditional calls may have side effects. Keep the condition as
            # evidence, and don't correlate arbitrary expressions across time.
            expr=token_text(cond)
            for value,branch in ((True,yes),(False,no)):
                branch_states=[]
                match=re.fullmatch(r'([A-Za-z_]\w*) (==|!=) ([01])',expr)
                for s in active:
                    known=s['answers'].get(match[1]) if match else None
                    if known is not None:
                        truth=(known==int(match[3])) if match[2]=='==' else (known!=int(match[3]))
                        if truth!=value:continue
                    branch_states.append(dict(s,conditions=s['conditions']+[dict(line=line,expression=expr,taken=value)]))
                direct_menu=re.fullmatch(r'Event_AskYesNoWithActorAnimation \( (ACTOR_\w+) , ([01]) \) (==|!=) ([01])',expr)
                if direct_menu:
                    response=int(direct_menu[4]) if (value==(direct_menu[3]=='==')) else 1-int(direct_menu[4])
                    branch_states=[dict(s,steps=s['steps']+[dict(kind='menu_response',line=line,actor=direct_menu[1],value=response,answer='yes' if response==0 else 'no')],cursor=None) for s in branch_states]
                elif any(v in SHOW|ASK3 or 'AskYesNo' in v for v,_ in cond):
                    branch_states=[dict(s,gaps=s['gaps']+[f'{line}: dialogue in condition not reconstructed']) for s in branch_states]
                done.extend(run(branch,branch_states))
            states=done
        else:
            states=statement(node[1],states)
            if kind=='return':states=[dict(s,returned=True) for s in states]
        if len(states)>limit:raise Unsupported(f'path budget exceeded ({limit})')
        return states
    try: paths=run(tree,[dict(conditions=[],steps=[],returned=False,gaps=[],cursor=None,answers={})])
    except Unsupported as e:
        report=result('unsupported',[],[str(e)])
        if partition and tree[0]=='block':
            # Keep all top-level nodes; do not compose independent segments.
            groups=[];pending=[]
            for node in tree[1]:
                if node[0]=='if':
                    if pending:groups.append(pending);pending=[]
                    groups.append([node])
                else:pending.append(node)
            if pending:groups.append(pending)
            report['segments']=[build_trace(unit,fn,cat,bindings,limit=limit,helpers=helpers,stack=stack[:-1],tree_override=('block',g),partition=False) for g in groups]
            report['segment_scope']='Independent top-level groups; incoming cursor/locals unknown; returns and cross-segment dependencies not composed.'
        return report
    for p in paths:
        lines=[s for s in p['steps'] if s['kind']=='dialogue']
        candidates=[]
        for i,row in enumerate(lines):
            if row['context'] and not cat.is_vanilla(row['context']):
                matches=[m.group() for m in r.SPEECH.finditer(row['text'])]
                if matches: candidates.append(dict(concern='N2',rule='speech_candidate',index=i,matches=matches,context=row['context']))
                if len(r.ADMIN.findall(row['text']))>=2:candidates.append(dict(concern='N4',rule='administrative_density',index=i,context=row['context']))
            if i:
                left=lines[i-1]
                overlap=r.similarity(left['text'],row['text'])
                if overlap>=.55 and min(len(r.terms(left['text'])),len(r.terms(row['text'])))>=3:
                    candidates.append(dict(concern='N3',rule='path_neighbor_overlap',indices=[i-1,i],similarity=round(overlap,3),contexts=[left['context'],row['context']]))
        p['editorial_review']=dict(words=sum(len(r.words(x['text'])) for x in lines),messages=len(lines),
                                  candidates=candidates,scope='lexical review cues within this structural path; no literary acceptance')
    gaps=[g for p in paths for g in p['gaps']]
    return result('partial' if gaps else 'ordered_candidates',paths,gaps)


def compare_event(trace, receipt):
    """Exact ordered contiguous dialogue comparison, with explicit ambiguity.

    Match text IDs AND actors. A match is a dialogue-order receipt only, not a
    movement/branch feasibility or shot contract assertion.
    """
    matches=[]
    for variant in receipt['paths']:
        expected=[(d['context'],d['speaker']) for d in variant['dialogue']]
        rows=[]
        for i,p in enumerate(trace['paths']):
            actual=[(s['context'],s['actor']) for s in p['steps'] if s['kind']=='dialogue']
            if expected:
                for j in range(len(actual)-len(expected)+1):
                    if actual[j:j+len(expected)]==expected:
                        rows.append(dict(path=i,offset=j,full_dialogue=actual==expected,unresolved=bool(p['gaps'])))
        matches.append(dict(branch=variant['branch'],expected=expected,matches=rows,
                            status='ordered_match' if any(not m['unresolved'] for m in rows) else 'partial_match' if rows else 'unmatched'))
    return dict(plan=receipt['plan'],variants=matches,scope='dialogue order only; staging and native reachability unverified')


def audit(root, selections, event_plans=(), focuses=(), native_scene=None):
    root=Path(root).resolve()
    plan=json.loads((root/r.PLAN).read_text());bindings=r.profile_bindings(plan)
    cat=r.LiteraryCatalogue(root)
    if not cat.vanilla_available:raise ValueError('vanilla baseline not available')
    names=sorted({scene for scene,_ in selections}|{scene for scene,_,_ in focuses})
    directory=root/'games/tbs/src/scene'
    files=[directory/name for name in names]
    if not files or any(p.parent!=directory or not p.is_file() for p in files):raise ValueError('invalid scene scope')
    model=SceneModel(root,files=files,mixed_predicates=True)
    traces=[];occurrences=collections.defaultdict(list)
    helper_file=root/'docs/narrative/literary-helpers.json'
    helpers=collections.defaultdict(dict)
    if helper_file.exists():
        data=json.loads(helper_file.read_text())
        if data['schema']!=1: raise ValueError('unsupported helper schema')
        for h in data['wrappers']:
            scene=h['scene']
            if scene not in model.units:continue
            unit=model.units[scene]
            if r.filehash(unit.path)!=h['source_sha256'] or h['implementation'] not in unit.functions:
                raise ValueError(f'stale helper contract: {scene}:{h["call"]}')
            body=token_text(unit.functions[h['implementation']].toks)
            if hashlib.sha256(body.encode()).hexdigest()!=h['implementation_sha256']:
                raise ValueError(f'stale helper implementation: {scene}:{h["call"]}')
            if h['call'] in helpers[scene]:raise ValueError('duplicate helper contract')
            helpers[scene][h['call']]=h
    for scene,fn,focus in [(s,f,None) for s,f in selections]+list(focuses):
        unit=model.units[scene]
        if fn not in unit.functions:raise ValueError(f'unknown function {scene}:{fn}')
        traces.append(build_trace(unit,unit.functions[fn],cat,bindings,focus_line=focus,helpers=helpers[scene]))
    for d,reach,_ in model.displays():
        ctx=cat.resolve(d.symbol,d.offset)
        if ctx and reach:occurrences[ctx].append(dict(actor=r.actor(d.speaker),scene=d.file,function=d.func,line=d.line))
    receipts=[r.event_review(root,Path(p).resolve(),cat,occurrences,native_scene=native_scene) for p in event_plans]
    ledger=json.loads((root/'docs/narrative/encounters.json').read_text())
    profiles=json.loads((root/r.PROFILE).read_text())['characters']
    intelligence={k:dict(profile=v,relationships=[dict(id=m['id'],participants=m['participants'],location=m['location'],state_flags=m['state_flags'],knowledge=m['knowledge_and_branch_limits'],relationship_after=m['relationship_after']) for m in ledger['meetings'] if k in m['participants']]) for k,v in profiles.items()}
    inputs=set(files)|{root/r.PO,root/r.PLAN,root/r.PROFILE,root/'docs/narrative/encounters.json',Path(__file__),Path(r.__file__),root/'tools/qa/narrative/cflow.py',root/'tools/qa/narrative/catalogue.py',root/'tools/ashfall_devkit/scene/eventforge.py',root/'games/tbs/src/overworld/event_commands/script.c',root/'tools/ashfall_devkit/scene/shot_review.py',root/'docs/ashfall-narrative-canon.json',root/'games/tbs/src/window/window/decode.c',root/'games/tbs/include/ability_ids.h',*map(Path,event_plans)}
    if helper_file.exists():inputs.add(helper_file)
    if native_scene:
        inputs.update(root/p for p in ('games/tbs/src/field/maps.c','games/tbs/src/field/scenes.s','games/tbs/src/system/resource/directory.s','tools/qa/collision/core.py','tools/qa/map_graphics/viewer.py','tools/qa/map_graphics/terrain.py'))
    inputs.update((root/'games/tbs/src/scene').rglob('*.inc'));inputs.update((root/'games/tbs/include').rglob('*.h'))
    return dict(schema=1,inputs={str(p.resolve().relative_to(root)):r.filehash(p) for p in sorted(inputs)},status='failed' if any(e['status']!='static_pass' for e in receipts) else 'review_required',
                traces=traces,eventforge=receipts,alignment=[dict(scene=t['scene'],function=t['function'],focus_line=t['focus_line'],**compare_event(t,e)) for t in traces for e in receipts],
                character_intelligence=intelligence,knowledge_contracts=json.loads((root/'docs/ashfall-narrative-canon.json').read_text()),non_scene_ability_name_ranges=decoded_ability_names(root,cat),literary_acceptance='not_evaluated',native_status='unverified')


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--function',action='append',default=[],help='scene.c:function');p.add_argument('--focus',action='append',default=[],help='scene.c:function:if-line (expanded translation unit)');p.add_argument('--event',type=Path,action='append',default=[]);p.add_argument('--out',type=Path);a=p.parse_args(argv)
    try:
        sel=[tuple(x.split(':',1)) for x in a.function]
        if any(len(x)!=2 for x in sel) or len(set(sel))!=len(sel):raise ValueError('invalid/duplicate function scope')
        focus=[(s,f,int(n)) for s,f,n in (x.split(':',2) for x in a.focus)]
        if len(set(focus))!=len(focus):raise ValueError('duplicate focus scope')
        report=audit(r.ROOT,sel,a.event,focus)
    except (ValueError,OSError,KeyError,TypeError) as e:report=dict(status='failed',errors=[str(e)])
    body=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    if a.out:a.out.write_text(body)
    else:print(body,end='')
    return int(report['status']=='failed')

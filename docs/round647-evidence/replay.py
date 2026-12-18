"""R647 Royal Sentinel connected escape/rematch, native controller only."""
import argparse, copy, json, sys, struct
from pathlib import Path
from unittest.mock import patch
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
import battle_controller as bc
import tactical_probe as tp
from ashfall_runner import Run

def tactical(s, reader, out, strategy='attack', max_seconds=1000, log=print, plan=None):
    start=bc.game_clock(s); rep={'strategy':'native menu tactical probe','commands':[],'rounds':[]}; first=None; round_no=0
    costs={96:9,97:13,98:20,103:12,71:21,73:18,74:37,137:34,72:8,70:10,69:6}
    try:
        while bc.game_clock(s)-start<max_seconds:
            scene=reader.scene(); snap=reader.snapshot()
            if first and scene!=510:
                result=reader.sequence_result(); rep.update(ending='victory' if result==1 else 'defeat' if result==-1 else 'fled' if result==999 else 'unknown',sequence_result=result,return_scene=scene);break
            if snap.get('active'):
                if first is None: first=snap;rep.update(initial=snap,formation=snap['formation'],result_before=snap['sequence_result'])
                rep['last']=snap
            m=tp.menu(reader) if snap.get('active') else {'phase':'none'}
            if m['phase']=='party':
                bc.game_wait(s,.2)
                if tp.menu(reader)['phase']!='party':continue
                round_no+=1;rep['rounds'].append(snap)
                if plan==['flee']:
                    reader.g.halt()
                    try: selected=struct.unpack('<i',reader.g.read(reader._ptr('gBattleMenuWork')+0x3c,4))[0]
                    finally: reader.g.resume()
                    if selected==0:tp.tap(s,'RIGHT',.3)
                    elif selected==2:tp.tap(s,'LEFT',.3)
                    s.frame(out/f'flee-{round_no}.png');rep['commands'].append({'round':round_no,'previous_selection':selected,'command':'flee'});tp.tap(s,'A',.8)
                else:tp.tap(s,'A',.45)
            elif m['phase']=='member':
                bc.game_wait(s,.15);m=tp.menu(reader)
                if m['phase']!='member':continue
                actor=m['actor'];member=next(p for p in snap['party'] if p['unit']==actor);request='attack'; available=[]
                if actor in (2,3):
                    tp.tap(s,'RIGHT');tp.tap(s,'A',.65);submenu=tp.menu(reader)
                    assert submenu['phase']=='submenu' and submenu['actor']==actor,submenu
                    available=submenu['abilities'];available=available[:available.index(0)] if 0 in available else available
                    tp.tap(s,'B',.5);assert tp.menu(reader)['phase']=='member',tp.menu(reader)
                    # Returning from the list leaves the Psynergy icon selected; reset to Attack.
                    tp.tap(s,'LEFT',.3)
                    if actor==3 and any(p['hp']>0 and p['hp']<p['hp_max']*.8 for p in snap['party']):
                        choices=(98,97,96,137) if any(p['hp']==0 for p in snap['party']) is False else (137,98,97,96)
                    elif actor==2: choices=(103,74,71,73,72,70,69) if round_no%4==1 else (74,71,73,72,70,69)
                    else: choices=(137,)
                    choice=next((v for v in choices if v in available and costs[v]<=member['pp']),None)
                    if choice is not None:request=f'psy:{available.index(choice)}'
                idx=len(rep['commands']);r=tp.select(s,reader,request,out,idx);r.update(round=round_no,available=available,before=snap);rep['commands'].append(r)
            elif m['phase']=='none':tp.tap(s,'A',.3)
            elif m['phase']=='initializing':bc.game_wait(s,.15)
            else:raise RuntimeError(m)
        else:rep.update(ending='timeout',sequence_result=reader.sequence_result())
    except (RuntimeError,AssertionError,ValueError) as e:rep.update(ending='command_error',error=repr(e),sequence_result=reader.sequence_result())
    rep['game_seconds']=bc.game_clock(s)-start;s.frame(out/'tactical-end.png');return rep

p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('kit',type=Path);p.add_argument('seed',type=Path);p.add_argument('--escape',action='store_true');p.add_argument('--attack',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
sc=json.loads(Path(__file__).with_name('baseline-scenario.json').read_text());sc['name']='R647 representative diagnostic royal sentinel'+(' escape/rematch' if a.escape else '')
entry=copy.deepcopy(sc['steps'][4:13]); flags=copy.deepcopy(sc['steps'][1]['expect']['flags']); f2=sc['start']['scene'];sc['steps'][13]['fight']['max_seconds']=1000
if a.escape:
    flee=[{'fight':{'ending':'fled','max_seconds':300,'settle':5,'plan':['flee']}},{'expect':{'scene':f2,'flags':flags}},{'shot':'escaped'}]
    for step in entry:
        for k in ('shot','battle_checkpoint'):
            if k in step: step[k]+='-rematch'
    sc['steps'][13:13]=flee+entry
(a.out/'scenario.json').write_text(json.dumps(sc,indent=2)+'\n')
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',a.out,a.seed,'headless',host=str(a.kit/'mgba-headless/mgba_host'))
if a.attack:ok=r.go()
else:
    with patch.object(bc,'fight',tactical):ok=r.go()
print(ok,r.rep.get('error'),r.rep.get('last_completed'),flush=True);raise SystemExit(not ok)

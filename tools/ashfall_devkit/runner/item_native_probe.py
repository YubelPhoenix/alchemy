#!/usr/bin/env python3
"""Earned Sleep Bomb cartridge -> diagnostic battle, ordinary inputs only.
No inventory injection or live memory writes. The copied claim save seeds a
field position and roster; this is not a continuous natural route.
"""
import argparse,json,struct,hashlib
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader
from battle_readback import read_battle_snapshot
from tactical_probe import menu,actions,tap,select
from lighting_clock_trace import TAG,phase,elapsed
from status_application import review as status_review,FIELDS
import save_patch as sp
from item_consumption import review as item_review

ITEM=0xe3

def inventory(raw):
    return list(struct.unpack('<15H',raw))

def item_choice(entries,slots,bag,item=ITEM):
    """Pin a visible item's identity to its actual native inventory place."""
    choices=[]
    for row,entry in enumerate(entries[:15]):
        if entry==0:break
        slot=slots[row]
        if not 0<=slot<15 or bag[slot]!=entry:
            raise ValueError('native item-list/slot mismatch')
        if entry&0x1ff==item:choices.append((row,slot))
    if len(choices)!=1:raise ValueError('expected one matching visible item')
    return choices[0]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--delay',type=int,default=0);p.add_argument('--warmup',type=int,choices=(0,1,2),default=0);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    sav=sp.Sav(a.base.read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF;u=sb+0x2c0
    assert sum((v>>11)+1 for v in inventory(bytes(b[u+0xd8:u+0xf6])) if v&0x1ff==ITEM)==1
    struct.pack_into('<I',b,sb+8,TAG|71200);b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,255,255,255,255])
    for i in range(4):sp.flag_put(b,i,1)
    sav.store(0,b);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
    sc=json.loads((Path(__file__).parent/'scenarios/pass457/blackmere-first-visit-theft.json').read_text());sc['name']=f'r472-earned-sleep-bomb-warmup-{a.warmup}-delay-{a.delay}';sc['steps']=[];sc['start']['flags']+=['0x3','0x873'];sc['start']['clear']+=['0x160','0x161','0x162','0x163','0x15f']
    r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rep['warmup']=a.warmup;rep['claimed_cartridge_sha256']=hashlib.sha256(a.base.read_bytes()).hexdigest();rows=[]
    try:
        r.make_save();r.start_session(r.save);r.boot();reader=BattleReader(r.g,r.sym)
        assert r.flag(0xbb8)==1 and r.item_count(ITEM)==1
        for i in range(120):
            if reader.scene()==510:break
            assert reader.scene()==r.scene_id('SceneId_WorldMap');r.s.press('DOWN' if i%2==0 else 'UP',hold=.45,wait=.10)
        assert reader.scene()==510
        def observe(label):
            live=read_battle_snapshot(r.g,r.sym);m=menu(reader);addr=r.sym['gSaveBlock'];enemy=reader._ptr('gEnemyUnits')
            statuses={str(e['unit']):r.g.read(enemy+(e['unit']-0x80)*0x14c+0x13c,1)[0] for e in live.get('enemies',[])}
            row=dict(slots=inventory(r.g.read(addr+0x2c0+0xd8,30)),label=label,frame=r.s.frames,menu=m['phase'],actor=m['actor'],sleep=statuses,bomb=r.item_count(ITEM),battle=live,actions=actions(reader),seed=int.from_bytes(r.g.read(r.sym['gBattleRandomSeed'],4),'little'),phase=phase(int.from_bytes(r.g.read(addr+8,4),'little')));rows.append(row);return row
        for i in range(600):
            if menu(reader)['phase']=='party':break
            tap(r.s,'A',.15)
        else:raise AssertionError('party menu not reached')
        for n in range(a.warmup):
            tap(r.s,'A',.5)
            for i in range(4):
                assert menu(reader)['actor']==i,menu(reader)
                select(r.s,reader,'attack' if i==0 else 'defend',a.out,n*4+i)
            for i in range(3600):
                assert reader.scene()==510
                q=observe('warmup')
                if q['menu']=='party' and i>10:break
                if i%12==0:r.s.press('A',wait=0,hold=1/60)
                else:r.s.run(1)
            else:raise AssertionError('warmup next menu not reached')
            assert q['bomb']==1 and q['battle']['enemies'][0]['hp']>0
        r.s.run(a.delay);start=observe('party');r.shot('party');assert start['bomb']==1 and start['battle']['party'][0]['unit']==0
        tap(r.s,'A',.5);assert menu(reader)['actor']==0
        tap(r.s,'LEFT');tap(r.s,'LEFT');r.shot('item-icon');tap(r.s,'A',.65)
        assert menu(reader)['phase']=='submenu' and menu(reader)['actor']==0,menu(reader)
        ptr=reader._ptr('gBattleMenuWork');raw=r.g.read(ptr,0x104);bag=inventory(r.g.read(r.sym['gSaveBlock']+0x2c0+0xd8,30));row,slot=item_choice(struct.unpack_from('<33H',raw,0x96),raw[0x74:0x96],bag)
        for _ in range(row):tap(r.s,'DOWN',.15)
        r.shot('item-list');tap(r.s,'A',.5);r.shot('target')
        for _ in range(5):
            q=observe('confirm');found=[x for x in q['actions'] if x['unit']==0 and x['kind']==2 and x['parameter']==slot]
            if found:break
            assert q['actor']==0,q;tap(r.s,'A',.35)
        else:raise AssertionError('item not queued')
        assert len(found)==1 and found[0]['target']&0xff in [e['unit'] for e in start['battle']['enemies']],found
        rep['queued']=found[0];rep['inventory_slot']=slot;r.shot('queued')
        for i in range(3):
            m=menu(reader);assert m['phase']=='member' and m['actor']!=0,m
            select(r.s,reader,'defend',a.out,i)
        for i in range(3600):
            assert reader.scene()==510,'battle ended before next menu'
            q=observe('playback')
            if i%12==0 or len(rows)>1 and (q['sleep'],q['bomb'])!=(rows[-2]['sleep'],rows[-2]['bomb']):r.shot(f'playback-{i:04}')
            if q['menu']=='party' and i>10:break
            if i%12==0:r.s.press('A',wait=0,hold=1/60)
            else:r.s.run(1)
        else:raise AssertionError('next turn not reached')
        r.shot('end');rep['before']=start;rep['after']=q;assert q['bomb']==0
        changes=[dict(frame=y['frame'],before=x['sleep'],after=y['sleep'],bomb=y['bomb']) for x,y in zip(rows,rows[1:]) if x['sleep']!=y['sleep']]
        rep['sleep_changes']=changes;rep['clock_ticks']=elapsed(start['phase'],q['phase']);rep['frames']=q['frame']-start['frame']
        landed=[v for c in changes for k,v in c['after'].items() if v>c['before'].get(k,0)]
        model=status_review(dict(schema=1,mode='resolved_successful_status',effect='SLEEP',state={k:0 for k in FIELDS}));rep['successful_mutation_model']=model
        assert all(v==model['after']['sleep'] for v in landed),landed
        spends=[(x,y) for x,y in zip(rows,rows[1:]) if x['bomb']!=y['bomb']]
        assert len(spends)==1 and spends[0][0]['bomb']==1 and spends[0][1]['bomb']==0
        pre,post=spends[0];assert post['frame']==pre['frame']+1
        contract=dict(schema=1,mode='executed_consumed_item',unit=0,slot=slot,inventory=pre['slots'],actions=pre['actions'])
        consumption=item_review(contract);assert consumption['inventory_after']==post['slots'] and consumption['actions_after']==post['actions'],(consumption,post)
        (a.out/'item-contract.json').write_text(json.dumps(contract,indent=2));rep['consumption_model']=consumption
        rep['spend_boundary']=dict(before_frame=pre['frame'],after_frame=post['frame'],before_slots=pre['slots'],after_slots=post['slots'],after_actions=post['actions'])
        rep['landed']=bool(landed);rep['claim_flag']=r.flag(0xbb8);assert rep['claim_flag']==1;rep['ok']=True
    except Exception as e:
        import traceback
        rep['error']=repr(e);rep['traceback']=traceback.format_exc()
    finally:
        if r.s:r.s.stop()
        rep['status']='passed' if rep['ok'] else 'failed';r.write_report();(a.out/'trace.json').write_text(json.dumps(rows,indent=2))
    print(json.dumps({k:rep.get(k) for k in ('ok','error','queued','landed','sleep_changes','frames','clock_ticks')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())

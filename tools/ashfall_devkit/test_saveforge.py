"""Synthetic flash records only; no player save or ROM required."""
import struct
import pytest
import saveforge as sf
from tools.ashfall_devkit.runner import save_patch as sp


def buffer(coins=123, time=4321, flags=(), item=0x8201):
    b=bytearray(2*sp.PAY)
    for off in (0x10,sf.SB+4,sf.SECOND_TIME): struct.pack_into('<I',b,off,time)
    for off in (0x14,sf.SB+0x10): struct.pack_into('<I',b,off,coins)
    struct.pack_into('<I',b,sf.SB,0x7b04)
    struct.pack_into('<H',b,0x26,0x7b04)
    struct.pack_into('<H',b,sf.UNIT_BASE+sf.INVENTORY,item)
    for f in flags: sp.flag_put(b,f,1)
    struct.pack_into('<I',b,0x2c,sf.checksum(b))
    return b


def flash(b, copies=()):
    d=bytearray(b'\xff'*(16*sp.SECTOR))
    for i,rec,counter,pay in [(0,0,1,b[:sp.PAY]),(1,3,1,b[sp.PAY:]),*copies]:
        offset=i*sp.SECTOR
        d[offset:offset+sp.HDR]=struct.pack('<7sBHH4s',b'CAMELOT',rec,sum(pay[:sp.SUM_BYTES])&0xffff,counter,b'\0'*4)
        d[offset+sp.HDR:offset+sp.SECTOR]=pay
    return d


def state(b):
    return sf.inspect(flash(b))['files'][0]


def test_valid_pair():
    r=sf.inspect(flash(buffer())); assert not r['errors']; assert r['files'][0]['coins']==123


def test_tie_matches_native():
    d=flash(buffer(),[(2,0,1,buffer(coins=99)[:sp.PAY])]); assert sp.Sav(d).sector_of(0)==0
    assert sf.inspect(d)['files'][0]['sectors']==[0,1]


def test_higher_counter_wins():
    d=flash(buffer(),[(2,0,2,buffer(coins=99)[:sp.PAY])]); assert sf.inspect(d)['files'][0]['coins']==99


def test_corrupt_newest_falls_back():
    d=flash(buffer(),[(2,0,2,buffer(coins=99)[:sp.PAY])]); d[2*sp.SECTOR+sp.HDR+100]^=1
    r=sf.inspect(d); assert r['files'][0]['coins']==123 and r['warnings'] and not r['errors']


def test_zero_counter_not_selected():
    d=flash(buffer(),[(2,2,0,buffer()[:sp.PAY])]); assert sf.inspect(d)['warnings']
    with pytest.raises(KeyError): sp.Sav(d).sector_of(2)


def test_missing_second_record():
    d=flash(buffer()); d[sp.SECTOR:2*sp.SECTOR]=b'\xff'*sp.SECTOR
    assert 'incomplete record pair' in sf.inspect(d)['errors'][0]


def test_torn_write():
    d=flash(buffer(),[(2,0,2,buffer(time=9999)[:sp.PAY])]); assert any('play time mismatch' in e for e in sf.inspect(d)['errors'])


def test_inner_checksum_even_if_sector_valid():
    b=buffer(); sp.flag_put(b,123,1); assert any('summary checksum' in e for e in sf.inspect(flash(b))['errors'])


def test_coin_cap():
    assert any('coin count' in e for e in sf.inspect(flash(buffer(coins=1000000)))['errors'])


def test_stamp_disagreement():
    b=buffer(); b[0x26]^=1; assert any('build stamp' in e for e in sf.inspect(flash(b))['errors'])


def test_wrong_size():
    with pytest.raises(ValueError): sf.inspect(bytes(128*1024))


def test_preserve_flags_and_inventory():
    c={'preserve_flags':['FLAG_X'],'preserve_inventory':True,'preserve_coins':True,'require_flags':{'FLAG_Y':False}}
    assert not sf.persistence(state(buffer(flags=[15])),state(buffer(flags=[15])),c,{'FLAG_X':15,'FLAG_Y':16})
    assert len(sf.persistence(state(buffer(flags=[15])),state(buffer(coins=4,flags=[16],item=1)),c,{'FLAG_X':15,'FLAG_Y':16}))==4


def test_unknown_flag():
    with pytest.raises(ValueError): sf.persistence(state(buffer()),state(buffer()),{'preserve_flags':['FLAG_X']},{})


def test_flag_range():
    with pytest.raises(ValueError): sf.resolve('X',{'X':4096})


def test_restart_destination():
    a=buffer(); b=buffer(); b[sf.SB+0x1c6]=1
    assert sf.persistence(state(a),state(b),{'preserve_restart':True},{})==['restart destination changed']


def test_scope_empty():
    with pytest.raises(ValueError): sf.persistence(state(buffer()),state(buffer()),{},{})


def test_review_real_source(tmp_path):
    p=tmp_path/'a'; q=tmp_path/'b'; p.write_bytes(flash(buffer(flags=[0xbac]))); q.write_bytes(p.read_bytes())
    plan=dict(schema=1,name='test',before=str(p),after=str(q),slot=0,contract={'preserve_flags':['FLAG_SEPULCHER_PROOF'],'require_flags':{'FLAG_SEPULCHER_REWARDED':False},'preserve_inventory':True})
    r=sf.review(plan); assert r['status']=='static_pass' and len(r['inputs'])==9
    assert 'buffer' not in r['checks']['before']['files'][0]
    q.write_bytes(flash(buffer())); assert sf.review(plan)['status']=='failed'


def test_invalid_flag_does_not_wrap():
    b=buffer(); old=bytes(b)
    for n in (-1,4096,True):
        with pytest.raises(ValueError): sp.flag_put(b,n,1)
    assert bytes(b)==old


def test_store_is_atomic_if_half_missing():
    d=flash(buffer()); d[sp.SECTOR:2*sp.SECTOR]=b'\xff'*sp.SECTOR
    sav=sp.Sav(d)
    with pytest.raises(KeyError): sav.store(0,buffer(coins=444))
    assert sav.d==d


def test_invalid_store_size_and_slot():
    sav=sp.Sav(flash(buffer())); old=bytes(sav.d)
    with pytest.raises(ValueError): sav.store(0,b'')
    with pytest.raises(ValueError): sav.store(3,buffer())
    assert sav.d==old


def test_layout_change_rejected():
    sources={s:(sf.GAME/s).read_bytes() for s in sf.SOURCES}
    sf.check_layout(sources)
    sources['include/battle/battle_unit.h']=sources['include/battle/battle_unit.h'].replace(b'0x0d8',b'0x0d9')
    with pytest.raises(ValueError): sf.check_layout(sources)


def set_destination(b, scene, entrance, restart, restart_entrance):
    struct.pack_into('<hhhh', b, sf.SB+0x1c0, scene, entrance, restart, restart_entrance)
    struct.pack_into('<I', b, 0x2c, sf.checksum(b))
    return b


def migrated_buffer(stamp, scene, entrance, restart, restart_entrance):
    b = set_destination(buffer(flags=[0xbac]), scene, entrance, restart, restart_entrance)
    sp.stamp_diagnostic_buffer(b, stamp)
    return b


@pytest.fixture(scope='module')
def pinned_source():
    import subprocess
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=sf.ROOT,text=True).strip()
    return commit,sf.snapshot(commit,sf.ROOT)


def test_source_migration_current(pinned_source):
    _,old=pinned_source
    result=sf.migration_sources(old,old)
    assert result['errors']==[] and result['old_scenes']>300 and result['old_flags']>1000


def test_scene_insert_and_resource_change(pinned_source):
    _,old=pinned_source; new=dict(old)
    new['src/field/scenes.s']=old['src/field/scenes.s'].replace(b'\tscene FileScreen,',b'\tscene Extra, 0x370, 0x01, 1, 0x00\n\tscene FileScreen,')
    assert any('scene identity changed' in e for e in sf.migration_sources(old,new)['errors'])
    new['src/field/scenes.s']=old['src/field/scenes.s'].replace(b'scene FileScreen, 0x370',b'scene FileScreen, 0x371')
    result=sf.migration_sources(old,new)
    assert not result['errors'] and 'scene row resources changed: FileScreen' in result['warnings'][0]


def test_scene_append(pinned_source):
    _,old=pinned_source; new=dict(old)
    new['src/field/scenes.s']=old['src/field/scenes.s'].replace(b'\t.global SceneId_Count',b'\tscene Extra, 0x370, 0x01, 1, 0x00\n\t.global SceneId_Count')
    r=sf.migration_sources(old,new); assert not r['errors'] and r['new_scenes']==r['old_scenes']+1


def test_flag_reuse_and_move(pinned_source):
    _,old=pinned_source; new=dict(old); f=sf.named_flags(old['include/flags.h']); name,val=next(iter(f.items()))
    new['include/flags.h']+=f'\n#define FLAG_ROUND300_TEST {val}\n'.encode()
    assert any('aliases existing' in e for e in sf.migration_sources(old,new)['errors'])
    import re
    new['include/flags.h']=re.sub(rb'(^#define\s+'+name.encode()+rb'\s+)\(?\s*(0x[0-9a-fA-F]+|\d+)\b',lambda m:m[1]+str((val+1)%4096).encode(),old['include/flags.h'],flags=re.M)
    assert any('flag moved or removed' in e for e in sf.migration_sources(old,new)['errors'])


def test_nested_unit_layout_change(pinned_source):
    _,old=pinned_source; new=dict(old)
    new['include/battle/battle_unit.h']=old['include/battle/battle_unit.h'].replace(b'u16 inventory[15]',b'u16 test; u16 inventory[15]')
    assert any('battle_unit.h' in e for e in sf.migration_sources(old,new)['errors'])


@pytest.mark.parametrize('scene,stamp,fallback,expected', [(4,0x7b04,False,4),(4,0x7b05,True,9),(0,0x7b04,True,9),(1,0x7b04,True,9),(-1,0x7b04,True,9),(9999,0x7b04,True,9)])
def test_resume_fallback(pinned_source,scene,stamp,fallback,expected):
    _,src=pinned_source
    f=state(set_destination(buffer(),scene,2,9,3))
    result=sf.resume_destination(f,sf.scene_rows(src['src/field/scenes.s']),stamp)
    assert result['scene']==expected and result['restart_fallback']==fallback
    assert result['entrance']==(3 if fallback else 2)


def test_invalid_restart_refused(pinned_source):
    _,src=pinned_source
    with pytest.raises(ValueError,match='invalid predicted'):
        sf.resume_destination(state(set_destination(buffer(),4,1,-1,1)),sf.scene_rows(src['src/field/scenes.s']),0x7b05)


def test_pinned_migration_review(tmp_path,pinned_source):
    commit,_=pinned_source; a=tmp_path/'a'; b=tmp_path/'b'
    a.write_bytes(flash(migrated_buffer(0x7b04,4,2,9,3)))
    b.write_bytes(flash(migrated_buffer(0x7b05,9,3,9,3)))
    p=dict(schema=2,name='migration',before=str(a),after=str(b),slot=0,contract={'preserve_flags':['FLAG_SEPULCHER_PROOF'],'preserve_inventory':True,'preserve_coins':True},migration=dict(old_commit=commit,new_commit=commit,target_stamp=0x7b05,save_at_resume=True))
    r=sf.review(p); assert r['status']=='static_pass' and r['native_status']=='unverified'
    assert r['migration']['predicted_continue']['scene']==9
    b.write_bytes(a.read_bytes()); assert sf.review(p)['status']=='failed'
    p['migration']['old_commit']=commit[:10]
    with pytest.raises(ValueError,match='full commit'): sf.review(p)


def set_counter(image,i,counter):
    struct.pack_into('<H',image,i*sp.SECTOR+10,counter)
    return image


def test_native_receipt_fresh_and_blank():
    a=flash(buffer()); b=set_counter(set_counter(flash(buffer()),0,2),1,2)
    r=sp.native_write_receipt(a,b); assert [v['after'][1] for v in r['records']]==[2,2]
    assert sp.native_write_receipt(b'\xff'*(16*sp.SECTOR),a)['records'][0]['before'] is None


@pytest.mark.parametrize('counters',[(1,1),(2,1),(1,2),(3,2)])
def test_native_receipt_rejects_stale_partial_or_unexpected_write(counters):
    a=flash(buffer()); b=set_counter(set_counter(flash(buffer()),0,counters[0]),1,counters[1])
    with pytest.raises(ValueError,match='did not advance'): sp.native_write_receipt(a,b)


def test_native_receipt_counter_wrap_and_corruption():
    a=set_counter(set_counter(flash(buffer()),0,65000),1,65000); b=flash(buffer())
    assert sp.native_write_receipt(a,b)['records'][1]['after'][1]==1
    b[sp.SECTOR+sp.HDR+30]^=1
    with pytest.raises(ValueError,match='did not advance'): sp.native_write_receipt(a,b)


def reward_buffer(coins, bombs, flags=()):
    b=buffer(coins=coins, flags=flags, item=0)
    if bombs:
        struct.pack_into('<H', b, sf.UNIT_BASE+sf.INVENTORY, 0xe2 | ((bombs-1)<<11))
    struct.pack_into('<I', b, 0x2c, sf.checksum(b))
    return b


def test_exact_reward_delta_source_review(tmp_path):
    p,q=tmp_path/'before',tmp_path/'after'
    p.write_bytes(flash(reward_buffer(72,0)))
    q.write_bytes(flash(reward_buffer(112,3,[0xbac])))
    contract={'before_flags':{'FLAG_SEPULCHER_PROOF':False},'require_flags':{'FLAG_SEPULCHER_PROOF':True},'coin_delta':40,'item_deltas':{'ITEM_SMOKE_BOMB':3},'require_items':{'ITEM_SMOKE_BOMB':3}}
    plan=dict(schema=1,name='synthetic reward',before=str(p),after=str(q),slot=0,contract=contract)
    assert sf.review(plan)['status']=='static_pass'
    q.write_bytes(flash(reward_buffer(152,6,[0xbac])))
    assert len(sf.review(plan)['errors'])==3
    q.write_bytes(flash(reward_buffer(112,3)))
    assert sf.review(plan)['errors']==['flag state differs: FLAG_SEPULCHER_PROOF']


def test_item_counts_across_units_and_equipped_bits():
    b=reward_buffer(10,3); struct.pack_into('<H',b,sf.UNIT_BASE+sf.UNIT_SIZE+sf.INVENTORY,0xe2|0x600|0x800)
    assert sf.item_count(b,0xe2)==5


@pytest.mark.parametrize('bad',[{'coin_delta':True},{'item_deltas':{'ITEM_WRONG':1}},{'require_items':{'ITEM_SMOKE_BOMB':-1}},{'before_flags':{'FLAG_X':1}},{'item_deltas':{}}])
def test_invalid_reward_contract(bad):
    a=state(reward_buffer(10,1))
    with pytest.raises(ValueError): sf.persistence(a,a,bad,{'FLAG_X':1},{'ITEM_SMOKE_BOMB':0xe2})


def test_exact_trade_delta():
    a=state(reward_buffer(112,3)); b=state(reward_buffer(142,1))
    assert not sf.persistence(a,b,{'coin_delta':30,'item_deltas':{'ITEM_SMOKE_BOMB':-2}}, {}, {'ITEM_SMOKE_BOMB':0xe2})

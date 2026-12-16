import json
import pytest
from PIL import Image
from paired_checkpoint_review import review, digest


def fixture(tmp):
    p=dict(schema=1,scope='isolated',rom_sha256='1'*64,elf_sha256='2'*64,checkpoints=['entry','victory'],receipt_count=2,formation=400,ending='victory',sequence_result=3,return_scene=312,state_checks={'victory':{'coins':72}},report_sha256=[])
    dirs=[]
    for i in range(2):
        d=tmp/str(i);d.mkdir();dirs.append(d)
        steps=[]
        for name,frame,coins in [('entry',10,0),('victory',20,72)]:
            f=d/(name+'.png'); Image.new('RGB',(240,160),(coins,0,0)).save(f)
            steps.append(dict(name=name,frame=frame,ok=True,state=dict(scene=312,coins=coins),frame_sha256=digest(f.read_bytes())))
        r=dict(ok=True,scope=p['scope'],rom_sha256=p['rom_sha256'],elf_sha256=p['elf_sha256'],steps=steps,timeline=[[11,1],[12,0]],receipts=[dict(i=0,step={'battle_checkpoint':'entry'},battle=dict(active=True,formation=400)),dict(i=1,step={'fight':{}},battle=dict(formation=400,ending='victory',sequence_result=3,return_scene=312,seconds=1+i,game_seconds=1))])
        (d/'review.json').write_text(json.dumps(r));p['report_sha256'].append(digest((d/'review.json').read_bytes()))
    return p,dirs


def alter(p,d,fn):
    f=d/'review.json'; r=json.loads(f.read_text());fn(r);f.write_text(json.dumps(r));p['report_sha256'][1]=digest(f.read_bytes())


def test_match(tmp_path):
    p,d=fixture(tmp_path);r=review(p,*d);assert r['status']=='static_pass' and r['native_status']=='unverified' and r['receipts']==2


@pytest.mark.parametrize('mutation,reason',[
    (lambda r:r['steps'].pop(),'missing, reordered'),
    (lambda r:r['steps'][1]['state'].update(coins=0),'pinned state'),
    (lambda r:r['timeline'].append([13,1]),'did not release'),
    (lambda r:r['timeline'][0].__setitem__(1,4),'evidence differs'),
    (lambda r:r['receipts'][1]['battle'].update(formation=401),'battle outcome'),
    (lambda r:r['receipts'][0]['battle'].update(active=False),'wrong battle entry'),
    (lambda r:r['receipts'][1]['battle'].update(game_seconds=2),'evidence differs'),
    (lambda r:r['receipts'].pop(),'missing or reordered step'),
    (lambda r:r.update(rom_sha256='3'*64),'build identity'),
    (lambda r:r.update(ok=False),'did not pass')])
def test_negative(tmp_path,mutation,reason):
    p,d=fixture(tmp_path);alter(p,d[1],mutation)
    with pytest.raises(ValueError,match=reason):review(p,*d)


def test_image_corruption(tmp_path):
    p,d=fixture(tmp_path);(d[1]/'entry.png').write_bytes(b'wrong')
    with pytest.raises(ValueError,match='screenshot fingerprint'):review(p,*d)


def test_report_corruption(tmp_path):
    p,d=fixture(tmp_path);(d[1]/'review.json').write_text('{}')
    with pytest.raises(ValueError,match='report fingerprint'):review(p,*d)


def test_native_dimensions(tmp_path):
    p,d=fixture(tmp_path);f=d[1]/'entry.png';Image.new('RGB',(12,12)).save(f)
    alter(p,d[1],lambda r:r['steps'][0].update(frame_sha256=digest(f.read_bytes())))
    with pytest.raises(ValueError,match='native 240x160'):review(p,*d)


def test_distinct_sessions(tmp_path):
    p,d=fixture(tmp_path)
    with pytest.raises(ValueError,match='distinct'):review(p,d[0],d[0])


def multi_fixture(tmp):
    p,dirs=fixture(tmp)
    p['schema']=2
    victory={k:p.pop(k) for k in ('formation','ending','sequence_result','return_scene')}
    p['battles']=[dict(victory,checkpoint='loss',ending='defeat',sequence_result=-1),dict(victory,checkpoint='retry')]
    p['receipt_count']=4
    for i,d in enumerate(dirs):
        r=json.loads((d/'review.json').read_text()); v=r['receipts'][1]['battle']
        r['receipts']=[dict(i=0,step={'battle_checkpoint':'loss'},battle=dict(active=True,formation=400)),dict(i=1,step={'fight':{}},battle=dict(v,ending='defeat',sequence_result=-1)),dict(i=2,step={'battle_checkpoint':'retry'},battle=dict(active=True,formation=400)),dict(i=3,step={'fight':{}},battle=v)]
        (d/'review.json').write_text(json.dumps(r));p['report_sha256'][i]=digest((d/'review.json').read_bytes())
    return p,dirs


def test_ordered_defeat_retry(tmp_path):
    p,d=multi_fixture(tmp_path);r=review(p,*d)
    assert [b['ending'] for b in r['battle']]==['defeat','victory']


@pytest.mark.parametrize('mutation,reason',[
    (lambda r:r['receipts'][0]['step'].update(battle_checkpoint='retry'),'wrong ordered battle checkpoint'),
    (lambda r:r['receipts'][0]['step'].update(fight={}),'combined battle entry and outcome'),
    (lambda r:r['receipts'][1]['battle'].update(ending='victory',sequence_result=3),'battle outcome mismatch'),
    (lambda r:r['receipts'][2]['step'].update(battle_checkpoint='loss'),'wrong ordered battle checkpoint'),
    (lambda r:r['receipts'][2].update(step={'wait':1}),'outcome without matching entry'),
    (lambda r:r['receipts'][1].update(step={'wait':1}),'nested battle entry')])
def test_ordered_battle_rejects_bad_sequences(tmp_path,mutation,reason):
    p,d=multi_fixture(tmp_path);alter(p,d[1],mutation)
    with pytest.raises(ValueError,match=reason):review(p,*d)


def test_inconsistent_plan_rejected(tmp_path):
    p,d=multi_fixture(tmp_path);p['battles'][0]['sequence_result']=3
    with pytest.raises(ValueError,match='inconsistent ordered battle outcome'):review(p,*d)

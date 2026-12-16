import json
from pathlib import Path
import pytest
from PIL import Image
import native_boot as boot
import forge_review as review
from runner.visual_pixels import pixel_hash


@pytest.fixture
def contract(tmp_path, monkeypatch):
    root = tmp_path/'root'; root.mkdir()
    source={'commit':'a'*40,'tree':'b'*40,'games_tree':'c'*40}
    monkeypatch.setattr(boot.receipt,'identity',lambda root:dict(source))
    files={}
    for key in boot.KEYS:
        f=tmp_path/key; f.write_text(key)
        files[key]={'path':str(f),'sha256':boot.receipt.digest(f)}
    monkeypatch.setattr(boot.receipt,'verify',lambda **kw: {'status':'paired','source':source,'sha256':{k:boot.receipt.digest(kw[k]) for k in boot.KEYS-{'host'}}})
    data={'schema':1,'games_tree':source['games_tree'],'files':files,'frames':[{'frame':120,'sha256':pixel_hash(Image.new('RGB',(240,160),'red'))},{'frame':300,'sha256':pixel_hash(Image.new('RGB',(240,160),'red'))}]}
    p=tmp_path/'plan.json'; p.write_text(json.dumps(data))
    return p,data,root,tmp_path/'out'


class FakeSession:
    def __init__(self,rom,work,host): self.frames=0; self.timeline=[]
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def run(self,n): self.frames+=n; return self.frames
    def frame(self,path): Image.new('RGB',(240,160),'red').save(path)


def test_two_boot_sessions(contract):
    p,d,r,o=contract
    result=boot.run(p,o,r,FakeSession)
    assert result['status']=='static_pass' and len(result['frames'])==4
    assert result['native_status']=='unverified' and result['save_acceptance']=='not_evaluated'
    assert review.state({'report':result,'exit_code':0},'native_boot')=='static_pass'


def test_wrong_frame_fails(contract):
    p,d,r,o=contract; d['frames'][0]['sha256']='0'*64; p.write_text(json.dumps(d))
    result=boot.run(p,o,r,FakeSession)
    assert result['status']=='failed' and sum(row['match'] for row in result['frames'])==2
    assert review.state({'report':result,'exit_code':1},'native_boot')=='failed'


@pytest.mark.parametrize('bad',['rom','host','games_tree','frames','schema','duplicate'])
def test_invalid_inputs(contract,bad):
    p,d,r,o=contract
    if bad in ('rom','host'): Path(d['files'][bad]['path']).write_text('changed')
    elif bad=='games_tree': d['games_tree']='0'*40
    elif bad=='frames': d['frames'].reverse()
    elif bad=='schema': d['schema']=True
    elif bad=='duplicate': d['files']['elf']=dict(d['files']['rom'])
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError): boot.run(p,o,r,FakeSession)
    assert not o.exists()


def test_source_mutation_rejected(contract):
    p,d,r,o=contract
    class Mutator(FakeSession):
        def frame(self,path):
            super().frame(path); Path(d['files']['host']['path']).write_text('changed')
    with pytest.raises(ValueError,match='changed during boot'): boot.run(p,o,r,Mutator)


def test_malformed_receipt():
    assert review.state({'exit_code':0,'report':{'status':'static_pass','boot_status':'passed'}},'native_boot')=='unverified'

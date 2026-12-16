import json
from pathlib import Path
import pytest
import integrate
import mapfab
from detached_registration import validate_batch, review


def fixture(tmp_path):
    p=tmp_path/'test.json'
    p.write_text(json.dumps({'id':'test_map','label':'TestMap','library':'gaol','size':[8,8],'sections':[{'name':'floor','ops':[{'op':'fill','terrain':'void'}]}]}))
    return p


def test_empty_batch():
    with pytest.raises(ValueError,match='empty'): validate_batch([])


def test_duplicate_batch(tmp_path):
    p=fixture(tmp_path)
    with pytest.raises(ValueError,match='duplicate id'): validate_batch([p,p])


def test_duplicate_label(tmp_path):
    p=fixture(tmp_path); s=json.loads(p.read_text());s['id']='other_map';q=tmp_path/'other.json';q.write_text(json.dumps(s))
    with pytest.raises(ValueError,match='duplicate label'): validate_batch([p,q])


def test_existing_output_refused(tmp_path):
    with pytest.raises(ValueError,match='new external output'): review([],tmp_path/'editor',tmp_path,tmp_path/'compiler')


def test_detached_stage_rejects_scenes(tmp_path):
    with pytest.raises(mapfab.FabError,match='map-only'): integrate.stage_maps(integrate.Stage(),{'maps':[],'scenes':{}},tmp_path,detached_map_review=True)


def test_install_guard_remains(tmp_path):
    p=fixture(tmp_path);s=json.loads(p.read_text());s['generator']={'architecture':True};p.write_text(json.dumps(s))
    with pytest.raises(mapfab.FabError,match='runtime integration review'): integrate.stage_maps(integrate.Stage(),{'maps':[p.name]},tmp_path)

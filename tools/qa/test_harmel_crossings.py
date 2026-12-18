"""Harmel route and collision regressions. Static terrain and mocked runner only."""
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from round_source_scope import ROOT

RUNNER = ROOT/'tools/ashfall_devkit/runner'
sys.path[:0] = [str(RUNNER),str(ROOT/'tools/ashfall_devkit/map_factory')]
import ashfall_runner
import mapfab
import pathing

SCENARIOS = RUNNER/'scenarios'
REPLAY = SCENARIOS/'maze-circuits-with-encounters.json'


def test_routes_and_floors():
    _, sim = pathing._modules()
    cases = [
        ('Field_EditorExportTrial','sEditorTrialEntrances',89,
         {(4,6):3,(5,6):3,(6,14):1,(32,5):2}),
        ('Field_HarmelChapel','sHarmelChapelEntrances',176,
         {(7,24):1,(8,24):1}),
    ]
    for label,table,count,exits in cases:
        m = pathing.load(label)
        entrances = sim.parse_entrances(ROOT,'games/tbs/src/scene/editor_exporttrial_tables.h',table)
        assert len(entrances)==(3 if count==89 else 2)
        for entry in entrances:
            start=m.actor_cell(*entry['pixel'])
            reached,_=sim.reach(m,[start])
            assert len(reached)==count
            assert {(x,z):m.cell(x,z)['behavior'] for x,z in reached
                    if m.cell(x,z)['behavior']}==exits
            interior,_=sim.reach(m,[start],dynamic_blocked=exits)
            assert interior==reached-set(exits)
        for x,z in interior:
            for heading in (2,6,10,14):
                end=sim.walk(m,16*x+8,16*z+8,heading,24)['final']
                assert m.actor_cell(*end) in reached,(label,x,z,heading,end)
    ext=pathing.load('Field_EditorExportTrial')
    for x,h,goal in [(72,0,104),(104,8,72)]:
        assert sim.walk(ext,x,120,h,32)['final']==(goal,120)
    for x,h,goal in [(376,0,520),(520,8,376)]:
        assert sim.walk(ext,x,136,h,144)['final']==(goal,136)
    art=mapfab.Source.get('map_editor_exporttrial')
    for x,y,sx,sy in [(29,7,31,6),(30,7,32,7),(29,8,27,8),(30,8,28,8),(31,9,30,9)]:
        assert art.cell(0,x,y)==art.cell(0,sx,sy)
        assert art.cell(0,x,y)[1:]==(0,0)


def test_maze_replay_preserves_route():
    reference=json.loads((SCENARIOS/'pass450/maze-circuits-bypass.json').read_text())
    candidate=json.loads(REPLAY.read_text())
    assert candidate['start']==reference['start']
    start=candidate['start']['xz']
    for step in candidate['steps']:
        if 'walk_to' not in step:
            continue
        assert step.pop('max_random_battles')==2
        assert step.pop('expect_scene')=='SceneId_UmbralMaze'
        points,_=pathing.route(step['map'],start,step['walk_to'],avoid_behaviors=step['avoid_behaviors'])
        assert points[-1]==tuple(step['walk_to'])
        start=step['walk_to']
    assert candidate['steps']==reference['steps']


def test_bypass_rejects_harmel_and_defeat():
    src=(ROOT/'games/tbs/src/field/scenes.s').read_text()
    scenes=re.findall(r'^\s*scene\s+([^,]*),',src,re.M)
    maze=scenes.index('UmbralMaze')
    harmel=scenes.index('EditorExportTrial')
    assert (maze,harmel)==(203,209)
    assert 'SEQUENCE_BATTLE = 0x1fe' in (ROOT/'games/tbs/include/scene_tables.h').read_text()
    step=json.loads(REPLAY.read_text())['steps'][18]
    assert step['walk_to']==[552,104]
    for interruption,ending,resume,success in [(510,'victory',maze,True),(510,'defeat',maze,False),
                                                (510,'victory',harmel,False),(harmel,None,harmel,False)]:
        run=Mock()
        run.rep={'steps':[]}
        run.trace=[]
        run.scene_id.return_value=maze
        run.snap.side_effect=[dict(scene=maze,x=360,z=104),dict(scene=resume,x=440,z=104)]
        run.walk.side_effect=[dict(scene=interruption,x=440,z=104),dict(scene=maze,x=552,z=104)]
        with TemporaryDirectory() as out, patch('battle_controller.BattleReader') as reader, \
                patch('battle_controller.fight',return_value={'ending':ending}) as fight:
            run.out=Path(out)
            reader.return_value.snapshot.return_value={'active':True}
            try:
                ashfall_runner.Run.step(run,18,step)
            except ashfall_runner.Fail as exc:
                assert not success and ('wanted victory' in str(exc) or 'ended in scene 209' in str(exc))
            else:
                assert success and run.rep['steps'][-1]['ok']
            assert fight.call_count==int(interruption==510)
            assert run.walk.call_count==1+int(success)

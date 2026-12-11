"""Release-state tile strips, path access and original witness cues (host model)."""
import re, json, sys, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools')]
import core,sim
from dark_story_rewrite import decode_msgstr,validate

def test_cell_released_only_by_ward_release():
    m=core.Map(ROOT,'Field_EditorGaolWard');orig=list(m.cells)
    code=(ROOT/'games/tbs/src/scene/gaol_strips.inc').read_text()
    def apply(name):
        block=code.split('static const struct GaolStrip '+name+'[] = {')[1].split('};')[0]
        for x,y,w,dx,dy in (map(int,r) for r in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',block)):
            if x>=0: m.cells[dy*128+dx:dy*128+dx+w]=m.cells[y*128+x:y*128+x+w]
    for side in ['sWardWest','sWardEast']:
        m.cells[:]=orig;apply(side)
        seen,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
        assert (21,6) not in seen and (13,1) not in seen
        apply('sWardRelease');apply('sWardBoth')
        seen,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
        assert {(21,7),(22,7),(21,6),(23,6),(13,1)}<=seen
        assert (22,6) not in seen
        for x in (21,22): assert m.cell(x,7)['behavior']==0
        for x in (19,20,23,24,25): assert m.cell(x,7)['behavior']==255
        # Reload applies the same two strips, idempotently.
        once=list(m.cells);apply('sWardRelease');apply('sWardBoth');assert once==m.cells
    scene=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
    ward=scene.split('static const struct Trigger wardTriggers[]={')[1].split('/* Blackmere:')[0]
    for a,b in [('MSGNO(MsgWeyardGaolWardFreed)','EVENT(WardWitness)'),('MSGNO(MsgWeyardGaolWardFreedMind)','EVENT(WardThought)')]:
        assert ward.index(a)<ward.index(b)
    assert 'if(GameFlag_Get(FLAG_GAOL_WARD_RELEASED)){Apply(sWardRelease);Apply(sWardBoth);}' in scene

def test_dialogue_registration_and_enemy_weaknesses():
    text=(ROOT/'games/tbs/text/en.po').read_text();j=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    ids=list(map(int,re.findall(r'^msgid "(\d+)"$',text,re.M)));assert len(ids)==len(set(ids)) and sorted(ids)==list(range(min(ids),max(ids)+1))
    for ctx in ['MsgWeyardGaolWardFreed','MsgWeyardGaolWardFreedMind','MsgWeyardTretRootsTactics']:
        row=next(a for a in j['additions'] if a['context']==ctx);v=decode_msgstr(re.search(r'msgctxt "'+ctx+r'"\nmsgid "'+row['id']+r'"\n.*?(?=\n\n|\Z)',text,re.S)[0]);assert v==row['text'].replace('\n',r'\n');validate(row['id'],v,v)
    row=next(a for a in j['replacements'] if a['id']=='05887');base=subprocess.check_output(['git','show','09c1b067e4:games/tbs/text/en.po'],cwd=ROOT,text=True)
    pattern=r'msgctxt "'+row['context']+r'"\nmsgid "05887"\n.*?(?=\n\n|\Z)';assert decode_msgstr(re.search(pattern,base,re.S)[0])==row['original'];v=decode_msgstr(re.search(pattern,text,re.S)[0]);assert v==row['revised'].replace('\n',r'\n');validate(row['id'],row['original'],v)
    assert f"05887\t{row['context']}\t{v}" in (ROOT/'tools/dark_story/phase19_bilibin_tone.tsv').read_text()
    enemies=(ROOT/'games/tbs/src/game/enemies.c').read_text()
    assert 'ABILITY_EFFECT_SEAL' in enemies.split('// Gnome\n')[1].split('},\n    //')[0]
    assert 'ABILITY_EFFECT_SLEEP' in enemies.split('// Mauler\n')[1].split('},\n    //')[0]

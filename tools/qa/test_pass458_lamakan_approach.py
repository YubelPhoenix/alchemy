"""Pin the shared step/examine path and generated Eventforge beats."""
from pathlib import Path
import sys, json, subprocess
from test_pass457_xian_aftercare import entries,validate
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
import eventforge

def test_shared_revealed_trace():
    s=(ROOT/'games/tbs/src/scene/lamakan_desert.c').read_text()
    assert s.count('TRIGGER_STEP, MB_LAMAKAN_SURVEY_MARK, IF_FLAG_SET(FLAG_WEYARD_LAMAKAN_SURVEY_PENDING), EVENT(LamakanDesert_RecordSurvey)')==1
    assert s.count('EXAMINE_TRIGGER(EXAMINE_SILENT), MB_LAMAKAN_SURVEY_MARK, IF_FLAG_SET(FLAG_WEYARD_LAMAKAN_SURVEY_PENDING), EVENT(LamakanDesert_RecordSurvey)')==1
    assert 'visible ? MB_LAMAKAN_SURVEY_MARK : 0' in s
    a=s.split('static void LamakanDesert_RecordSurvey(void) {')[1].split('/// Lamakan Desert, step trigger 9')[0]
    for flag in ['!GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_PENDING)','!GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_FOUND)','GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED)']:
        assert flag in a.split('return;')[0]
    assert a.index('Field_RequestBattleFromEncounterTable')<a.index('GameFlag_Set(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED)')

def test_generated_actor_turns():
    s=(ROOT/'games/tbs/src/scene/lamakan_desert.c').read_text()
    for who,anchor in [('garet','MsgDarkFinaleJenna3'),('isaac','MsgDarkFinaleIsaacDemand')]:
        ev=json.loads((ROOT/f'docs/character-redevelopment/lamakan-ash-{who}-beats.json').read_text());assert not eventforge.check(ev)
        body=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0]
        actual=s.split(f'// Eventforge: Ash Jenna addresses {who.title()} (outer event owns control).\n')[1].split(f'  Event_SetMessageId({anchor});')[0]
        assert body==actual

def test_new_registered_stock_line():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));key='10658';r=next(x for x in json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements'] if x['id']==key);assert base[key]==(r['context'],r['original']);assert now[key]==(r['context'],r['revised'].replace('\n',r'\n'));validate(key,base[key][1],now[key][1])

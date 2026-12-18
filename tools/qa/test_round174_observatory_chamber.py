"""Preserve every old lens cell/stash and bind the new record to an event."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='1f76b5e953a05e23750d0540d9f42d13ffeec1d6'
MAP='games/tbs/src/map/fab_observatory_desert_hall/'
def old(p):return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)
def at174(p):return subprocess.check_output(['git','show',f'd3493a9863:{p}'],cwd=ROOT,text=True)
def test_only_authored_rectangle_and_no_relocation():
    p=MAP+'map.txt'; a=old(p).splitlines(); b=at174(p).splitlines(); assert a[0]==b[0] and len(a)==len(b)
    changed=set()
    for y,(r,s) in enumerate(zip(a[1:],b[1:])):
        x1,x2=r.split(),s.split();assert len(x1)==len(x2)
        changed|={(x,y) for x,(v,w) in enumerate(zip(x1,x2)) if v!=w}
    assert len(changed)==35 and all(5<=x<=11 and 2<=y<=7 for x,y in changed)
    for x,y in changed:assert a[y+1].split()[x].split(':')[1]=='ff'
    assert b[5].split()[8].split(':')[1:]==['32','0']
    assert at174(MAP+'metatiles.tsv').startswith(old(MAP+'metatiles.tsv'))
def test_records_use_message_events_not_item_trigger():
    p='games/tbs/src/scene/observatory_desert.inc';a=old(p);b=at174(p)
    for name,msg in [('StarChart','MsgObservatoryStarChart'),('SummitRecord','MsgObservatoryRecord')]:
        fn=f'static void Observatory_Read{name}(void) {{\n  Event_Start();\n  FieldMessage_Show({msg},1);\n  Event_End();\n}}\n'
        assert fn in b;b=b.replace(fn,'')
    b=b.replace('  {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(Observatory_ReadStarChart)},\n','').replace('EVENT(Observatory_ReadSummitRecord)','MSGNO(MsgObservatoryRecord)')
    assert a==b

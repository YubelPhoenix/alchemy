#!/usr/bin/env python3
"""Pass23 source contract and exhaustive host execution of actual C dialogue branches."""
import itertools, re, subprocess, tempfile
from pathlib import Path
from check_story_contract import function, scene, ROOT
from check_weyard_altin_supplies import ordered

def verify():
    f='FLAG_WEYARD_PAIR_SURVEY';k=scene('kalay.c');pair=function(k,'Kalay_TalkToPair')
    ordered(pair,'!GameFlag_Get(FLAG_WEYARD_PAIR_EARLY)','!GameFlag_Get(FLAG_IVAN_REPORTED_TO_LAYANA)','GameFlag_Get(FLAG_COLOSSO_OVER)','Event_Start();','MsgWeyardPairKalayRepeat','return;','MsgWeyardPairKalayDecision','Actor_GetById(ACTOR_SECOND_PALACE_GUARD)','MsgWeyardSurveyAsk','MsgWeyardSurveyGuard','MsgWeyardSurveyOrder','MsgWeyardSurveyHeart','MsgWeyardSurveyIsaac','MsgWeyardSurveyTake','MsgWeyardSurveyMark','MsgWeyardSurveyReprimand','GameFlag_Set('+f+')','GameFlag_Set(FLAG_WEYARD_PAIR_KALAY)','Event_End();')
    ordered(function(k,'Kalay_SurveyGuardFollowup'),'Event_Start();','MsgKalaySoldiersRescueHammet','MsgWeyardSurveyGuardAfter','Event_End();')
    ordered(k,'ACTOR_SECOND_PALACE_GUARD, IF_FLAG_SET('+f+'), EVENT(Kalay_SurveyGuardFollowup)','ACTOR_SECOND_PALACE_GUARD, CONDITION_ALWAYS, MSGNO(MsgKalaySoldiersRescueHammet)')
    ordered(k,'ACTOR_SECOND_PALACE_GUARD, IF_FLAG_SET('+f+'), MSGNO(MsgWeyardSurveyGuardMind)','ACTOR_SECOND_PALACE_GUARD, CONDITION_ALWAYS, MSGNO(MsgKalayWarriorsWillSaveHammet)')
    heart=function(scene('suhalla_desert.c'),'SuhallaDesert_TalkToHeart');assert re.search(r'if \(GameFlag_Get\('+f+r'\)\)\s*\{[^{}]*MsgWeyardSurveyDesertHeart[^{}]*\}',heart)
    ordered(heart,'MsgWeyardPairKalayDesertRecall','MsgWeyardSurveyDesertHeart','MsgWeyardHeartSearch','Field_RequestBattleFromEncounterTable','FLAG_DARK_HEART_FOUGHT')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]26\b',flags,re.M)==[f]
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('SurveyAsk','SurveyGuard','SurveyOrder','SurveyHeart','SurveyIsaac','SurveyTake','SurveyMark','SurveyReprimand','SurveyGuardAfter','SurveyGuardMind','SurveyDesertHeart','RiftHeartEarly','RiftHeartEarlyIsaac'),11512):
        assert len(re.findall(r'msgctxt "MsgWeyard'+n+r'"\s+msgid "'+str(i)+r'"',po))==1,n
    # Execute exact source condition chains on host, with GameFlag_Get as a mock.
    u=function(scene('umbral_rift.c'),'UmbralRift_TalkToMystery')
    a=u[u.index('  if (GameFlag_Get(FLAG_DARK_MYSTERY_DONE) ||'):u.index('  UmbralRift_Say(MsgDarkRiftPre002')]
    b=u[u.index('  // A meeting,'):u.index('  UmbralRift_Say(MsgDarkRiftPre020')]
    c=u[u.index('  if (GameFlag_Get(FLAG_DARK_HEART_MET) ||',u.index('MsgDarkRiftPre023')):u.index('  UmbralRift_Say(MsgDarkRiftPre025')]
    names=['FLAG_DARK_MYSTERY_DONE','FLAG_WEYARD_PAIR_EARLY','FLAG_WEYARD_PAIR_KALAY','FLAG_DARK_HEART_MET','FLAG_DARK_HEART_BEATEN']
    msgs=sorted(set(re.findall(r'Msg\w+',a+b+c))); code='#include <stdio.h>\n#include <stdlib.h>\nint state;\n#define ACTOR_PARTY_LEADER 0\n#define GameFlag_Get(x) ((state >> (x)) & 1)\n#define UmbralRift_Say(m,a) puts(#m)\n'+''.join('#define '+n+' '+str(i)+'\n' for i,n in enumerate(names))+'int main(int argc,char** argv){state=atoi(argv[1]);\n'+a+b+c+'\nreturn 0;}\n'
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'branch.c';p.write_text(code);exe=p.with_suffix('');subprocess.run(['cc',str(p),'-o',str(exe)],check=True)
        for i in range(32):
            m,e,k,h,bn=[bool(i>>j&1) for j in range(5)]
            want=['MsgDarkRiftValeKnown' if m or e else 'MsgDarkRiftPre001', 'MsgDarkRiftPre017' if bn or k or ((e or h) and m) else 'MsgDarkRiftHeartHeard' if m else 'MsgWeyardRiftHeartEarly' if e or h else 'MsgDarkRiftPre019','MsgDarkRiftHeartKnown' if h or bn else 'MsgWeyardRiftHeartEarlyIsaac' if e else 'MsgDarkRiftPre024']
            assert subprocess.check_output([str(exe),str(i)],text=True).splitlines()==want,(i,want)
    ordered(u,'if (GameFlag_Get(FLAG_DARK_MYSTERY_DONE) != 0)','MsgDarkRiftKnownWarning','MsgDarkRiftKnownAnswer')
    print('Pass23 survey gates, original guard dialogue, callback, 13 message bindings and 32 host-executed recognition combinations verified. Not runtime acceptance.')
if __name__=='__main__':verify()

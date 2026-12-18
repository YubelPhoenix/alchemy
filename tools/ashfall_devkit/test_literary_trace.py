import json
from pathlib import Path
import pytest
from literary import trace as t, review as r
from narrative.cflow import tokenize, Unit, Flags
from narrative.catalogue import Catalogue

ROOT=r.ROOT


def fixture(tmp_path, source, rows):
    p=tmp_path/'games/tbs/src/scene/demo.c';p.parent.mkdir(parents=True);p.write_text(source)
    (tmp_path/'games/tbs/include').mkdir(parents=True)
    cat=Catalogue(tmp_path,po_text='\n'.join(f'msgctxt "{name}"\nmsgid "{mid}"\nmsgstr "{text}"\n' for name,mid,text in rows))
    u=Unit(p,Flags(tmp_path),tmp_path);u.find_cursor_helpers();u.find_predicates();fn=u.functions['Demo_Talk'];u.analyse(fn)
    return u,fn,cat


def dialogue(p):return [s['context'] for s in p['steps'] if s['kind']=='dialogue']


def test_if_return_and_cursor_join(tmp_path):
    u,f,c=fixture(tmp_path,'''static void Demo_Talk(void) {
  if (abort) return;
  if (choice) {
    Event_SetMessageId(MsgFirst);
  } else {
    Event_SetMessageId(MsgSecond);
  }
  Event_ShowMessageAndWait(ACTOR_MIA, 0);
  Event_ShowMessageAndWait(ACTOR_GARET, 0);
}''',[('MsgFirst',1,'One'),('message',2,'Two'),('MsgSecond',3,'Three'),('message',4,'Four')])
    trace=t.build_trace(u,f,c,{})
    assert trace['status']=='ordered_candidates'
    assert {tuple(dialogue(p)) for p in trace['paths']}=={(),('MsgFirst','#2'),('MsgSecond','#4')}
    limited=t.build_trace(u,f,c,{},limit=2)
    assert limited['status']=='unsupported' and limited['control_tree'] and not limited['paths']


def test_menu_response_and_join(tmp_path):
    u,f,c=fixture(tmp_path,'''static void Demo_Talk(void) {
  s32 answer;
  Event_SetMessageId(MsgAsk);
  Event_OpenMessage(ACTOR_MIA, 0);
  answer = Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0);
  if (answer == 0) {
    Event_SetMessageId(MsgYes);
  } else {
    Event_SetMessageId(MsgNo);
  }
  Event_ShowMessageAndWait(ACTOR_MIA, 0);
}''',[('MsgAsk',10,'Question'),('MsgYes',11,'Yes'),('MsgNo',12,'No')])
    trace=t.build_trace(u,f,c,{})
    assert len(trace['paths'])==2
    for p in trace['paths']:
        menu=next(s for s in p['steps'] if s['kind']=='menu_response')
        assert dialogue(p)==['MsgAsk','MsgYes' if menu['value']==0 else 'MsgNo']


def test_fail_closed_and_plan_order(tmp_path):
    u,f,c=fixture(tmp_path,'''static void Demo_Talk(void) {
  Event_SetMessageId(MsgAsk); Event_ShowMessageAndWait(ACTOR_MIA, 0);
}''',[('MsgAsk',10,'Question')])
    tr=t.build_trace(u,f,c,{})
    assert tr['status']=='partial' and not dialogue(tr['paths'][0])
    with pytest.raises(t.Unsupported):t.parse(tokenize('while (x) { f(); }'))
    tr={'paths':[{'steps':[{'kind':'dialogue','context':'a','actor':'A'},{'kind':'dialogue','context':'b','actor':'B'}],'gaps':[]}]}
    ev={'plan':'example','paths':[{'branch':[], 'dialogue':[{'context':'b','speaker':'B'},{'context':'a','speaker':'A'}]}]}
    assert t.compare_event(tr,ev)['variants'][0]['status']=='unmatched'
    ev['paths'][0]['dialogue'].reverse()
    assert t.compare_event(tr,ev)['variants'][0]['matches'][0]['full_dialogue']


def test_real_source_and_eventforge():
    plans=ROOT/'tools/ashfall_devkit/scene/plans'
    ev=[plans/'round371-sarah-empyror-east.json',plans/'round374-heart-kept.json',plans/'round374-heart-declined.json']
    report=t.audit(ROOT,[('tolbi.c','Tolbi_SarahEmpyrorExchange'),('kalay.c','Kalay_HeartReturnConfidence'),('suhalla_desert.c','SuhallaDesert_TalkToHeart')],ev,[('suhalla_desert.c','SuhallaDesert_TalkToHeart',1341)])
    tolbi,kalay,full,focus=report['traces']
    assert len(tolbi['paths'])==5 and len([p for p in tolbi['paths'] if len(dialogue(p))==8])==4
    assert len(kalay['paths'])==2 and all(not p['gaps'] for p in kalay['paths'])
    for p in kalay['paths']:
        ans=next(s['answer'] for s in p['steps'] if s['kind']=='menu_response')
        assert ('MsgHeartReturnTrust' in dialogue(p))==(ans=='yes')
        assert ('MsgHeartReturnRefuse' in dialogue(p))==(ans=='no')
    assert full['status']=='unsupported' and full['control_tree']
    assert len(focus['paths'])==4 and not focus['gaps']
    for ctx in ('MsgHeartConfidenceKeptRecall','MsgHeartConfidenceDeclinedRecall','MsgWeyardHeartReturnAnswer'):
        assert sum(ctx in dialogue(p) for p in focus['paths'])==1
    assert all(e['status']=='static_pass' for e in report['eventforge'])
    assert all(any(v['matches'] for a in report['alignment'] if a['plan']==e['plan'] for v in a['variants']) for e in report['eventforge'])
    assert report['character_intelligence']['heart']['relationships']
    assert report['native_status']=='unverified'


def test_ability_name_decoder_uses_actual_bounded_ranges(tmp_path):
    from narrative.catalogue import decoded_ability_names
    cat=r.LiteraryCatalogue(ROOT)
    rows=decoded_ability_names(ROOT,cat)
    assert {row['anchor']:len(row['messages']) for row in rows}=={'MsgAjaTechniqueName':8,'MsgGotterkanoneName':8,'MsgSarahTechniqueName':5}
    for row in rows:
        assert all(cat.mid(c) is not None for c in row['messages'])
    # No decoder source, no exclusion. A changed bound cannot silently inherit
    # the original range from a hard-coded list.
    assert decoded_ability_names(tmp_path,cat)==[]
    for relative in ('games/tbs/src/window/window/decode.c','games/tbs/include/ability_ids.h'):
        dst=tmp_path/relative;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((ROOT/relative).read_bytes())
    p=tmp_path/'games/tbs/src/window/window/decode.c'
    p.write_text(p.read_text().replace('argument <= ABILITY_MYSTERY_LAST','argument <= ABILITY_GOTTERKANONE'))
    assert {row['anchor']:len(row['messages']) for row in decoded_ability_names(tmp_path,cat)}['MsgGotterkanoneName']==1


def test_conditional_cursor_and_direct_menu(tmp_path):
    u,f,c=fixture(tmp_path,'''static void Demo_Talk(void) {
  Event_SetMessageId(flag ? MsgFirst : MsgSecond);
  Event_OpenMessage(ACTOR_MIA, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
    Event_SetMessageId(MsgNo);
  } else {
    Event_SetMessageId(MsgYes);
  }
  Event_ShowMessageAndWait(ACTOR_MIA, 0);
}''',[('MsgFirst',1,'First'),('MsgSecond',2,'Second'),('MsgYes',3,'Yes'),('MsgNo',4,'No')])
    tr=t.build_trace(u,f,c,{})
    assert tr['status']=='ordered_candidates'
    assert len(tr['paths'])==4
    for p in tr['paths']:
        menu=next(x for x in p['steps'] if x['kind']=='menu_response')
        assert dialogue(p)==['MsgFirst' if p['conditions'][0]['taken'] else 'MsgSecond','MsgYes' if menu['value']==0 else 'MsgNo']


def test_local_callee_return_and_recursion(tmp_path):
    u,f,c=fixture(tmp_path,'''static void Helper(void) {
  if (skip) return;
  Event_SetMessageId(MsgFirst);
  Event_ShowMessageAndWait(ACTOR_MIA, 0);
}
static void Demo_Talk(void) {
  Helper();
  Event_SetMessageId(MsgSecond);
  Event_ShowMessageAndWait(ACTOR_GARET, 0);
}''',[('MsgFirst',1,'First'),('MsgSecond',2,'Second')])
    for sub in u.functions.values():u.analyse(sub)
    tr=t.build_trace(u,f,c,{})
    assert tr['status']=='ordered_candidates'
    assert {tuple(dialogue(p)) for p in tr['paths']}=={('MsgSecond',),('MsgFirst','MsgSecond')}
    assert all(any(s['kind']=='call_exit' and s['function']=='Helper' for s in p['steps']) for p in tr['paths'])
    assert any(s.get('function')=='Helper' and s['kind']=='dialogue' for p in tr['paths'] for s in p['steps'])
    # Deliberately prevent expansion of a helper already on the call stack.
    tr=t.build_trace(u,f,c,{},stack=('Helper',))
    assert tr['status']=='partial' and any('unexpanded helper' in g for g in tr['gaps'])


def test_budget_preserves_independent_segments(tmp_path):
    u,f,c=fixture(tmp_path,'''static void Demo_Talk(void) {
  if (first) {
    Event_SetMessageId(MsgFirst);
    Event_ShowMessageAndWait(ACTOR_MIA, 0);
  }
  if (second) {
    Event_SetMessageId(MsgSecond);
    Event_ShowMessageAndWait(ACTOR_MIA, 0);
  }
}''',[('MsgFirst',1,'First'),('MsgSecond',2,'Second')])
    tr=t.build_trace(u,f,c,{},limit=2)
    assert tr['status']=='unsupported' and not tr['paths']
    assert len(tr['segments'])==2 and all(s['status']=='ordered_candidates' for s in tr['segments'])
    assert 'not composed' in tr['segment_scope']
    assert {tuple(dialogue(p)) for s in tr['segments'] for p in s['paths']}=={(),('MsgFirst',),('MsgSecond',)}


def test_actual_gap_scopes():
    selections=[('northroad.c','Northroad_TalkBurgundyAtVeylan'),('lalivero.c','Lalivero_JezeraKegareExchange'),('suhalla.c','Suhalla_AjaHeartExchange'),('altin.c','Altin_AshHeartExchange'),('kalay.c','Kalay_TalkToTunnelHeart'),('suhalla_desert.c','SuhallaDesert_TalkToHeart')]
    result=t.audit(ROOT,selections)
    veylan,lalivero,suhalla,altin,kalay,desert=result['traces']
    assert all(x['status']=='ordered_candidates' for x in result['traces'][:5])
    assert {tuple(dialogue(p)[-1:]) for p in veylan['paths']}=={('MsgMoonlightVeylanVisitorAfter',),('MsgMoonlightVeylanDecline',),('MsgMoonlightVeylanVisitorFull',)}
    for p in veylan['paths']:
        for m in [s for s in p['steps'] if s['kind']=='menu_response']:
            assert (m['answer']=='no')==('MsgMoonlightVeylanDecline' in dialogue(p))
    assert sum('MsgJezeraXianRecall' in dialogue(p) for p in lalivero['paths'])==1
    assert sum('MsgJezeraKegareScorn' in dialogue(p) for p in lalivero['paths'])==1
    for x,name in ((suhalla,'Suhalla_HeartKegareExchange'),(altin,'Altin_AshEmpyrorExchange'),(kalay,'Kalay_HeartReturnConfidence')):
        assert any(s.get('function')==name and s['kind']=='dialogue' for p in x['paths'] for s in p['steps'])
    assert desert['status']=='unsupported' and desert['segments'] and all(s['status']=='ordered_candidates' for s in desert['segments'])
    assert all(any(ctx in dialogue(p) for s in desert['segments'] for p in s['paths']) for ctx in ('MsgHeartConfidenceKeptRecall','MsgHeartConfidenceDeclinedRecall','MsgWeyardHeartReturnAnswer'))

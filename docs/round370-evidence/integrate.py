import pathlib,re
P=pathlib.Path('games/tbs');E=pathlib.Path('docs/round370-evidence');F='FLAG_SARAH_KEGARE_ALTIN_MET'
def body(d):
 c=(E/(d+'-event.c')).read_text(); c=c[c.index('  FieldCamera_MoveWithinMapBounds'):c.index('  Event_End();')]
 c=re.sub(r'(  Event_ShowMessageAndWait\((ACTOR_WEYARD_SARAH_ALTIN)[^\n]+;\n)',r'  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);\n\1  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);\n',c)
 c=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+;\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',c)
 return c
ind=lambda x:''.join('  '+l+'\n' for l in x.splitlines())
new='''// R370 Eventforge continuation of the existing medicine incident. Sarah is
// optional and returns to her original independent contact after questioning Kegare.
static void Altin_SarahKegareExchange(void) {
  if (!Altin_ShouldMeetSarah() || !Actor_GetById(ACTOR_WEYARD_SARAH_ALTIN) ||
      GameFlag_Get(FLAG_SARAH_KEGARE_ALTIN_MET)) return;
  Portrait_CloseWindow(0);
  Portrait_CloseWindow(1);
  if (Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed < PIXELS(144)) {
'''+ind(body('west'))+'''  } else if (Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed >= PIXELS(168)) {
'''+ind(body('east'))+'''  } else if (Actor_GetById(ACTOR_PARTY_LEADER)->z.fixed < PIXELS(296)) {
'''+ind(body('north'))+'''  } else {
'''+ind(body('south'))+'''  }
  GameFlag_Set(FLAG_SARAH_KEGARE_ALTIN_MET);
}

'''
p=P/'src/scene/altin.c';s=p.read_text();needle='// Optional: Kegare takes the miner\'s spare supplies in Mia\'s name.';assert s.count(needle)==1;s=s.replace(needle,new+needle,1)
needle='  Event_SetMessageId(MsgWeyardAltinKegareLeave);';assert s.count(needle)==1;s=s.replace(needle,'  Altin_SarahKegareExchange();\n'+needle,1)
needle='  Event_SetMessageId(MsgSarahAltinIsaac);';assert s.count(needle)==1
s=s.replace(needle,'''  if (GameFlag_Get(FLAG_SARAH_KEGARE_ALTIN_MET)) {
    Event_SetMessageId(MsgSarahKegareAltinRecall);
    GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
    Event_ShowMessageThenWait(ACTOR_WEYARD_SARAH_ALTIN | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0, 20);
    GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
    if (GameFlag_Get(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED)) {
      Event_SetMessageId(MsgSarahKegareAltinReplaced);
      Event_ShowMessageThenWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
      Event_SetMessageId(MsgSarahKegareAltinRelief);
      GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
      Event_ShowMessageThenWait(ACTOR_WEYARD_SARAH_ALTIN | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0, 20);
      GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
    } else {
      Event_SetMessageId(MsgSarahKegareAltinNotYet);
      Event_ShowMessageThenWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
    }
  }
'''+needle,1);p.write_text(s)

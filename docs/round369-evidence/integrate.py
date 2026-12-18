import pathlib,re
P=pathlib.Path('games/tbs');E=pathlib.Path('docs/round369-evidence');F='FLAG_KEGARE_EMPYROR_XIAN_MET';K='ACTOR_WEYARD_KEGARE_FORECAST';M='ACTOR_WEYARD_EMPYROR_FORECAST'
p=P/'src/scene/xian.c';s=p.read_text();s=s.replace('  ACTOR_WEYARD_KEGARE_XIAN\n};','  ACTOR_WEYARD_KEGARE_XIAN,\n  '+M+',\n  '+K+'\n};',1)
needle='const struct ActorTemplate *Xian_GetActorTemplates(void) {'
new='''// Only after relief, never while either earlier orchard dispute is active.
static s32 Xian_KegareEmpyrorAvailable(void) {
  return GameFlag_Get(FLAG_SATUROS_BEATEN_AT_MERCURY) &&
      GameFlag_Get(FLAG_WEYARD_PAIR_EARLY) &&
      GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) &&
      GameFlag_Get(FLAG_WEYARD_KEGARE_XIAN_RELIEF) &&
      !GameFlag_Get(FLAG_ALTIN_MINE_FIRST_DRAIN) &&
      !GameFlag_Get(FLAG_HYDROS_STATUES_DEFEATED) &&
      !GameFlag_Get(FLAG_XIAN_HEARD_HSU_TRAPPED) &&
      !GameFlag_Get(FLAG_KALAY_REACHED) &&
      !GameFlag_Get(FLAG_COLOSSO_OVER) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_MET) &&
      !GameFlag_Get(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES) &&
      !GameFlag_Get(FLAG_KEGARE_EMPYROR_XIAN_MET) &&
      !Xian_EmpyrorAvailable() && !Xian_AshKegareAvailable();
}

''';assert s.count(needle)==1;s=s.replace(needle,new+needle,1)
needle='  if (GameFlag_Get(FLAG_XIAN_HEARD_HSU_TRAPPED) != 0)'
s=s.replace(needle,'''  gXian_ActorTemplates[ACTOR_WEYARD_EMPYROR_FORECAST - ACTOR_FIRST_PLACED].condition =
      Xian_KegareEmpyrorAvailable() ? CONDITION_ALWAYS :
      (GameFlag_Get(FLAG_KEGARE_EMPYROR_XIAN_MET) ? FLAG_KEGARE_EMPYROR_XIAN_MET : IF_FLAG_SET(FLAG_KEGARE_EMPYROR_XIAN_MET));
  gXian_ActorTemplates[ACTOR_WEYARD_KEGARE_FORECAST - ACTOR_FIRST_PLACED].condition =
      gXian_ActorTemplates[ACTOR_WEYARD_EMPYROR_FORECAST - ACTOR_FIRST_PLACED].condition;
'''+needle,1)
needle='    { SCENE_TABLE_END },\n};\n\n/* Sarah independently'
assert s.count(needle)==1
s=s.replace(needle,'''    { SPRITE_MYSTERY_LEADER, FLAG_KEGARE_EMPYROR_XIAN_MET, MOVEMENT_TYPE_STAND,
        PIXELS(312), 0, PIXELS(408), FACING_WEST, TALK_FACING_KEEP, 0 },
    { SPRITE_KEGARE, FLAG_KEGARE_EMPYROR_XIAN_MET, MOVEMENT_TYPE_STAND,
        PIXELS(280), 0, PIXELS(392), FACING_EAST, TALK_FACING_KEEP, 0 },
'''+needle,1)
def body(d):
 c=(E/(d+'-event.c')).read_text();c=c[c.index('  FieldCamera_MoveWithinMapBounds'):c.index('  Event_End();')];c=c.replace('  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n','');return re.sub(r'(  Event_ShowMessageAndWait\([^\n]+\);\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',c)
ind=lambda x:''.join('  '+l+'\n' for l in x.splitlines())
a=body('east');b=body('west');assert b==body('north')==body('south')
new='''// Eventforge approach-aware inquiry; no overlapping orchard actors.
static void Xian_KegareEmpyrorExchange(void) {
  if (!Xian_KegareEmpyrorAvailable() || !Actor_GetById(ACTOR_WEYARD_EMPYROR_FORECAST) ||
      !Actor_GetById(ACTOR_WEYARD_KEGARE_FORECAST)) return;
  Event_Start();
  if (Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed > PIXELS(312)) {
'''+ind(a)+'''  } else {
'''+ind(b)+'''  }
  Actor_ReleaseById(ACTOR_WEYARD_EMPYROR_FORECAST);
  Actor_ReleaseById(ACTOR_WEYARD_KEGARE_FORECAST);
  GameFlag_Set(FLAG_KEGARE_EMPYROR_XIAN_MET);
  gXian_ActorTemplates[ACTOR_WEYARD_EMPYROR_FORECAST - ACTOR_FIRST_PLACED].condition = FLAG_KEGARE_EMPYROR_XIAN_MET;
  gXian_ActorTemplates[ACTOR_WEYARD_KEGARE_FORECAST - ACTOR_FIRST_PLACED].condition = FLAG_KEGARE_EMPYROR_XIAN_MET;
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  Event_End();
}

''';needle='struct Trigger gXian_Triggers[] = {';s=s.replace(needle,new+needle+'\n    { TRIGGER_TALK, ACTOR_WEYARD_EMPYROR_FORECAST, FLAG_KEGARE_EMPYROR_XIAN_MET, EVENT(Xian_KegareEmpyrorExchange) },',1);p.write_text(s)
p=P/'src/scene/altin.c';s=p.read_text();needle='  Event_SetMessageId(MsgWeyardAltinKegareLeave);';assert s.count(needle)==1;s=s.replace(needle,'''  if (GameFlag_Get(FLAG_KEGARE_EMPYROR_XIAN_MET)) {
    Event_SetMessageId(MsgKegareEmpyrorAltinRecall);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgKegareEmpyrorAltinReply);
    Event_ShowMessageThenWait(ACTOR_WEYARD_KEGARE_ALTIN, 0, 20);
  }
'''+needle,1);p.write_text(s)

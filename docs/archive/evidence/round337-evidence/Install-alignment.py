from pathlib import Path
p=Path('games/tbs/include/flags.h'); p.write_text(p.read_text()+'\n/* GPT: independent optional Nexus lateral support alignment. */\n#define FLAG_RIFT_NEXUS_SUPPORT_WEST 0xbb2\n#define FLAG_RIFT_NEXUS_SUPPORT_EAST 0xbb3\n')
p=Path('games/tbs/text/en.po'); messages={
'MsgRiftSupportWestHint':'Move the pillar one tile\neast, onto the violet\nsocket.',
'MsgRiftSupportEastHint':'Stand east of the pillar.\nUse Force to send it\nwest into the socket.',
'MsgRiftSupportDormant':'The sockets are dark.\nWake both lights with\nReveal first.',
'MsgRiftSupportAligned':'The stone has caught.\nThe broken path joins\nthe central crossing.',
'MsgRiftSupportRepeat':'The support holds.\nThe path is stable.'}
with p.open('a') as f:
 for i,(name,body) in enumerate(messages.items(),13480):
  assert all(len(l)<=27 for l in body.splitlines())
  body=body.replace('\n','\\n')
  f.write(f'\nmsgctxt "{name}"\nmsgid "{i}"\nmsgstr "{body}{{end_wait}}"\n')
p=Path('games/tbs/src/scene/umbral_rift.c'); t=p.read_text()
def replace(a,b):
 global t
 assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
replace('enum { ACTOR_NEXUS_WEST = ACTOR_FIRST_PLACED, ACTOR_NEXUS_EAST };','enum { ACTOR_NEXUS_WEST = ACTOR_FIRST_PLACED, ACTOR_NEXUS_EAST,\n       ACTOR_NEXUS_SUPPORT_WEST, ACTOR_NEXUS_SUPPORT_EAST };')
replace('    UmbralRift_ApplyNexusConvergence();\n  }','''    UmbralRift_ApplyNexusConvergence();
    if (GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST)) {
      if (GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_WEST)) {
        Actor_SetPosition(ACTOR_NEXUS_SUPPORT_WEST, PIXELS(248), PIXELS(360));
        UmbralRift_ApplyFracturedBridge(sNexusLateralWest);
      }
      if (GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_EAST)) {
        Actor_SetPosition(ACTOR_NEXUS_SUPPORT_EAST, PIXELS(392), PIXELS(360));
        UmbralRift_ApplyFracturedBridge(sNexusLateralEast);
      }
    }
  }''')
replace('static void UmbralRift_NexusWest(void) {','''// Optional lateral shortcuts: the original north-south route and legacy gate stay open.
// Supports are moved into visible sockets only after the two Reveal anchors join the Nexus.
static s32 UmbralRift_NexusJoined(void) {
  return GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST);
}
static void UmbralRift_SupportHint(s32 west) {
  s32 flag = west ? FLAG_RIFT_NEXUS_SUPPORT_WEST : FLAG_RIFT_NEXUS_SUPPORT_EAST;
  Event_Start();
  FieldMessage_Show(GameFlag_Get(flag) ? MsgRiftSupportRepeat :
    !UmbralRift_NexusJoined() ? MsgRiftSupportDormant :
    west ? MsgRiftSupportWestHint : MsgRiftSupportEastHint, 1);
  Event_End();
}
static void UmbralRift_SupportWestTalk(void) { UmbralRift_SupportHint(1); }
static void UmbralRift_SupportEastTalk(void) { UmbralRift_SupportHint(0); }
static void UmbralRift_SupportFinish(s32 west) {
  Event_Start();
  Sound_PlaySong(SE_WARP);
  UmbralRift_ApplyFracturedBridge(west ? sNexusLateralWest : sNexusLateralEast);
  GameFlag_Set(west ? FLAG_RIFT_NEXUS_SUPPORT_WEST : FLAG_RIFT_NEXUS_SUPPORT_EAST);
  Event_WaitFrames(12);
  FieldMessage_Show(MsgRiftSupportAligned, 1);
  Event_End();
}
static void UmbralRift_SupportMove(void) {
  struct Actor *support = Actor_GetById(ACTOR_NEXUS_SUPPORT_WEST);
  if (!support) return;
  if (GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_WEST)) {
    Actor_SetPosition(ACTOR_NEXUS_SUPPORT_WEST, PIXELS(248), PIXELS(360));
    return;
  }
  if (UmbralRift_NexusJoined() && support->x.fixed == PIXELS(248) && support->z.fixed == PIXELS(360)) {
    UmbralRift_SupportFinish(1);
    return;
  }
  Actor_SetPosition(ACTOR_NEXUS_SUPPORT_WEST, PIXELS(232), PIXELS(360));
  UmbralRift_SupportHint(1);
}
static void UmbralRift_SupportForce(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader || GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_EAST)) return;
  if (!UmbralRift_NexusJoined() || leader->x.part.pixel <= 408 ||
      leader->z.part.pixel < 352 || leader->z.part.pixel > 368) {
    UmbralRift_SupportHint(0);
    return;
  }
  Actor_SetPosition(ACTOR_NEXUS_SUPPORT_EAST, PIXELS(392), PIXELS(360));
  UmbralRift_SupportFinish(0);
}
static void UmbralRift_NexusWest(void) {''')
replace('''     PIXELS(488), 0, PIXELS(376), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},''','''     PIXELS(488), 0, PIXELS(376), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(232), 0, PIXELS(360), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(408), 0, PIXELS(360), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},''')
replace('''    {TRIGGER_TALK, ACTOR_NEXUS_EAST, CONDITION_ALWAYS, EVENT(UmbralRift_NexusEast)},''','''    {TRIGGER_TALK, ACTOR_NEXUS_EAST, CONDITION_ALWAYS, EVENT(UmbralRift_NexusEast)},
    {TRIGGER_TALK, ACTOR_NEXUS_SUPPORT_WEST, CONDITION_ALWAYS, EVENT(UmbralRift_SupportWestTalk)},
    {TRIGGER_TALK, ACTOR_NEXUS_SUPPORT_EAST, CONDITION_ALWAYS, EVENT(UmbralRift_SupportEastTalk)},
    {PSYNERGY_ON_ACTOR(ABILITY_MOVE), ACTOR_NEXUS_SUPPORT_WEST, CONDITION_ALWAYS, EVENT(UmbralRift_SupportMove)},
    {PSYNERGY_ON_ACTOR(ABILITY_FORCE), ACTOR_NEXUS_SUPPORT_EAST, FLAG_RIFT_NEXUS_SUPPORT_EAST, EVENT(UmbralRift_SupportForce)},''')
p.write_text(t)

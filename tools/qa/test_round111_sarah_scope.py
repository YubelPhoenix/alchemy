"""Round111: verify the exact optional Sarah-only changes in shared Lalivero source."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='1f5b15d860733fca26567a2008c51cab33b7ba6e'
SCENE='games/tbs/src/scene/lalivero.c'
REL=str(Path(__file__).resolve().relative_to(ROOT))
ROUND=subprocess.check_output(['git','log','-1','--diff-filter=A','--format=%H','--',REL],cwd=ROOT,text=True).strip()
CHANGES=[('    Event_SetMessageId(MsgWeyardSarahLaliveroAsk);\n'
  '    Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);\n'
  '    // Frame the existing dedicated Sarah sprite and the resident for her reply.\n'
  '    // Neither actor moves; return to the leader before the next message.\n'
  '    FieldCamera_MoveTo(PIXELS(156), 0, PIXELS(252), 0);\n'
  '    SARAH_SAYS(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_ABOVE,\n'
  '               MsgWeyardSarahLaliveroGive);\n'
  '    if (GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE)) {\n',
  '    Event_SetMessageId(MsgWeyardSarahLaliveroAsk);\n'
  '    Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);\n'
  '    // Cut to Sarah for her reply, then return to the resident and leader.\n'
  '    // The wider separation at her new safe standing point would otherwise\n'
  '    // put her behind the top message window. No actors are moved here.\n'
  '    FieldCamera_MoveTo(PIXELS(176), 0, PIXELS(224), 0);\n'
  '    SARAH_SAYS(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT,\n'
  '               MsgWeyardSarahLaliveroGive);\n'
  '    if (GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE)) {\n'),
 ('               MsgWeyardSarahLaliveroGive);\n'
  '    if (GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE)) {\n'
  '      SARAH_SAYS(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_ABOVE,\n'
  '                 MsgWeyardSarahLaliveroSendNames);\n'
  '    }\n',
  '               MsgWeyardSarahLaliveroGive);\n'
  '    if (GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE)) {\n'
  '      SARAH_SAYS(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT,\n'
  '                 MsgWeyardSarahLaliveroSendNames);\n'
  '    }\n'),
 ("// The brothers' request in Kalay is fulfilled before the optional spar.\n"
  '// The reunion must have been witnessed; a registry entry alone is not enough.\n'
  'static void Lalivero_SarahReunionReport(void) {\n'
  '  if (!GameFlag_Get(FLAG_WEYARD_SARAH_TRAVELER_REUNITED) ||\n',
  "// The brothers' request in Kalay is fulfilled before the optional spar.\n"
  '// The reunion must have been witnessed; a registry entry alone is not enough.\n'
  '/* Stage only the optional rivalry, not the resident handover above or other\n'
  ' * Lalivero scenes. The south approach no longer stands under the palm. */\n'
  'static void Lalivero_SarahFrame(void) {\n'
  '  const struct Actor *leader = Actor_Get(ACTOR_PARTY_LEADER);\n'
  '  s32 z = leader->z.part.pixel + 16;\n'
  '  s32 minimum = leader->z.part.pixel >= 208 ? 248 : 232;\n'
  '  if (z < minimum) z = minimum;\n'
  '  FieldCamera_MoveTo(PIXELS(176), 0, PIXELS(z), 0);\n'
  '}\n'
  '#undef SARAH_SCENE_SPEAKER_FLAGS\n'
  '#undef SARAH_SCENE_FRAME\n'
  '#define SARAH_SCENE_SPEAKER_FLAGS (SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT)\n'
  '#define SARAH_SCENE_FRAME() Lalivero_SarahFrame()\n'
  '\n'
  'static void Lalivero_SarahReunionReport(void) {\n'
  '  if (!GameFlag_Get(FLAG_WEYARD_SARAH_TRAVELER_REUNITED) ||\n'),
 ('  s32 returning = GameFlag_Get(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED);\n'
  '  Event_Start();\n'
  '  // Late delivery remains possible if Isaac already sparred in Tolbi.\n'
  '  if (GameFlag_Get(FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED) &&\n',
  '  s32 returning = GameFlag_Get(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED);\n'
  '  Event_Start();\n'
  '  SARAH_SCENE_FRAME();\n'
  '  // Late delivery remains possible if Isaac already sparred in Tolbi.\n'
  '  if (GameFlag_Get(FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED) &&\n'),
 ('  }\n'
  '  Event_SetMessageId(MsgWeyardSarahSparChoice);\n'
  '  FieldMessage_ShowAtActor(ACTOR_LALIVERO_SARAH, 0);\n'
  '  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {\n'
  '    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahLaliveroDefer);\n',
  '  }\n'
  '  Event_SetMessageId(MsgWeyardSarahSparChoice);\n'
  '  FieldMessage_ShowAtActor(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND, 0);\n'
  '  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {\n'
  '    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahLaliveroDefer);\n'),
 ('    // wharf, off the screen.\n'
  '    if (SARAH_PENDING_AT(3)) {\n'
  '      SARAH_AFTERMATH_BY(ACTOR_LALIVERO_SARAH, 176, 264,\n'
  '                         MsgDarkSarahLaliveroBeaten,\n'
  '                         FLAG_DARK_SARAH_LALIVERO_FOUGHT,\n',
  '    // wharf, off the screen.\n'
  '    if (SARAH_PENDING_AT(3)) {\n'
  '      SARAH_AFTERMATH_BY(ACTOR_LALIVERO_SARAH, 176, 240,\n'
  '                         MsgDarkSarahLaliveroBeaten,\n'
  '                         FLAG_DARK_SARAH_LALIVERO_FOUGHT,\n'),
 ('    // Sarah, waiting by the wharf until she is beaten.\n'
  '    { SPRITE_SARAH, FLAG_DARK_SARAH_LALIVERO_FOUGHT, MOVEMENT_TYPE_STAND,\n'
  '        PIXELS(176), 0, PIXELS(240), FACING_SOUTH, TALK_FACING_PARTY, 0 },\n'
  '    { ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,\n'
  '        0, 0, 0, FACING_EAST, TALK_FACING_PARTY, 0 },\n',
  '    // Sarah, waiting by the wharf until she is beaten.\n'
  '    { SPRITE_SARAH, FLAG_DARK_SARAH_LALIVERO_FOUGHT, MOVEMENT_TYPE_STAND,\n'
  '        PIXELS(176), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_PARTY, 0 },\n'
  '    { ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,\n'
  '        0, 0, 0, FACING_EAST, TALK_FACING_PARTY, 0 },\n')]

def test_exact_sarah_only_changes():
    old=subprocess.check_output(['git','show',BASE+':'+SCENE],cwd=ROOT,text=True)
    for before,after in CHANGES:
        assert old.count(before)==1
        old=old.replace(before,after)
    actual=subprocess.check_output(['git','show',ROUND+':'+SCENE],cwd=ROOT,text=True) if ROUND else (ROOT/SCENE).read_text()
    assert actual==old

def test_only_allowed_runtime_file():
    files=subprocess.check_output(['git','diff','--name-only',BASE]+([ROUND] if ROUND else [])+['--','games/'],cwd=ROOT,text=True).splitlines()
    assert files==[SCENE]

/* Captain Rusk, who runs Blackmere from the depot. He waits in the passage behind
 * the ward's release gate, and the archive is past him. */
#define GAOL_CAPTAIN (ACTOR_FIRST_PLACED+1)
enum { GAOL_CAPTAIN_STEP=0x21, GAOL_CAPTAIN_RETURN=4 };
static void CaptainSay(s32 msg) { BlackmereSay(GAOL_CAPTAIN|SPEAKER_WINDOW_BOTTOM_BAND,msg); }
static void CaptainAnswer(s32 garet) {
 if (GameFlag_Get(FLAG_IN_PARTY(GARET))) BlackmereSay(ACTOR_GARET|SPEAKER_WINDOW_ABOVE,garet);
 else BlackmereSay(ACTOR_PARTY_LEADER,garet);
}
static void GaolCaptain_Meet(void) {
 s16 oldSpecial=gSaveBlock.special, oldMusic=gSaveBlock.battleMusic;
 if (GameFlag_Get(FLAG_GAOL_CAPTAIN_BEATEN) || !Actor_GetById(GAOL_CAPTAIN) ||
     gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;
 Event_Start();
 Actor_FaceActor(ACTOR_PARTY_LEADER,GAOL_CAPTAIN,0);
 CaptainSay(MsgGaolCaptainHalt);
 CaptainAnswer(MsgGaolCaptainGaret);
 CaptainSay(MsgGaolCaptainName);
 Import_ActorSetAnimation(GAOL_CAPTAIN,WARRIOR_ANIMATION_FIGHTING_STANCE);
 CaptainSay(MsgGaolCaptainFight);
 Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_GAOL_CAPTAIN,0);
 if (gFieldWork->encounter == FORMATION_GAOL_CAPTAIN) {
   gSaveBlock.battleMusic=MUS_BOSS_BATTLE;
   gSaveBlock.special=(u16)(s32)&ResourceId_SolSanctumBackdrop;
   gSaveBlock.sequenceResult=0;
   GameFlag_Set(FLAG_GAOL_CAPTAIN_PENDING);
   Event_SetAfterBattleDestination((s32)&SceneId_GaolWard,GAOL_CAPTAIN_RETURN);
   Event_SetDefeatDestination(-1,-1);
   Battle_SetType(BATTLE_TYPE_SCRIPTED);
 } else {
   gFieldWork->encounter=0; gSaveBlock.special=oldSpecial; gSaveBlock.battleMusic=oldMusic;
 }
 Event_End();
}
/* On every load of the ward: settle a finished battle, or take him away. */
static void GaolCaptain_Arrive(void) {
 s32 won=GameFlag_Get(FLAG_GAOL_CAPTAIN_PENDING) && gSaveBlock.entrance == GAOL_CAPTAIN_RETURN &&
         !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) && (gSaveBlock.sequenceResult > 0 && gSaveBlock.sequenceResult < 99); /* however many guards came */
 GameFlag_Clear(FLAG_GAOL_CAPTAIN_PENDING);
 if (GameFlag_Get(FLAG_GAOL_ARCHIVE_READ) || won) GameFlag_Set(FLAG_GAOL_CAPTAIN_BEATEN);
 if (!Actor_GetById(GAOL_CAPTAIN)) return;
 Actor_ConfigureSpriteColor(GAOL_CAPTAIN,SPRITE_COLOR_GREY);
 if (won) {
   Event_Start();
   Import_ActorSetAnimation(GAOL_CAPTAIN,WARRIOR_ANIMATION_DEFEATED);
   MapGrid_CenterOnFollowedPoint(); WaitFrames(1);
   Event_StartScreenTransition(); Event_WaitTransitionFrames();
   Event_WaitFrames(30);
   CaptainSay(MsgGaolCaptainBeaten);
   CaptainAnswer(MsgGaolCaptainGaretAfter);
   Import_ActorSetAnimation(GAOL_CAPTAIN,ANIM_STAND);
   Actor_SetSpeed(GAOL_CAPTAIN,0x20000,0x10000);
   Actor_WalkToAndWait(GAOL_CAPTAIN,256,168);
   Actor_ReleaseById(GAOL_CAPTAIN);
   FieldMessage_Show(MsgGaolCaptainFled,1);
   Event_End();
 } else if (GameFlag_Get(FLAG_GAOL_CAPTAIN_BEATEN)) Actor_ReleaseById(GAOL_CAPTAIN);
}

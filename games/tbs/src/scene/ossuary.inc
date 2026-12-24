/* The Ossuary near Blackmere: three floors of graves, and the vault with the
 * register and the graves that have no name. A door on each floor bears the
 * mark of the family whose stone opens it, and Reveal brings back the worn marks
 * on the graves. The second door has two locks; the third bears no mark, and
 * neither does its grave. Somebody below is counting the dead, and the count is
 * further on at every floor. The wrong stone wakes what lies under it. The map
 * is drawn by map_factory/ossuary.py, whose GRAVES and DOORS these are. */
enum { OSS_WIDTH = 64, OSS_HEIGHT = 62, OSS_NO_LOCK = 0 };
static const struct OssuaryGrave { u8 x, z, floor; u16 mark, lock; s16 message; } sOssuaryGraves[] = {
    {4, 12, 0, FLAG_OSSUARY_WEST_IMPRESSION, OSS_NO_LOCK, MSGNO(MsgWeyardOssuaryWestImpression)},
    {27, 12, 0, FLAG_OSSUARY_EAST_IMPRESSION, FLAG_OSSUARY_FIRST_DOOR, MSGNO(MsgWeyardOssuaryEastImpression)},
    {4, 22, 0, FLAG_OSSUARY_MARK_DOTS, OSS_NO_LOCK, MSGNO(MsgOssMarkDots)},
    {27, 22, 0, FLAG_OSSUARY_MARK_SQUARE, OSS_NO_LOCK, MSGNO(MsgOssMarkSquare)},
    {41, 18, 1, FLAG_OSSUARY_MARK_ARCH_ONE, FLAG_OSSUARY_LOCK_ARCH, MSGNO(MsgOssMarkArchOne)},
    {58, 18, 1, FLAG_OSSUARY_MARK_CIRCLE_CROSS, FLAG_OSSUARY_LOCK_CIRCLE, MSGNO(MsgOssMarkCircleCross)},
    {42, 8, 1, FLAG_OSSUARY_MARK_CIRCLE, OSS_NO_LOCK, MSGNO(MsgOssMarkCircle)},
    {57, 8, 1, FLAG_OSSUARY_MARK_ARCH_THREE, OSS_NO_LOCK, MSGNO(MsgOssMarkArchThree)},
    {46, 8, 1, FLAG_OSSUARY_MARK_LINES, OSS_NO_LOCK, MSGNO(MsgOssMarkLines)},
    {9, 42, 2, FLAG_OSSUARY_MARK_STAR, OSS_NO_LOCK, MSGNO(MsgOssMarkStar)},
    {22, 42, 2, FLAG_OSSUARY_MARK_HAND, OSS_NO_LOCK, MSGNO(MsgOssMarkHand)},
    {9, 46, 2, FLAG_OSSUARY_MARK_BARE, FLAG_OSSUARY_THIRD_DOOR, MSGNO(MsgOssMarkBare)},
    {22, 46, 2, FLAG_OSSUARY_MARK_KEY, OSS_NO_LOCK, MSGNO(MsgOssMarkKey)},
};
enum { OSS_GRAVES = 13 };
static const struct { u8 x, z; u16 open; } sOssuaryDoors[] = {
    {16, 6, FLAG_OSSUARY_FIRST_DOOR}, {50, 6, FLAG_OSSUARY_SECOND_DOOR}, {16, 38, FLAG_OSSUARY_THIRD_DOOR},
};
/* The dark way behind each door lies in the quarter of the map no layer uses; its lower square is the way on. */
static void Ossuary_ShowDoor(s32 door) {
  s32 x = sOssuaryDoors[door].x, z = sOssuaryDoors[door].z;
  MapGrid_CopyMetatileCellsRect(OSS_WIDTH + door * 2, OSS_HEIGHT, 1, 2, x, z);
  MapGrid_CopyMetatileCellsRect(OSS_WIDTH + door * 2 + 1, OSS_HEIGHT, 1, 2, x, OSS_HEIGHT + z);
  MapGrid_CopyCellAttributeRect(OSS_WIDTH + door * 2, OSS_HEIGHT + 1, 1, 1, x, z + 1);
}
/* The grave the leader stands at, by the square before him. */
static s32 Ossuary_Here(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 facing = (leader->facing + 0x2000) & 0xc000, x = leader->x.fixed >> 20, z = leader->z.fixed >> 20, i;
  x += facing == FACING_EAST ? 1 : facing == FACING_WEST ? -1 : 0;
  z += facing == FACING_SOUTH ? 1 : facing == FACING_NORTH ? -1 : 0;
  for (i = 0; i < OSS_GRAVES; i++)
    if (x >= sOssuaryGraves[i].x && x < sOssuaryGraves[i].x + 2 && z >= sOssuaryGraves[i].z && z < sOssuaryGraves[i].z + 3) break;
  return i;
}
static void Ossuary_Say(s32 character, s32 actor, s32 msg) {
  if (GameFlag_Get(FLAG_IN_PARTY(character))) BlackmereSay(actor | SPEAKER_WINDOW_ABOVE, msg);
}
/* Reveal brings back the marks on the graves within two squares. */
static void OssuaryRevealImpressions(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 x = leader->x.fixed >> 20, z = leader->z.fixed >> 20, i;
  for (i = 0; i < OSS_GRAVES; i++)
    if (x >= sOssuaryGraves[i].x - 2 && x < sOssuaryGraves[i].x + 4 && z >= sOssuaryGraves[i].z - 2 && z < sOssuaryGraves[i].z + 5)
      GameFlag_Set(sOssuaryGraves[i].mark);
}
static void Ossuary_OpenDoor(s32 door) {
  Field_EndBusyAndReveal(); /* or the camera would find the door in Reveal's dark */
  WaitFrames(30);
  Sound_PlaySong(SE_STONE_GRIND);
  FieldCamera_MoveWithinMapBounds(PIXELS(sOssuaryDoors[door].x * 16 + 8), -1, PIXELS(sOssuaryDoors[door].z * 16 + 48), 1);
  FieldCamera_WaitForArrival();
  WaitFrames(20);
  Sound_PlaySong(SE_SWITCH);
  Ossuary_ShowDoor(door);
  WaitFrames(20);
  FieldMessage_Show(MsgOssOpens, 1);
}
static void Ossuary_Wake(void) {
  if (gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Field_EndBusyAndReveal();
  MapGrid_SetShake(PIXELS(2), 0, Q16_ONE);
  WaitFrames(30);
  MapGrid_SetShake(0, 0, 0);
  FieldMessage_Show(MsgOssWrong, 1);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_OSSUARY_WAKED, 0);
}
static void Ossuary_Grave(void) {
  s32 i = Ossuary_Here();
  const struct OssuaryGrave *grave = &sOssuaryGraves[i];
  if (i == OSS_GRAVES) return;
  Event_Start();
  if (!GameFlag_Get(grave->mark)) {
    FieldMessage_Show(MsgWeyardOssuaryImpressionHint, 1);
    Event_End();
    return;
  }
  FieldMessage_Show(grave->message, 1);
  if (grave->mark == FLAG_OSSUARY_WEST_IMPRESSION) GameFlag_Set(FLAG_OSSUARY_WEST_COPIED);
  if (grave->mark == FLAG_OSSUARY_EAST_IMPRESSION) GameFlag_Set(FLAG_OSSUARY_EAST_COPIED);
  if (!GameFlag_Get(sOssuaryDoors[grave->floor].open) && !(grave->lock && GameFlag_Get(grave->lock))) {
    Event_SetMessageId(MsgOssPress);
    Event_OpenMessage(ACTOR_PARTY_LEADER, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      if (!grave->lock) Ossuary_Wake();
      else {
        GameFlag_Set(grave->lock);
        if (grave->floor == 1 && !(GameFlag_Get(FLAG_OSSUARY_LOCK_ARCH) && GameFlag_Get(FLAG_OSSUARY_LOCK_CIRCLE))) {
          Sound_PlaySong(SE_STONE_GRIND);
          FieldMessage_Show(MsgOssHalf, 1);
        } else {
          GameFlag_Set(sOssuaryDoors[grave->floor].open);
          Ossuary_OpenDoor(grave->floor);
        }
      }
    }
  }
  Event_End();
}
static void Ossuary_DoorSays(s32 msg) {
  Event_Start();
  FieldMessage_Show(msg, 1);
  Event_End();
}
static void Ossuary_FirstDoor(void) { Ossuary_DoorSays(MsgOssDoorFirst); }
static void Ossuary_SecondDoor(void) {
  Ossuary_DoorSays(GameFlag_Get(FLAG_OSSUARY_LOCK_ARCH) || GameFlag_Get(FLAG_OSSUARY_LOCK_CIRCLE) ? MsgOssDoorSecondHalf : MsgOssDoorSecond);
}
static void Ossuary_ThirdDoor(void) { Ossuary_DoorSays(MsgOssDoorThird); }
/* The voice, once on each floor. */
static void Ossuary_Hear(s32 flag, s32 count) {
  if (GameFlag_Get(flag)) return;
  GameFlag_Set(flag);
  if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) || GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) return;
  Event_Start();
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  WaitFrames(30);
  FieldMessage_Show(count, 1);
  if (count == MsgOssCountFirst) {
    Ossuary_Say(GARET, ACTOR_GARET, MsgOssGaretVoice);
    BlackmereSay(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE, MsgOssIsaacBelow);
  } else if (count == MsgOssCountSecond) Ossuary_Say(IVAN, ACTOR_IVAN, MsgOssIvanDown);
  else Ossuary_Say(MIA, ACTOR_MIA, MsgOssMiaDoor);
  Event_End();
}
static void OssuaryGuardianReturn(void);
/* Saves made in the first Ossuary come in at the way in; whoever had already been in the vault finds the doors open. */
static void Ossuary_Arrive(void) {
  s32 i, old = !GameFlag_Get(FLAG_OSSUARY_SEEN), gallery = GAOL_IS(OssuaryGallery);
  if (old && (GameFlag_Get(FLAG_OSSUARY_REGISTER_READ) || GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) || GameFlag_Get(FLAG_OSSUARY_OFFERING_TAKEN) || !gallery)) {
    for (i = 0; i < 3; i++) GameFlag_Set(sOssuaryDoors[i].open);
    GameFlag_Set(FLAG_OSSUARY_LOCK_ARCH);
    GameFlag_Set(FLAG_OSSUARY_LOCK_CIRCLE);
  }
  if (old && GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
    Actor_SetPosition(ACTOR_PARTY_LEADER, gallery ? PIXELS(264) : PIXELS(792), gallery ? PIXELS(440) : PIXELS(904));
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
    MapGrid_CenterOnFollowedPoint();
  }
  if (!gallery) {
    GameFlag_Set(FLAG_OSSUARY_SEEN);
    OssuaryGuardianReturn();
    return;
  }
  for (i = 0; i < 3; i++)
    if (GameFlag_Get(sOssuaryDoors[i].open)) Ossuary_ShowDoor(i);
  Gaol_SettleKeptPosition(PIXELS(264), PIXELS(440));
  if (gSaveBlock.entrance == 3) Ossuary_Hear(FLAG_OSSUARY_SECOND_SEEN, MsgOssCountSecond);
  else if (gSaveBlock.entrance == 5) Ossuary_Hear(FLAG_OSSUARY_THIRD_SEEN, MsgOssCountThird);
  else Ossuary_Hear(FLAG_OSSUARY_SEEN, MsgOssCountFirst);
}
static const struct SceneEntrance ossuaryGalleryEntrances[] = {
    {1, CONDITION_ALWAYS, 264, 0, 440, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {2, CONDITION_ALWAYS, 264, 0, 648, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    /* The second floor from the first, and back; the third from the second, and back. */
    {3, CONDITION_ALWAYS, 808, 0, 440, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {4, CONDITION_ALWAYS, 264, 0, 136, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {5, CONDITION_ALWAYS, 264, 0, 904, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {6, CONDITION_ALWAYS, 808, 0, 136, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END}};
static const struct SceneEntrance ossuaryVaultEntrances[] = {
    {1, CONDITION_ALWAYS, 792, 0, 904, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    /* Before the eastern grave: back from what counted. */
    {2, CONDITION_ALWAYS, 960, 0, 744, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END}};
static const u32 ossuaryGalleryExits[] = {SCENE_EXITS(OssuaryGallery), SCENE_EXIT(1, OssuaryVault, 1), SCENE_EXIT(2, WorldMap, WORLD_MAP_FROM_OSSUARY),
    SCENE_EXIT(3, OssuaryGallery, 3), SCENE_EXIT(4, OssuaryGallery, 4), SCENE_EXIT(5, OssuaryGallery, 5), SCENE_EXIT(6, OssuaryGallery, 6), SCENE_EXITS_END};
static const u32 ossuaryVaultExits[] = {SCENE_EXITS(OssuaryVault), SCENE_EXIT(1, OssuaryGallery, 2), SCENE_EXITS_END};
static void OssuaryWest(void) {
 Event_Start();
 FieldMessage_Show(MsgWeyardOssuaryWest,1);
 GameFlag_Set(FLAG_OSSUARY_WEST_READ);
 if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) &&
     GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ) &&
     !GameFlag_Get(FLAG_OSSUARY_FATHER_REMEMBERED)) {
   if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherIvan);
     Event_ShowMessageAndWait(ACTOR_IVAN, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(GARET))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherGaret);
     Event_ShowMessageAndWait(ACTOR_GARET, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(MIA))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherMia);
     Event_ShowMessageAndWait(ACTOR_MIA, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherNames);
     Event_ShowMessageAndWait(ACTOR_IVAN, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(MIA))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherLook);
     Event_ShowMessageAndWait(ACTOR_MIA, 0);
   }
   GameFlag_Set(FLAG_OSSUARY_FATHER_REMEMBERED);
 }
 Event_End();
}
static void OssuaryEast(void) { Read(FLAG_OSSUARY_EAST_READ,MsgWeyardOssuaryEast); }
static void OssuaryMemorial(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_OFFERING_TAKEN)) {
   FieldMessage_Show(MsgWeyardOssuaryRepeat,1);
 } else if (!GameFlag_Get(FLAG_OSSUARY_WEST_READ) || !GameFlag_Get(FLAG_OSSUARY_EAST_READ)) {
   FieldMessage_Show(MsgWeyardOssuaryNeed,1);
 } else {
   FieldMessage_Show(MsgWeyardOssuaryMemory,1);
   Event_SetMessageId(MsgWeyardOssuaryChoice);
   Event_OpenMessage(ACTOR_PARTY_LEADER,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)!=0) {
     FieldMessage_Show(MsgWeyardOssuaryLeave,1);
   } else if (PartyInventory_Add(ITEM_WATER_OF_LIFE)==-1) FieldMessage_Show(MsgWeyardOssuaryFull,1);
   else {
     GameFlag_Set(FLAG_OSSUARY_OFFERING_TAKEN);
     FieldMessage_Show(MsgWeyardOssuaryReward,1);
   }
 }
 Event_End();
}
#define OSS_GRAVE(event) {EXAMINE_TRIGGER(EXAMINE_SILENT), event, CONDITION_ALWAYS, EVENT(Ossuary_Grave)}
static const struct Trigger ossuaryGalleryTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3},
    {TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4}, {TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5}, {TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, EVENT(OssuaryWest)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 51, CONDITION_ALWAYS, EVENT(OssuaryEast)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 44, CONDITION_ALWAYS, EVENT(Ossuary_FirstDoor)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 52, CONDITION_ALWAYS, EVENT(Ossuary_SecondDoor)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 57, CONDITION_ALWAYS, EVENT(Ossuary_ThirdDoor)},
    OSS_GRAVE(40), OSS_GRAVE(41), OSS_GRAVE(42), OSS_GRAVE(43), OSS_GRAVE(45), OSS_GRAVE(46), OSS_GRAVE(47), OSS_GRAVE(48), OSS_GRAVE(49),
    OSS_GRAVE(53), OSS_GRAVE(54), OSS_GRAVE(55), OSS_GRAVE(56),
    {PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS), 0, CONDITION_ALWAYS, EVENT(OssuaryRevealImpressions)},
    {TRIGGERS_END}};
/* The old register and the disturbed eastern grave are independent of
 * the memorial offering. Only the exact three-enemy victory on the scripted
 * return entrance clears the guardian, never a partial retreat or stale result. */
static void OssuaryGuardianReturn(void) {
 if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_PENDING) &&
     !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
     gSaveBlock.entrance == 2 && gSaveBlock.sequenceResult == 3)
   GameFlag_Set(FLAG_OSSUARY_GUARDIAN_CLEARED);
 GameFlag_Clear(FLAG_OSSUARY_GUARDIAN_PENDING);
}
static void OssuaryRegister(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_OSSUARY_REGISTER_READ)) {
   FieldMessage_Show(MsgWeyardOssuaryRegister,1);
   if (GameFlag_Get(FLAG_GAOL_ARCHIVE_READ)) FieldMessage_Show(MsgWeyardOssuaryRegisterIsaac,1); /* he has met them */
   FieldMessage_Show(MsgWeyardOssuaryCounting, 1);
   if (GameFlag_Get(FLAG_IN_PARTY(GARET))) {
     Event_SetMessageId(MsgWeyardOssuaryGaretCounting);
     Event_ShowMessageAndWait(ACTOR_GARET, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
     Event_SetMessageId(MsgWeyardOssuaryIvanCounting);
     Event_ShowMessageAndWait(ACTOR_IVAN, 0);
   }
   GameFlag_Set(FLAG_OSSUARY_REGISTER_READ);
 } else if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_COMPARED))
   FieldMessage_Show(MsgWeyardOssuaryRegisterCompared,1);
 else FieldMessage_Show(MsgWeyardOssuaryRegisterRepeat,1);
 Event_End();
}
static void OssuaryGuardian(void) {
 s16 oldSpecial,oldMusic;
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED)) {
   if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_REWARD))
     FieldMessage_Show(MsgWeyardOssuaryGuardianQuiet,1);
   else {
     if (GameFlag_Get(FLAG_IN_PARTY(MIA))) {
       Event_SetMessageId(MsgWeyardOssuaryMiaQuiet);
       Event_ShowMessageAndWait(ACTOR_MIA, 0);
     }
     FieldMessage_Show(MsgWeyardOssuaryNumbersFade, 1);
     FieldMessage_Show(MsgWeyardOssuaryGuardianAfter,1);
     if (PartyInventory_Add(ITEM_SPIRIT_ARMLET)==-1)
       FieldMessage_Show(MsgWeyardOssuaryGuardianFull,1);
     else {
       GameFlag_Set(FLAG_OSSUARY_GUARDIAN_REWARD);
       FieldMessage_Show(MsgWeyardOssuaryGuardianReward,1);
     }
   }
 } else if (!GameFlag_Get(FLAG_OSSUARY_REGISTER_READ) ||
            !GameFlag_Get(FLAG_OSSUARY_WEST_READ) || !GameFlag_Get(FLAG_OSSUARY_EAST_READ)) {
   FieldMessage_Show(MsgWeyardOssuaryGuardianNeed,1);
 } else if (!gFieldWork->encounter && gFieldWork->mode == ACTOR_SYSTEM_MAP && !GameFlag_Get(FLAG_LINK_BATTLE)) {
   Event_SetMessageId(MsgWeyardOssuaryGuardianChoice);
   Event_OpenMessage(ACTOR_PARTY_LEADER,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
     oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
     Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_OSSUARY_GUARDIAN,0);
     if (gFieldWork->encounter == FORMATION_OSSUARY_GUARDIAN) {
       gSaveBlock.special=(u16)(s32)&ResourceId_SolSanctumBackdrop;
       gSaveBlock.sequenceResult=0;
       GameFlag_Set(FLAG_OSSUARY_GUARDIAN_PENDING);
       Event_SetAfterBattleDestination((s32)&SceneId_OssuaryVault,2);
       Event_SetDefeatDestination(-1,-1);
       Battle_SetType(BATTLE_TYPE_SCRIPTED);
     } else {
       gFieldWork->encounter=0; gSaveBlock.special=oldSpecial; gSaveBlock.battleMusic=oldMusic;
     }
   }
 }
 Event_End();
}
/* The two revealed marks are sufficient. Retain compared saves. */
static s32 OssuaryVigilMarksReady(void) {
 return GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_COMPARED) ||
        (GameFlag_Get(FLAG_OSSUARY_WEST_IMPRESSION) &&
         GameFlag_Get(FLAG_OSSUARY_EAST_IMPRESSION));
}
static void OssuaryVigilReward(void) {
 if (!OssuaryVigilMarksReady() ||
     !GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) ||
     GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED)) return;
 Event_Start();
 if (PartyInventory_Add(ITEM_VIGIL_RING)==-1)
   FieldMessage_Show(MsgWeyardOssuaryVigilFull,1);
 else {
   GameFlag_Set(FLAG_OSSUARY_VIGIL_CLAIMED);
   FieldMessage_Show(MsgWeyardOssuaryVigilRing,1);
 }
 Event_End();
}
/* Keep the earned flag and existing reward; direct the party to the actual crypt. */
static void OssuaryVigilHint(void) {
 if (!OssuaryVigilMarksReady() ||
     !GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) ||
     GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED)) return;
 Event_Start(); FieldMessage_Show(MsgWeyardOssuaryCryptHint,1); Event_End();
}
static void OssuaryRegisterWithImpressions(void) {
 OssuaryRegister();
 /* Preserve the existing downstream clerk reward while the merged family
  * story is being integrated. Revealing both marks replaces copying. */
 if (OssuaryVigilMarksReady() &&
     GameFlag_Get(FLAG_OSSUARY_WEST_READ) &&
     GameFlag_Get(FLAG_OSSUARY_EAST_READ))
   GameFlag_Set(FLAG_OSSUARY_IMPRESSIONS_COMPARED);
 OssuaryVigilHint();
}
static void OssuaryNamelessCrypt(void) {
 if (OssuaryVigilMarksReady() &&
     GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) &&
     !GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED)) {
   OssuaryVigilReward();
   return;
 }
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED))
   FieldMessage_Show(MsgWeyardOssuaryCryptEmpty,1);
 else if (OssuaryVigilMarksReady())
   FieldMessage_Show(MsgWeyardOssuaryCryptGuarded,1);
 else FieldMessage_Show(MsgWeyardOssuaryNamelessCrypt,1);
 Event_End();
}
static void OssuarySealedGrave(void) {
 Event_Start();
 FieldMessage_Show(MsgWeyardOssuarySealedGrave,1);
 Event_End();
}
static const struct Trigger ossuaryVaultTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(OssuaryMemorial)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(OssuaryGuardian)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(OssuaryRegisterWithImpressions)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT(OssuaryNamelessCrypt)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),57,CONDITION_ALWAYS,EVENT(OssuarySealedGrave)},
 {TRIGGERS_END}};

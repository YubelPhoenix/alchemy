// Demo build only. This entry point is used on New Game and after each fight.
void Party_StartChildhood(void) {
  static const u8 elements[4] = {0, 2, 3, 1};
  static const u16 stats[4][6] = {
    {313,108,165,62,143,3}, {362,107,135,80,111,2},
    {244,161,114,58,181,4}, {289,153,117,61,140,5}
  };
  static const u16 gear[4][7] = {
    {521,596,636,663,6326,2234,2237}, {518,594,635,664,6326,2234,2237},
    {575,624,654,682,6326,2234,2237}, {576,625,653,683,6326,2234,2237}
  };
  s32 id, i;
  GameFlag_Clear(FLAG_CHILDHOOD);
  GameFlag_Clear(FLAG_ISAAC_WEARS_TUNIC);
  GameFlag_Set(FLAG_DARK_SARAH_STAGE_BIT0);
  GameFlag_Set(FLAG_DARK_SARAH_STAGE_BIT1);
  gSaveBlock.leaderActorId = ISAAC;
  for (i = 0; i < sizeof(gSaveBlock.djinnRecovery); ++i)
    gSaveBlock.djinnRecovery[i] = 0;
  for (id = 0; id < 4; ++id) {
    struct Unit *u = Unit_Get(id);
    Party_AddMember(id);
    u->level = 35;
    u->experience = Unit_GetExperienceForLevel(id, 35);
    u->baseHp = stats[id][0];
    u->basePp = stats[id][1];
    u->baseAttack = stats[id][2];
    u->baseDefense = stats[id][3];
    u->baseAgility = stats[id][4];
    u->baseLuck = stats[id][5];
    for (i = 0; i < INVENTORY_SLOTS; ++i)
      u->inventory[i] = i < 7 ? gear[id][i] : 0;
    for (i = 0; i < 4; ++i) {
      u->djinnHeld[i] = u->djinnSet[i] = i == elements[id] ? 511 : 0;
      u->djinnHeldCounts[i] = u->djinnSetCounts[i] = i == elements[id] ? 9 : 0;
    }
    Unit_UpdateClass(id);
    Unit_Calculate(id);
  }
  Party_RestoreHpPp(1);
}

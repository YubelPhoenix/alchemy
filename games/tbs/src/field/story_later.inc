/* What people in the towns say later on, once something the party did has changed things for them (30 December 2026). A line that a person has
 * always said is looked up here just before it is shown (overworld/triggers.c); the first row whose flag is set answers. */
static const struct { s32 flag, old, now; } sLater[] = {
    /* Nereth has seen its sun */
    {FLAG_SUN_SEEN, MsgBerthGirl, MsgLaterBerthGirl}, {FLAG_SUN_SEEN, MsgBerthGirlAfter, MsgLaterBerthGirl},
    {FLAG_SUN_SEEN, MsgBerthBoatmanAfter, MsgLaterBerthBoatman}, {FLAG_SUN_SEEN, MsgBerthYoungAfter, MsgLaterBerthYoung},
    {FLAG_SUN_SEEN, MsgBerthMother, MsgLaterBerthMother}, {FLAG_SUN_SEEN, MsgBerthMotherAfter, MsgLaterBerthMother},
    {FLAG_SUN_SEEN, MsgShoalCart, MsgLaterShoalCart}, {FLAG_SUN_SEEN, MsgTakenCartLamps, MsgLaterShoalCart},
    {FLAG_SUN_SEEN, MsgShoalWoman, MsgLaterShoalWoman}, {FLAG_SUN_SEEN, MsgTessWomanLamps, MsgLaterShoalWoman},
    {FLAG_SUN_SEEN, MsgShoalBoy, MsgLaterShoalBoy}, {FLAG_SUN_SEEN, MsgTessPimDoll, MsgLaterShoalBoy},
    {FLAG_SUN_SEEN, MsgQuayGrandmother, MsgLaterQuayGrandmother}, {FLAG_SUN_SEEN, MsgQuayGirl, MsgLaterQuayGirl},
    {FLAG_SUN_SEEN, MsgMireGirl, MsgLaterMireGirl}, {FLAG_SUN_SEEN, MsgAfterRaker, MsgLaterRaker}, {FLAG_SUN_SEEN, MsgAfterRakerWoman, MsgLaterRakerWoman},
    {FLAG_SUN_SEEN, MsgVeylanFirstKeeper, MsgLaterVeylanKeeper},
    {FLAG_SUN_SEEN, MsgEldermereEldermereResidential1, MsgLaterElderSister}, {FLAG_SUN_SEEN, MsgEldermereEldermereIn02, MsgLaterElderCoats},
    {FLAG_SUN_SEEN, MsgCaerVarethCaerVarethResidential0, MsgLaterVarethFlowers}, {FLAG_SUN_SEEN, MsgCaerVarethCaerVarethResidential3, MsgLaterVarethSing},
    {FLAG_SUN_SEEN, MsgCaerVarethCaerVarethCommercial7, MsgLaterVarethSon}, {FLAG_SUN_SEEN, MsgCaerVarethCaerVarethIn01, MsgLaterVarethHusband},
    /* the drains of the Reach are open */
    {FLAG_REACH_DRAINED, MsgQuayFisher, MsgLaterQuayFisher},
    /* Eldermere has its grain again */
    {FLAG_ELDERMERE_LEVY_RESOLVED, MsgEldermereEldermereResidential0, MsgLaterElderResidential}, {FLAG_ELDERMERE_LEVY_RESOLVED, MsgEldermereEldermereCommercial2, MsgLaterElderCart},
    {FLAG_ELDERMERE_LEVY_RESOLVED, MsgEldermereEldermereMaritime4, MsgLaterElderMiller}, {FLAG_ELDERMERE_LEVY_RESOLVED, MsgEldermereEldermereMaritime5, MsgLaterElderSeed},
    {FLAG_ELDERMERE_LEVY_RESOLVED, MsgEldermereEldermereIn06, MsgLaterElderBells}, {FLAG_ELDERMERE_LEVY_RESOLVED, MsgCaerVarethCaerVarethCommercial4, MsgLaterVarethNeighbor},
    /* the steward has run, and the court sits by itself */
    {FLAG_OFFICE_REPORTED, MsgEldermereEldermereIn01, MsgLaterElderDeed}, {FLAG_OFFICE_REPORTED, MsgCaerVarethCaerVarethResidential2, MsgLaterVarethThrone},
    {FLAG_OFFICE_REPORTED, MsgCaerVarethCaerVarethCommercial5, MsgLaterVarethGate}, {FLAG_OFFICE_REPORTED, MsgCaerVarethCaerVarethIn04, MsgLaterVarethBanner},
};
s32 Story_WhatTheySay(s32 message) {
  u32 i;

  for (i = 0; i < sizeof(sLater) / sizeof(sLater[0]); i++)
    if (sLater[i].old == message && GameFlag_GetFar(sLater[i].flag))
      return sLater[i].now;
  return message;
}

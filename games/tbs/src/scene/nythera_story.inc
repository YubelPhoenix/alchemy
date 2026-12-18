/* R562 preview: approved Nythera lore, existing memorial and meeting house.
 * No new map assets or puzzle flags are changed. */
static void Nythera_StorySay(s32 actor, s32 message) {
    Event_SetMessageId(message);
    Event_ShowMessageAndWait(actor, 0);
}
static void Nythera_TalkLampkeeper(void) {
    Event_Start();
    if (GameFlag_Get(FLAG_NYTHERA_CONTAINED)) {
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryCalm);
    } else {
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryVerse);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryLamps);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryWord);
    }
    if (!GameFlag_Get(FLAG_NYTHERA_LORE_HEARD)) {
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryQuestion);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryListener);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryListener2);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStorySong);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryBorn);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryPeople);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryNight);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryNames);
        GameFlag_Set(FLAG_NYTHERA_LORE_HEARD);
    }
    if (!GameFlag_Get(FLAG_NYTHERA_CONTAINED) && !GameFlag_Get(FLAG_NYTHERA_JEZERA_TALKED)) {
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryRed);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryLast);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryLast2);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryName);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryNameless);
    }
    if (GameFlag_Get(FLAG_NYTHERA_CONTAINED) && !GameFlag_Get(FLAG_NYTHERA_LAMP_END)) {
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryGuilt);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryIntent);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryNo);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryRemember);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryAge);
    Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryAge2);
        GameFlag_Set(FLAG_NYTHERA_LAMP_END);
    }
    Event_End();
}
static void Nythera_TalkJezera(void) {
    Event_Start();
    if (GameFlag_Get(FLAG_NYTHERA_CONTAINED)) {
        if (!GameFlag_Get(FLAG_NYTHERA_JEZERA_TALKED)) {
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryLegacyAsk);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryLegacyAnswer);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryLegacyAnswer2);
            GameFlag_Set(FLAG_NYTHERA_JEZERA_TALKED);
        }
        if (!GameFlag_Get(FLAG_NYTHERA_JEZERA_END)) {
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryQuiet);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStorySorry);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStorySilence);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryRisk);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryHadTo);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryIrritating);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryFollow);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryWalking);
            GameFlag_Set(FLAG_NYTHERA_JEZERA_END);
        } else {
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryAfter);
        }
    } else if (!GameFlag_Get(FLAG_NYTHERA_JEZERA_TALKED)) {
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryWalk);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryAttack);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryRetort);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryDemand);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryMountain);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryFour);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryAleph);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryLie);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryWomen);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryWise);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryTrue);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryTrue2);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryStop);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryPulse);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryHeart);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryVirtue);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryHelp);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryStrangers);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryMatter);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryDoor);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryOpinion);
        GameFlag_Set(FLAG_NYTHERA_JEZERA_TALKED);
    } else {
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryReminder);
    }
    Event_End();
}

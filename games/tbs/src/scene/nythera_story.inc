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
    if (GameFlag_Get(FLAG_NYTHERA_CONTAINED)) {
        /* Legacy LAMP_END means both exchanges were already shown. */
        s32 showAge = !GameFlag_Get(FLAG_NYTHERA_LAMP_END) &&
                      !GameFlag_Get(FLAG_NYTHERA_LAMP_AGE_HEARD);
        /* Either completed Jezera conversation establishes the eruption link. */
        if (GameFlag_Get(FLAG_NYTHERA_JEZERA_TALKED) &&
            !GameFlag_Get(FLAG_NYTHERA_LAMP_END)) {
            Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryGuilt);
            Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryIntent);
            Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryNo);
            Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryRemember);
            GameFlag_Set(FLAG_NYTHERA_LAMP_END);
        }
        if (showAge) {
            Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryAge);
            Nythera_StorySay(ACTOR_FIRST_PLACED, MsgNytheraStoryAge2);
            GameFlag_Set(FLAG_NYTHERA_LAMP_AGE_HEARD);
        }
    }
    Event_End();
}
#define JEZERA_DUEL_RETURN 8
/* R659: an optional duel, offered after her reveal until it is won once.
 * Losing costs nothing but pride: the party wakes beside her. */
static void Nythera_OfferJezeraDuel(void) {
    s16 oldSpecial, oldMusic;
    if (gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
        GameFlag_Get(FLAG_LINK_BATTLE)) return;
    Event_SetMessageId(MsgJezeraDuelOffer);
    Event_OpenMessage(ACTOR_FIRST_PLACED + 9, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
        Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgJezeraDuelDecline);
        return;
    }
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgJezeraDuelAccept);
    oldSpecial = gSaveBlock.special;
    oldMusic = gSaveBlock.battleMusic;
    Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_JEZERA, 0);
    if (gFieldWork->encounter == FORMATION_JEZERA) {
        gSaveBlock.battleMusic = MUS_BOSS_BATTLE;
        gSaveBlock.special = (u16)(s32)&ResourceId_MogallForestBackdrop;
        gSaveBlock.sequenceResult = 0;
        GameFlag_Set(FLAG_JEZERA_DUEL_PENDING);
        Event_SetAfterBattleDestination((s32)&SceneId_NorthroadMoonlightVillage, JEZERA_DUEL_RETURN);
        Event_SetDefeatDestination((s32)&SceneId_NorthroadMoonlightVillage, JEZERA_DUEL_RETURN);
        Battle_SetType(BATTLE_TYPE_SCRIPTED);
    } else {
        gFieldWork->encounter = 0;
        gSaveBlock.special = oldSpecial;
        gSaveBlock.battleMusic = oldMusic;
    }
}
static void Nythera_AfterJezeraDuel(void) {
    s32 pending = GameFlag_Get(FLAG_JEZERA_DUEL_PENDING), i;
    GameFlag_Clear(FLAG_JEZERA_DUEL_PENDING);
    if (!pending || GameFlag_Get(FLAG_KEEP_PARTY_POSITION) ||
        gSaveBlock.entrance != JEZERA_DUEL_RETURN) return;
    if (gSaveBlock.sequenceResult != 1 && gSaveBlock.sequenceResult != -1) return;
    Event_Start();
    Actor_FaceActor(ACTOR_FIRST_PLACED + 9, ACTOR_PARTY_LEADER, 0);
    if (gSaveBlock.sequenceResult == 1) {
        GameFlag_Set(FLAG_JEZERA_DUEL_WON);
    } else {
        for (i = ISAAC; i <= MIA; i++) {
            struct Unit *unit = Unit_Get(i);
            unit->hp = unit->hpMax;
            unit->pp = unit->ppMax;
            Unit_UpdateGauges(unit);
        }
    }
    Event_StartScreenTransition();
    Event_WaitTransitionFrames();
    if (gSaveBlock.sequenceResult == 1) {
        Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgJezeraDuelWon);
        Nythera_StorySay(ACTOR_PARTY_LEADER, MsgJezeraDuelWonIsaac);
        Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgJezeraDuelWonEnd);
    } else {
        Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgJezeraDuelLost);
    }
    Event_End();
}
static void Nythera_TalkJezera(void) {
    Event_Start();
    Actor_FaceActor(ACTOR_FIRST_PLACED + 9, ACTOR_PARTY_LEADER, 8);
    if (GameFlag_Get(FLAG_NYTHERA_CONTAINED)) {
        if (!GameFlag_Get(FLAG_NYTHERA_JEZERA_END)) {
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryLegacyAsk);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryLegacyAnswer);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryLegacyAnswer2);
            GameFlag_Set(FLAG_NYTHERA_JEZERA_TALKED);
            Actor_ShowEmote(ACTOR_FIRST_PLACED + 9, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 20);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryQuiet);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStorySorry);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStorySilence);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryRisk);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryHadTo);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryIrritating);
    Nythera_StorySay(ACTOR_PARTY_LEADER, MsgNytheraStoryFollow);
    Nythera_StorySay(ACTOR_FIRST_PLACED + 9, MsgNytheraStoryWalking);
            GameFlag_Set(FLAG_NYTHERA_JEZERA_END);
        } else if (!GameFlag_Get(FLAG_JEZERA_DUEL_WON)) {
            Nythera_OfferJezeraDuel();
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

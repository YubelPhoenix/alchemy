#include "unit/overworld/battle_cue.h"
#include "types.h"

/// Battle music: each song as 0x8000 | song, followed by the encounters that
/// use it as (zone << 4) + slot, ended by 0 (Encounter_SelectBattleMusic).
/// The songs are MUS_FUSION_DRAGON_BATTLE, MUS_SATUROS_AND_MENARDI_BATTLE,
/// MUS_BOSS_BATTLE, MUS_COLOSSO_BATTLE, MUS_SATUROS_BATTLE and MUS_BATTLE.
/// MUS_BATTLE is listed last with no encounters: a key the list does not hold,
/// such as the Djinni battles' 0, ends the search with it, so it is every other
/// battle's music. (Heart, ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI slot 3, takes the
/// Fusion Dragon music and Ondra, slot 2, the Saturos and Menardi music; the Vengeful Wraith,
/// ENCOUNTER_ZONE_UMBRAL_KARIS slot 0, the Fusion Dragon music too; Menardi Atropos, zone 108 slot 0, also uses it.) Link battles skip the list and take SONG_KEEP_BGM.
const u16 gEncounter_BattleMusic[45] = {
    0x8036, 0x0620, 0x0693, 0x0694, 0x0695, 0x0696, 0x06b0, 0x06c0, 0x8035, 0x0621, 0x0545, 0x0692, 0x8034, 0x0240, 0x0351, 0x0353,
    0x0355, 0x03e3, 0x0624, 0x0626, 0x0627, 0x03f0, 0x03f1, 0x03f2, 0x03f3,
    0x0540, 0x0541, 0x0542, 0x0543, 0x0544, 0x06e0, 0x804c, 0x0480, 0x0481, 0x0482,
    0x0483, 0x0484, 0x0485, 0x8033, 0x00c4, 0x0242,
    // MUS_AJA_BATTLE (15), zone 109 slot 0. Keep default last.
    0x800f, 0x06d0, 0x8032, 0x0000,
};

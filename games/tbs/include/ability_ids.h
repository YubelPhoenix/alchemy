#ifndef ALCHEMY_ABILITY_IDS_H
#define ALCHEMY_ABILITY_IDS_H

/// @file
/// Ability numbers, named from the English release.

/// Ability numbers. Each ability's name is the message MsgAbilityName plus its
/// number, as abilities.c's last column gives it.
enum AbilityId {
  ABILITY_ATTACK = 0x01,
  ABILITY_QUAKE = 0x03,
  ABILITY_EARTHQUAKE = 0x04,
  ABILITY_GAIA = 0x09,
  ABILITY_GROWTH = 0x0c,
  ABILITY_FROST = 0x18,
  ABILITY_DOUSE = 0x21,
  ABILITY_SPASM = 0x1ea, ///< Cistern Beast warning; native self-heal animation.
  ABILITY_WHIRLWIND = 0x4e,
  ABILITY_AURA = 0x57, ///< Another Vale: native TLA healing series
  ABILITY_HEALING_AURA = 0x58,
  ABILITY_COOL_AURA = 0x59,
  ABILITY_PLY = 0x5d,
  ABILITY_PSY_DRAIN = 0x7e, ///< Psynergy that costs no PP
  ABILITY_MOVE = 0x8c,
  ABILITY_MIND_READ = 0x8d,
  ABILITY_FORCE = 0x8e,
  ABILITY_LIFT = 0x8f,
  ABILITY_REVEAL = 0x90,
  ABILITY_HALT = 0x91,
  ABILITY_CLOAK = 0x92,
  ABILITY_CARRY = 0x93,
  ABILITY_CATCH = 0x94,
  ABILITY_RETREAT = 0x95,
  ABILITY_AVOID = 0x96,
  /// Rolls its hit as it is planned.
  ABILITY_ANNIHILATION = 0xb2,
  ABILITY_VENGEANCE = 0xd1,
  ABILITY_DROWN = 0xdb,
  /// The first of the enemy abilities BattleTurn_Build announces in
  /// their own words; the others run from ABILITY_SONIC_WAVE to
  /// ABILITY_SEARCH_FOR_HELP.
  ABILITY_HEAT_MIRAGE = 0xe0,
  /// The stat items' abilities, each raising one base stat for good (the item
  /// menu's use).
  ABILITY_POWER_BREAD = 0x104,
  ABILITY_COOKIE = 0x105,
  ABILITY_APPLE = 0x106,
  ABILITY_HARD_NUT = 0x107,
  ABILITY_MINT = 0x108,
  ABILITY_LUCKY_PEPPER = 0x109,
  /// The first Djinni's ability: Djinni n of element e has ability
  /// ABILITY_DJINNI_FIRST + e * DJINN_PER_ELEMENT + n, djinn_table.c's ability
  /// column, whose name is the Djinni's.
  ABILITY_DJINNI_FIRST = 0x12c,
  ABILITY_DJINNI_ROOT = ABILITY_DJINNI_FIRST + 8, ///< its healing has its own words
  /// The summons: four to an element, in the order of their Djinn costs, each
  /// element's six ids apart.
  ABILITY_VENUS = 0x17c,
  ABILITY_RAMSES = 0x17d,
  ABILITY_CYBELE = 0x17e,
  ABILITY_JUDGMENT = 0x17f,
  ABILITY_MERCURY = 0x182,
  ABILITY_NEREID = 0x183,
  ABILITY_NEPTUNE = 0x184,
  ABILITY_BOREAS = 0x185,
  ABILITY_MARS = 0x188,
  ABILITY_KIRIN = 0x189,
  ABILITY_TIAMAT = 0x18a,
  ABILITY_METEOR = 0x18b,
  ABILITY_JUPITER = 0x18e,
  ABILITY_ATALANTA = 0x18f,
  ABILITY_PROCNE = 0x190,
  ABILITY_THOR = 0x191,
  /// Power 5: the second Bat row's (enemies.c).
  ABILITY_SONIC_WAVE = 0x1b3,
  /// Power 45 against the Bat's 5: the Rabid Bat's, the Clay Gargoyle's,
  /// the Ant Lion's and the Roach's.
  /// ★ Named from the game: "Sonic Wave" (MsgDjinnName)
  ABILITY_SONIC_WAVE_STRONG = 0x1b4,
  ABILITY_SHRIEK = 0x1b5,
  ABILITY_BANSHEE_HOWL = 0x1b6,
  ABILITY_CRAZY_VOICE = 0x1b7,
  ABILITY_WAR_CRY = 0x1b8,
  ABILITY_WICKED_HOWL = 0x1b9,
  ABILITY_WING_BEAT = 0x1ba,
  ABILITY_WING_FLUTTER = 0x1bb,
  ABILITY_WING_STROKE = 0x1bc,
  ABILITY_ROTTEN_BLOOD = 0x1d8,
  ABILITY_HEARTRENDER = 0x1e8,
  ABILITY_DECOMPOSE = 0x1ec,
  ABILITY_WORMS = 0x1ee,
  ABILITY_BERSERK = 0x1ef,
  ABILITY_CONTAIN = 0x1f3,
  ABILITY_THREATEN = 0x1f4,
  ABILITY_TREMBLE = 0x1f5,
  /// An enemy that splits itself in two. Its message: "attempts to divide".
  ABILITY_SPEED_SURGE = 0x1f7,
  ABILITY_ALLY_SEARCH = 0x1f8,
  ABILITY_SEARCH_FOR_HELP = 0x1fc,
  /// What an enemy with nothing it can use commands.
  ABILITY_CANT_USE = 0x1fd,
  /// The last row of gAbilityStaging.
  ABILITY_DRAIN_FANG = 0x204,
  ABILITY_SEVERE_BLOW = 0x205,
  /// The last row of abilities.c and gAbilityAnimations.
  ABILITY_THRASH = 0x206,
  ABILITY_GOTTERKANONE = 0x207,
  /// The Mystery Leader's other attacks (Ashfall), in her eight slots'
  /// order after Gotterkanone. Each is named by the message after
  /// MsgGotterkanoneName at the same distance as from ABILITY_GOTTERKANONE.
  ABILITY_EX_GOTTERKANONE = 0x208,
  ABILITY_RANSNETZ = 0x209,
  ABILITY_PERFECTI_EXPLOSION = 0x20a,
  ABILITY_P_VORTEX = 0x20b,
  ABILITY_GLEPNIR = 0x20c,
  ABILITY_STERNBRECHER = 0x20d,
  ABILITY_P_STORM = 0x20e,
  /// Kaiserdammerung as "???" casts it in Ashfall: an empty Psynergy slot, so it is
  /// staged as a summon (her figure in Judgment's sequence).
  ABILITY_P_STORM_SUMMON = 0x8a,
  /// Falling Wind (Ashfall), Mia's two-part move: its storm on the enemies,
  /// then its revive (ABILITY_FALLING_WIND_REVIVE), which follows it
  /// (FallingWind_RunAfterAction) and nobody learns.
  ABILITY_FALLING_WIND = 0x89,
  ABILITY_FALLING_WIND_REVIVE = 0x8b,
  /// Outer Space (Ashfall): Heart's stronger version, her revenge on Matthew
  /// (an empty Psynergy slot). It hits harder than Outer Space and hardest on
  /// Isaac, who has Matthew's face (target_exec.c).
  ABILITY_HEART_OUTER_SPACE = 0x97,
  ABILITY_HEALING_GUST = 0x98, ///< Karis's battle-only Jupiter heal
  ABILITY_ASURA = 0xec, ///< the Kikuichimonji's unleash
  /// The last of the Mystery Leader's attacks.
  ABILITY_MYSTERY_LAST = ABILITY_P_STORM,
  /// Sarah's pike techniques (Ashfall): physical, no PP, so she can use
  /// them; named by the messages from MsgSarahTechniqueName on, in order.
  ABILITY_PIERCING_THRUST = 0x20f,
  ABILITY_HAFT_STRIKE = 0x210,
  ABILITY_DISARM = 0x211,
  ABILITY_SWEEPING_ARC = 0x212,
  ABILITY_VAULTING_STRIKE = 0x213,
  /// The last row of abilities.c and gAbilityAnimations.
  ABILITY_AJA_WIND_BREAK = 0x214,
  ABILITY_AJA_DARK_CLAW = 0x215,
  ABILITY_AJA_FLAME_FINISHER = 0x216,
  ABILITY_AJA_FIRE_SLASH_2 = 0x217,
  ABILITY_AJA_SHOCKWAVE = 0x218,
  ABILITY_AJA_TORNADO_SLASHER = 0x219,
  ABILITY_AJA_WIND_ARC = 0x21a,
  ABILITY_AJA_FLARE_COMBO = 0x21b,
  /// Nereth's enemies (Ashfall), named by the messages from MsgBelowMoveName on, in order.
  ABILITY_VEYRA_MOON_CUT = 0x21c,
  ABILITY_VEYRA_SILENCE = 0x21d,
  ABILITY_VEYRA_CRESCENT = 0x21e,
  ABILITY_VEYRA_LAST_LIGHT = 0x21f,
  ABILITY_HEADSMAN_VERDICT = 0x220,
  ABILITY_HEADSMAN_EXECUTION = 0x221,
  ABILITY_RAPTOR_GORE = 0x222,
  ABILITY_RAPTOR_EMBER_RUSH = 0x223,
  ABILITY_WOLF_DUSK_HOWL = 0x224,
  ABILITY_WOLF_PACK_BITE = 0x225,
  ABILITY_WYVERN_ROOF_DIVE = 0x226,
  ABILITY_WYVERN_PALE_BREATH = 0x227,
  ABILITY_DEATH_GRAVE_WHISPER = 0x228,
  ABILITY_DEATH_SNUFF = 0x229,
  ABILITY_ARMY_SHIELD_LINE = 0x22a,
  ABILITY_ARMY_LONG_SPEAR = 0x22b,
  ABILITY_ARMOR_EMPTY_BLOW = 0x22c,
  ABILITY_SENTINEL_DECREE = 0x22d,
  ABILITY_SENTINEL_TOMB_GATE = 0x22e,
  ABILITY_WRECKER_BOARDING_HOOK = 0x22f,
  ABILITY_WRECKER_FALSE_LIGHT = 0x230,
  ABILITY_REEFBACK_HULL_BREAKER = 0x231,
  ABILITY_REEFBACK_BLACK_TIDE = 0x232,
  ABILITY_JELLY_LAMP_STING = 0x233,
  ABILITY_CORVUS_TAKE_A_NAME = 0x234,
  ABILITY_CORVUS_ONE_GOES = 0x235,
  ABILITY_CORVUS_KIND_LETTER = 0x236,
  ABILITY_CORVUS_SALT_AND_SEA = 0x237,
  ABILITY_WARDEN_LONG_RAKE = 0x238,
  ABILITY_WARDEN_HOLD_THE_WALL = 0x239,
  ABILITY_MAELIS_QUIET_KNIFE = 0x23a,
  ABILITY_MAELIS_SEALED_ORDER = 0x23b,
  ABILITY_MAELIS_WINTER_TAX = 0x23c,
  ABILITY_MAELIS_SHUT_THE_GATES = 0x23d,
  ABILITY_VAELEN_CROWN_OF_RAYS = 0x23e,
  ABILITY_VAELEN_NO_ROOM_FOR_YOU = 0x23f,
  ABILITY_VAELEN_LEFT_BEHIND = 0x240,
  ABILITY_VAELEN_MY_CHOSEN_FEW = 0x241,
  // The unleashes of the weapons found in Nereth.
  ABILITY_UNDYING_GRUDGE = 0x242,
  ABILITY_WEIGHT_OF_GUILT = 0x243,
  ABILITY_THREAD_OF_LIFE = 0x244,
  ABILITY_SALTMAW_BRINE_BREATH = 0x245, ///< its three, among the weapons' calls (turn.c)
  ABILITY_SALTMAW_BEAR_DOWN = 0x246,
  ABILITY_SALTMAW_SALT_OVER = 0x247,
  ABILITY_DRESK_BACK_TO_WORK = 0x248, ///< Dresk's two and his keepers' one
  ABILITY_DRESK_OPEN_THE_SLUICE = 0x249,
  ABILITY_KEEPER_BORE = 0x24a,
  ABILITY_LAST_FARE = 0x24b, ///< the Ferryman's Mace's: Charon
  ABILITY_MOTH_LAMP_DIVE = 0x24c, ///< the Lamp Moth's three
  ABILITY_MOTH_WING_DUST = 0x24d,
  ABILITY_MOTH_LIGHTS_OUT = 0x24e,
  ABILITY_ACHLYS_CLOSE_RANKS = 0x24f, ///< Vaelen's guard (boss_ai.c): Achlys four, Lethe three, Nemesis four
  ABILITY_ACHLYS_TREASON = 0x250,
  ABILITY_ACHLYS_CULL = 0x251,
  ABILITY_ACHLYS_ON_YOUR_FEET = 0x252,
  ABILITY_LETHE_TWIN_CUT = 0x253,
  ABILITY_LETHE_RED_WHEEL = 0x254,
  ABILITY_LETHE_HAMSTRING = 0x255,
  ABILITY_NEMESIS_BLACK_OATH = 0x256,
  ABILITY_NEMESIS_BLOOD_PRICE = 0x257,
  ABILITY_NEMESIS_DARK_TIDE = 0x258,
  ABILITY_NEMESIS_LAST_RITES = 0x259,
  ABILITY_SOLDIER_SURROUND = 0x25a, ///< the king's soldiers' two (boss_ai.c)
  ABILITY_SOLDIER_KINGS_ORDER = 0x25b,
  ABILITY_MAKARIA_STILL_HEART = 0x25c, ///< the four of Namaris, four each (namaris_four.c)
  ABILITY_MAKARIA_LAST_MEASURE = 0x25d,
  ABILITY_MAKARIA_MERCY_MARK = 0x25e,
  ABILITY_MAKARIA_FINAL_MERCY = 0x25f,
  ABILITY_KERES_FIRST_LIGHT = 0x260,
  ABILITY_KERES_CROSSWIND = 0x261,
  ABILITY_KERES_SET_SPEAR = 0x262,
  ABILITY_KERES_FATAL_PURSUIT = 0x263,
  ABILITY_MELINOE_BORROWED_LIGHT = 0x264,
  ABILITY_MELINOE_FALSE_DAWN = 0x265,
  ABILITY_MELINOE_ECHO = 0x266,
  ABILITY_MELINOE_PHANTOM_REQUIEM = 0x267,
  ABILITY_ALECTO_RED_REPRISAL = 0x268,
  ABILITY_ALECTO_BLOOD_SPARK = 0x269,
  ABILITY_ALECTO_RAISE_BLADE = 0x26a,
  ABILITY_ALECTO_CRIMSON_JUDGMENT = 0x26b,
  ABILITY_BOND = 153, ///< Isaac's; in an empty row, for a learned move's number is below 512
  ABILITY_UNDERTOW_THREE_JAWS = 0x26c, ///< the Undertow Cisterns: Undertow seven, and one each (namaris_four.c)
  ABILITY_UNDERTOW_DRAG_UNDER = 0x26d,
  ABILITY_UNDERTOW_BLACK_SPRAY = 0x26e,
  ABILITY_UNDERTOW_COIL = 0x26f,
  ABILITY_UNDERTOW_GROW_BACK = 0x270,
  ABILITY_UNDERTOW_RISING_WATER = 0x271,
  ABILITY_UNDERTOW_FLOOD = 0x272,
  ABILITY_URCHIN_SPINE_BURST = 0x273,
  ABILITY_CRAB_SLUICE_GRIP = 0x274,
  ABILITY_SNAIL_PIPE_WATER = 0x275,
  ABILITY_HERON_SKIM = 0x276, ///< the Cascade Grotto
  ABILITY_MAW_GULP = 0x277,
  ABILITY_CART_SLAM = 0x278, ///< Wheelback, the first hunt
  ABILITY_SPILT_GRAIN = 0x279,
  ABILITY_CLAW_SNAP = 0x27a,
  ABILITY_SIDELONG = 0x27b,
  ABILITY_TRAMPLE = 0x27c,
  ABILITY_APE_ROCKFALL = 0x27d, ///< Ropewalk Canyon
  ABILITY_TRUNK_ROOT_GRIP = 0x27e,
  ABILITY_JACKAL_HAMSTRING = 0x27f, ///< Namaris
  ABILITY_VULTURE_COLD_FEATHERS,
  ABILITY_IMP_BARBED_SNARE,
  ABILITY_KNIGHT_HUSH,
  ABILITY_SCORPION_SLAG_STING,
  ABILITY_STOKER_OPEN_FURNACE,
  ABILITY_JACKAL_HOWL,
  ABILITY_VULTURE_PICK_CLEAN,
  ABILITY_IMP_THORN_DUST,
  ABILITY_KNIGHT_SHIELD_WALL,
  ABILITY_SCORPION_CLAW_LOCK,
  ABILITY_STOKER_STOKE,
  ABILITY_ORB_DIM = 0x28b, ///< the older dungeons
  ABILITY_ORB_COLD_SPARK,
  ABILITY_SPRITE_LULLABY,
  ABILITY_SPRITE_PINPRICK,
  ABILITY_BEETLE_RUST,
  ABILITY_BEETLE_SCUTTLE,
  ABILITY_DRAKE_FOUL_SPRAY,
  ABILITY_DRAKE_DIVE,
  ABILITY_MOLE_LAMP,
  ABILITY_MOLE_CAVE_IN,
  ABILITY_DUST_STING,
  ABILITY_DUST_DIG_IN,
  ABILITY_HAWK_NOON,
  ABILITY_HAWK_STOOP,
  ABILITY_KEEPER_KNEEL,
  ABILITY_KEEPER_FOUR_KNIVES,
  ABILITY_FIEND_OLD_FIRE,
  ABILITY_FIEND_BROKEN_OATH,
  ABILITY_IMP_SNATCH = 0x29d, ///< battle/pressure.c
  ABILITY_HAWK_CIRCLE,
  ABILITY_HEADSMAN_RAISE_AXE,
  ABILITY_ARMOR_ON_GUARD,
  ABILITY_LAST = ABILITY_ARMOR_ON_GUARD
};

#endif

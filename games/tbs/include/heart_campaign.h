#ifndef ALCHEMY_HEART_CAMPAIGN_H
#define ALCHEMY_HEART_CAMPAIGN_H
/* Distinct campaign variant. Do not repurpose rows 101 or 165. */
#define ENEMY_ROW_HEART_CAMPAIGN 169
#define FORMATION_RIFT_PAIR 389
#define FORMATION_HEART_CAMPAIGN 393
/* Separate Lalivero campaign variant; original Kegare row 104 stays intact. */
#define ENEMY_ROW_KEGARE_CAMPAIGN 170
#define FORMATION_KEGARE_CAMPAIGN 394
/* Road-to-Babi campaign test; keep original row 164 and Rift row 152. */
#define ENEMY_ROW_MYSTERY_CAMPAIGN 171
#define FORMATION_MYSTERY_CAMPAIGN 395
/* Pass 53 detached prototype; not a production allocation. */
#define ENEMY_ROW_SURVEY_GOLEM 172
#define FORMATION_SURVEY_GOLEM 396
/* Pass 154 early optional barricade ambush; no existing formation changes. */
#define FORMATION_ASH_BARRICADE_AMBUSH 397
/* Altin guardian remnants: scripted candidate only. */
#define FORMATION_ALTIN_REMNANTS 398
#define FORMATION_LAMAKAN_TRAIL_GUARD 399
#define FORMATION_GOMA_BRIDGE_GUARD 400
#define FORMATION_SURVEY_ALCOVE 401
#define FORMATION_SPARE_VERMIN 402
#define FORMATION_ALTIN_FLOOD_GUARD 403
/* Experimental desert guardian: no random encounters. */
#define ENEMY_ROW_DUNE_SENTINEL 173
#define FORMATION_DUNE_SENTINEL 404
/* Optional Ossuary guardian: preserve all prior formation indices. */
#define FORMATION_OSSUARY_GUARDIAN 405
/* Pass 457: approved dungeon concepts; combat balance and art provisional. */
#define ENEMY_ROW_CART_DRIVER 174
#define ENEMY_ROW_OLD_DRIVER 175
#define ENEMY_ROW_ROOT_WARDEN 176
#define ENEMY_ROW_LENS_SENTINEL 177
#define ENEMY_ROW_RITE_WARDEN 178
#define FORMATION_SPARE_406 406
#define FORMATION_SPARE_407 407
#define FORMATION_SPARE_WARDEN 408
#define FORMATION_OBSERVATORY_GUARDIAN 409
#define FORMATION_FORBIDDEN_SANCTUM_GUARDIAN 410
#define FORMATION_ALTIN_SUPPLY_GUARD 411
/* New lighthouse random formations; preserve earlier scripted allocations. */
#define FORMATION_MERCURY_CUTTLE_GROUP 412
#define FORMATION_MERCURY_SPIRIT_GROUP 413
#define FORMATION_VENUS_WARD_GROUP 414
#define FORMATION_VENUS_GOLEM_GROUP 415
#define FORMATION_TRET_BRANCH_INFESTATION 416
#define FORMATION_FUCHIN_SPIRIT_GROUP 417
#define FORMATION_NYTHERA_RECEIVER_GUARD 418
#define FORMATION_GAOL_DETENTION_GUARD 419
#define ENEMY_ROW_ALTIN_HIRED_THIEF 179
#define ENEMY_ROW_ALTIN_THIEF_CHIEF 180
#define ENEMY_ROW_OSSUARY_GHOST_GUARD 181
#define ENEMY_ROW_OSSUARY_GHOST_MAGE 182
#define FORMATION_AJA_XIAN 420
#define ENEMY_ROW_AJA_XIAN 183
#define ENEMY_ROW_KEGARE_MOGALL 184
#define FORMATION_KEGARE_MOGALL 422
#define ENEMY_ROW_ASH_JENNA_BILIBIN 185
#define FORMATION_ASH_JENNA_BILIBIN 423
#define ENEMY_ROW_AJA_KALAY 186
#define FORMATION_AJA_KALAY 424
#define ENEMY_ROW_KEGARE_ALTIN 187
#define FORMATION_KEGARE_ALTIN 425
#define ENEMY_ROW_HEART_GONDOWAN 188
#define FORMATION_HEART_GONDOWAN 426
/* The Sunken Aqueduct's optional guardian. 421 is free. */
#define ENEMY_ROW_CISTERN_BEAST 189
#define FORMATION_CISTERN_BEAST 427
/* The playable prologue, "Another Vale". Proposed slots: renumber here only. */
#define ENEMY_ROW_WISE_ONE 190
#define FORMATION_ANOTHER_VALE 428
#define SPRITE_WISE_ONE_BATTLE 512
#define SPRITE_WISE_ONE_BARRIER 514
/* The Lost Age's Jenna, for the prologue's fight alone. */
#define SPRITE_PROLOGUE_JENNA 513
/* The Wise One's own animations after the six battle poses (spr_512.tsv). */
#define WISE_ONE_POSE_CRITICAL 0 /* same open-eye frame, weakened shell */
#define WISE_ONE_POSE_WATCHING 1
#define WISE_ONE_POSE_FACING 3
#define WISE_ONE_POSE_NARROWED 6
#define WISE_ONE_POSE_EYE_CLOSES 7
#define WISE_ONE_POSE_LOOKING_DOWN 8
#define ENEMY_ROW_ROYAL_SENTINEL 191
#define FORMATION_ROYAL_SENTINEL 429
/* R659: Jezera's optional duel at Nythera, after her reveal. */
#define ENEMY_ROW_JEZERA 192
#define FORMATION_JEZERA 430
#define SPRITE_JEZERA_BATTLE 518
#define ENEMY_ROW_NYTHERA_SENTINEL 193
/* R664: Captain Rusk, who runs Blackmere's depot, before the Gaol's archive.
 * His figures are matched to the party when the battle is set up. */
#define ENEMY_ROW_GAOL_CAPTAIN 194
#define FORMATION_GAOL_CAPTAIN 431
/* Nereth's own monsters: Lost Age creatures this game never showed, matched to
 * the party when the battle is set up (party.c). */
#define ENEMY_ROW_NERETH_WOLF 195
#define ENEMY_ROW_NERETH_WYVERN 196
#define ENEMY_ROW_NERETH_LITTLE_DEATH 197
#define ENEMY_ROW_NERETH_SOUL_ARMY 198
#define ENEMY_ROW_NERETH_CROWN_ARMOR 199
#define FORMATION_NERETH_WOLVES 432
#define FORMATION_NERETH_WYVERN 433
#define FORMATION_NERETH_LITTLE_DEATHS 434
#define FORMATION_NERETH_SOUL_ARMY 435
#define FORMATION_NERETH_ARMOR_ESCORT 436
#define FORMATION_NERETH_ARMOR_HAUNTED 437
/* A swordswoman of Nereth (the author, 23 December 2026). Art and fight only:
 * no scene starts it until the author has settled who she is. */
#define ENEMY_ROW_SWORDSWOMAN 200
#define FORMATION_SWORDSWOMAN 438
#define ENEMY_ROW_NERETH_HEADSMAN 201
#define ENEMY_ROW_NERETH_RAPTOR 202
#define FORMATION_NERETH_RAPTORS 439
#define FORMATION_NERETH_HEADSMAN 440
#define FORMATION_NERETH_HEADSMAN_PACK 441
/* Met while sailing Nereth, on the ship's own deck, as The Lost Age does it. */
#define ENEMY_ROW_NERETH_WRECKER 203
#define ENEMY_ROW_NERETH_REEFBACK 204
#define ENEMY_ROW_NERETH_LAMP_JELLY 205
#define FORMATION_NERETH_WRECKERS 442
#define FORMATION_NERETH_REEFBACK 443
#define FORMATION_NERETH_LAMP_JELLIES 444
#define FORMATION_NERETH_WRECKER_LIGHTS 445
/* Bleakwatch's Corvus and his Salt-Wardens, at the Silent Threshold. */
#define ENEMY_ROW_CORVUS 206
#define ENEMY_ROW_SALT_WARDEN 207
#define FORMATION_CORVUS 446
/* Varethia's steward, and the Archon, whom no scene calls yet. */
#define ENEMY_ROW_MAELIS 208
#define ENEMY_ROW_VAELEN 209
/* The Salt-Vein Catacombs. */
#define ENEMY_ROW_SALTMAW 210
#define ENEMY_ROW_SALT_LOUSE 211
#define FORMATION_SALTMAW 447
/* What gets up in the Ossuary when the wrong grave is pressed. */
#define FORMATION_OSSUARY_WAKED 450
#define FORMATION_NERETH_SALT_LICE 448
#define FORMATION_NERETH_SALT_LOUSE_LIGHTS 449
/* The Sunken Lockworks. */
#define ENEMY_ROW_DRESK 212
#define ENEMY_ROW_DRILL_KEEPER 213
#define FORMATION_DRESK 451
/* Dusk Wolves that came through the crack at Alpine Crossing, long before Nereth. */
#define ENEMY_ROW_STRAY_WOLF 214
#define FORMATION_STRAY_WOLVES 452
/* The Rift-Scar Trench. */
#define ENEMY_ROW_LAMP_MOTH 215
#define ENEMY_ROW_SOOT_MOTH 216
#define FORMATION_LAMP_MOTH 453
#define FORMATION_NERETH_SOOT_MOTHS 454
#define FORMATION_NERETH_SOOT_MOTH_DEATHS 455
/* Vaelen's guard. Complete, but no scene calls them yet. Each fights twice at least: docs/nereth-places-and-story.md. */
#define ENEMY_ROW_ACHLYS 217
#define ENEMY_ROW_LETHE 218
#define ENEMY_ROW_NEMESIS 219
/* In order: she hunts the party in Namaris's violet forest; the town Nemesis has emptied; the cathedral; the last dungeon; the last battle. */
#define FORMATION_LETHE 456
#define FORMATION_NEMESIS 457
#define FORMATION_LETHE_NEMESIS 458
#define FORMATION_NEMESIS_ACHLYS 459
#define FORMATION_VAELEN_ACHLYS 460
/* Three of Varethia's, sent to Deep Berth for the steward. */
#define ENEMY_ROW_KINGS_SOLDIER 220
#define FORMATION_KINGS_SOLDIERS 461
/* The four of Namaris (the author, 29 December 2026). */
#define ENEMY_ROW_MAKARIA 221
#define ENEMY_ROW_KERES 222
#define ENEMY_ROW_MELINOE 223
#define ENEMY_ROW_ALECTO 224
#define FORMATION_MAKARIA 465
#define FORMATION_KERES 466
#define FORMATION_MELINOE 467
#define FORMATION_ALECTO 468
#define FORMATION_KERES_MELINOE 469
#define FORMATION_MAKARIA_ALECTO 470
/* The Undertow Cisterns: what lives in the shut drain (namaris_four.c fights it the way the four fight), and the small things in the water. */
#define ENEMY_ROW_UNDERTOW 225
#define ENEMY_ROW_DRAIN_URCHIN 226
#define ENEMY_ROW_SLUICE_CRAB 227
#define ENEMY_ROW_PIPE_SNAIL 228
#define FORMATION_UNDERTOW 471
#define FORMATION_DRAIN_URCHINS 472
#define FORMATION_SLUICE_CRAB_SNAILS 473
#define FORMATION_DRAIN_SNAIL_URCHINS 474
#define FORMATION_SLUICE_CRABS 475
/* 229: one of Captain Rusk's men, who fight beside him. */
#define ENEMY_ROW_GAOL_GUARD 229
/* The Cascade Grotto's own (creatures/falls.py). */
#define ENEMY_ROW_FALLS_HERON 230
#define ENEMY_ROW_GROTTO_MAW 231
#define FORMATION_FALLS_HERONS 476
#define FORMATION_GROTTO_MAW_HERONS 477
#define FORMATION_GROTTO_MAWS 478
#define FORMATION_GROTTO_LAMPS 479
/* The steward and two of the soldiers, by the boat at Reedhaven. */
#define FORMATION_MAELIS_SOLDIERS 480
/* The hunts (creatures/hunts.py, battle/hunts.c). */
#define ENEMY_ROW_WHEELBACK 232
#define FORMATION_WHEELBACK 481
/* Ropewalk Canyon's own (creatures/canyon.py). */
#define ENEMY_ROW_CLIFF_APE 233
#define ENEMY_ROW_FROST_TRUNK 234
#define FORMATION_CLIFF_APES 482
#define FORMATION_TRUNK_APE 483
#define FORMATION_FROST_TRUNKS 484
#define FORMATION_APE_HERONS 485
/* Namaris's own: its ground, the violet forest, the cathedral, the Mirror-Foundry (creatures/namaris_beasts.py). */
#define ENEMY_ROW_SNOW_JACKAL 235
#define ENEMY_ROW_RIME_VULTURE 236
#define ENEMY_ROW_THICKET_IMP 237
#define ENEMY_ROW_CHOIR_KNIGHT 238
#define ENEMY_ROW_SLAG_SCORPION 239
#define ENEMY_ROW_STOKER 240
#define FORMATION_SNOW_JACKALS 486
#define FORMATION_VULTURE_JACKALS 487
#define FORMATION_RIME_VULTURES 488
#define FORMATION_THICKET_IMPS 489
#define FORMATION_TRUNK_IMPS 490
#define FORMATION_CHOIR_KNIGHTS 491
#define FORMATION_KNIGHT_DEATHS 492
#define FORMATION_SLAG_SCORPIONS 493
#define FORMATION_STOKER_SCORPION 494
#define FORMATION_STOKERS 495
/* Mixed groups, as the original has them: up to eight in a place, and never the same two or three over and over. */
#define FORMATION_NERETH_WOLF_RAPTORS 496
#define FORMATION_NERETH_WYVERN_WOLVES 497
#define FORMATION_NERETH_HEADSMAN_WOLVES 498
#define FORMATION_NERETH_SOUL_DEATHS 499
#define FORMATION_NERETH_HEADSMAN_SOULS 500
#define FORMATION_NERETH_ARMOR_SOUL_DEATH 501
#define FORMATION_NERETH_REEFBACK_LIGHTS 502
#define FORMATION_NERETH_WYVERN_WRECKER 503
#define FORMATION_NERETH_DEATH_LIGHTS 504
#define FORMATION_NERETH_WRECKER_DEATH 505
#define FORMATION_NERETH_LICE_DEATH 506
#define FORMATION_NERETH_LICE_SOUL 507
#define FORMATION_NERETH_LOUSE_SOUL_LIGHT 508
#define FORMATION_NERETH_MOTH_RAPTORS 509
#define FORMATION_NERETH_WYVERN_MOTH 510
#define FORMATION_NERETH_MOTH_SOUL_DEATH 511
#define FORMATION_NERETH_HEADSMAN_MOTHS 512
#define FORMATION_CRAB_URCHINS 513
#define FORMATION_CRAB_SNAIL_URCHIN 514
#define FORMATION_URCHIN_LIGHTS 515
#define FORMATION_SNAIL_LIGHTS 516
#define FORMATION_HERON_LIGHTS 517
#define FORMATION_MAW_HERON_LIGHT 518
#define FORMATION_WRECKER_HERONS 519
#define FORMATION_MAW_URCHINS 520
#define FORMATION_TRUNK_RAPTORS 521
#define FORMATION_WYVERN_APE 522
#define FORMATION_APE_JACKALS 523
#define FORMATION_APE_TRUNK_RAPTOR 524
#define FORMATION_JACKAL_WOLVES 525
#define FORMATION_VULTURE_RAPTORS 526
#define FORMATION_HEADSMAN_JACKALS 527
#define FORMATION_IMP_JACKALS 528
#define FORMATION_VULTURE_IMPS 529
#define FORMATION_APE_IMPS 530
#define FORMATION_TRUNK_DEATHS 531
#define FORMATION_TRUNK_IMP_JACKAL 532
#define FORMATION_KNIGHT_SOULS 533
#define FORMATION_KNIGHT_ARMOR 534
#define FORMATION_KNIGHT_MOTHS 535
#define FORMATION_KNIGHT_SOUL_DEATH 536
#define FORMATION_SCORPION_MOTHS 537
#define FORMATION_STOKER_MOTHS 538
#define FORMATION_KNIGHT_SCORPIONS 539
#define FORMATION_STOKER_SCORPION_MOTH 540
#define FORMATION_LAST FORMATION_STOKER_SCORPION_MOTH
#define ENEMY_ROW_LAST ENEMY_ROW_STOKER
#endif

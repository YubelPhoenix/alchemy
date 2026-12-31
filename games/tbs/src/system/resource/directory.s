	.macro resource name, place:req
	.ifnb \name
	.global ResourceId_\name
	.equiv ResourceId_\name, (. - Resource_DirectoryTable) / 4
	.endif
	.4byte \place
	.endm

@ Directory syntax:
@   resource NAME, PLACE   One entry; NAME defines its ResourceId_NAME.
@   group KIND, names...   Consecutive named entries KIND_name.
@   tileset SET, count, maps... Maps, then palette and tiles A onward; count is ABCD or -.
@   recolor NN, maps...    Maps followed by a palette; reuse the preceding tiles.
@   overlays ID...         Scene overlays in ID order.
@   unused N               N unused entries.
@ A row's number is its place, so a row added or moved renumbers every row
@ after it. Code naming a resource by its symbol follows, but some numbers
@ travel bare: the scene table (field/scenes.s) names each scene's overlay by
@ number, objects.tsv numbers each overlay's rows, the layouts are counted on
@ from ResourceId_Map001 (MapGrid_LoadMap), and the settings menu's marker
@ steps through eight frames from ResourceId_MenuCursorFrames.
	.macro group kind:req, names:vararg
	.irp n, \names
	resource \n, \kind\()_\n
	.endr
	.endm

	.macro tileset set:req, sheets:req, map_ids:vararg
	.irp m, \map_ids
	resource , Field_Map\m
	.endr
	resource , Tileset_\set\()Palette
	.ifnc \sheets, -
	.irpc s, \sheets
	resource , Tileset_\set\()Tiles\s
	.endr
	.endif
	.endm

	.macro recolor palette:req, map_ids:vararg
	.irp m, \map_ids
	resource , Field_Map\m
	.endr
	resource , Tileset_Palette\palette
	.endm

	.macro overlays ids:vararg
	.irp id, \ids
	resource , Resource_Overlay\id
	.endr
	.endm

	.macro unused count:req
	.rept \count
	resource , 0
	.endr
	.endm

	.section .rodata
	.balign 4
	.global Resource_DirectoryTable
Resource_DirectoryTable:
@ XXX (no evidence): why the first 19 rows point at pieces of the program;
@ only the build stamp's is read, the far-call rows go only to stubs that do
@ nothing (Stub_NoOpHook, Stub_ReturnZero), and nothing in either game loads a
@ bank through its row.
	resource , Rom_Start
	resource , Resource_DirectoryTable
	group Resource, BuildStamp
	resource , FarCall_FieldTable
	resource , FarCall_WindowTable
	resource , FarCall_GameTable
	resource , FarCall_OverworldTable
	resource , FarCall_MenuTable
	resource , FarCall_ShopTable
	resource , FarCall_BattleTable
	resource , FarCall_CreditsTable
	resource TitleFarCalls, FarCall_TitleTable
	resource BattleAnimFarCalls, FarCall_BattleAnimTable
	resource , FarCall_LuckyDiceTable
	resource , FarCall_LuckyWheelsTable
	resource , FarCall_SoundTable
	resource , FarCall_SoundTable
	resource ResourceFarCalls, FarCall_ResourceTable
	resource ResourceFarCallsAlternate, FarCall_ResourceTable
	resource WindowTiles, Window_Tiles
	resource SmallFont, Text_SmallFont
	group Title, IntroGraphicsA, IntroGraphicsB, IntroGraphicsC, NintendoLogo, CamelotLogo
	group Title, GoldenSunLogo
	group Field, WorldMapPicture
	group Title, IntroTilesB
	group Battle, SuhallaGateBackdrop, PirateShipBackdrop, CrossboneIsleCaveBackdrop, ColossoBackdrop, VenusLighthouseAerieStormBackdrop
	group Battle, VenusLighthouseAerieBackdrop, VenusLighthouseBackdrop, SuhallaDesertBackdrop, AltmillerCaveBackdrop, TunnelRuinsBackdrop
	group Battle, BabiLighthouseBackdrop, LamakanDesertBackdrop, MogallForestBackdrop, MercuryLighthouseAerieBackdrop, TolbiShipInteriorsBackdrop
	group Battle, ImilFuchinFallsBackdrop, KolimaForestBackdrop, TretTreeInteriorsBackdrop, GomaCaveBackdrop, InteriorBackdrop
	group Battle, AltinPeakBackdrop, TolbiShipDeckBackdrop, MercuryLighthouseBackdrop, ValeStormBackdrop, TretTreeBranchBackdrop
	group Battle, BeachBackdrop, SnowfieldBackdrop, GrasslandBackdrop, SolSanctumBackdrop, ForestBackdrop
	group Battle, VioletSkyBackdrop, DesertBackdrop, DuskCloudsBackdrop, AerialViewBackdrop
	resource LuckyWheelsFramePicture, LuckyWheels_FramePicture
	resource LuckyWheelsIcons, LuckyWheels_Icons
	resource LuckyWheelsJackpot, LuckyWheels_Jackpot
	resource LuckyDiceBoard, LuckyDice_Board
	resource LuckyDiceSprites, LuckyDice_Sprites
	group BattleAnim, TileAnimationMask, CyanSparkSheet, VioletPaletteA, RedPaletteA, YellowPaletteA
	group BattleAnim, StarBurstSheet, CrescentSheet, RevealMaskA, RevealMaskB, RevealMaskC
	group BattleAnim, RevealMaskD, RevealMaskE, RevealMaskF, LimeColumnSheet, RainSheet
	group BattleAnim, FlameSheetA, DemonFaceSheet, FlameBladeSheet, SwordSheet, IceTileSheet
	group BattleAnim, FiveModeImage, SpiderWebSheet, VioletLightningSheetA, YellowSparkSheet, ProjectileVolleyImage
	group BattleAnim, ShurikenSheet, FlareSheet, FlareImage, VioletPaletteB, FireSwirlSheet
	group BattleAnim, VioletLightningSheetB, FireBurstSheet, BlueCrescentSheet, OverlayImageA, VioletMoteSheet
	group BattleAnim, OverlayImageB, FireballSheet, MemberBurstImage, SlashSheet, WaveSheet
	group BattleAnim, TargetBurstImage, PinkStarSheet, WaterSpraySheet, BlueFlameSheet, ExplosionSheet
	group BattleAnim, MagentaSwirlSheet, MagentaTailSheet, ParticleSpritesA, ParticleSpritesB, ParticleSpritesC
	group BattleAnim, ParticleSpritesD, GreenPalette, SwordSlashSheet, RuneSheet, FlameColumnSheet
	group BattleAnim, EarthWallSheet, OrangePaletteA, FlashBurstSheet, ThornSheet, CometSheetA
	group BattleAnim, CometSheetB, CometSheetC, WhirlwindSheet, GreenPillarSheet, VineSheet
	group BattleAnim, FirePillarSheetA, RedPaletteB, OrangePaletteB, VioletCometSheet, FlameballSheet
	group BattleAnim, BoulderSheet, RockWallSheet, StarDotSheet, MarsDjinnSheet, MarsDjinnSmallSheet
	group BattleAnim, JupiterDjinnSheet, JupiterDjinnSmallSheet, MercuryDjinnSheet, MercuryDjinnSmallSheet, VenusDjinnSheet
	group BattleAnim, VenusDjinnSmallSheet, FireBlobSheet, FireStreakSheet, LavaOrbSheet, YellowRingSheet
	group BattleAnim, YellowOrbSheet, BubbleSheet, ShieldSheet, DaggerSheet, PaletteRampImage
	group BattleAnim, SmokeSheet, BluePalette, LimePalette, PinkPalette, VioletPaletteC
	group BattleAnim, CyanPalette, TanPalette, WispSheet, GreenVineSheet, PortalSheet
	group BattleAnim, SheepSheet, SkullSheet, HeartSheet, CounterRevealSheet, RedCrescentSheetA
	group BattleAnim, BlueBeastSheet, RedCrescentSheetB, SpiralSheet, VioletStreakSheet, CrescentMoonSheet
	group BattleAnim, ThornVineSheet, IceShardSheet, EmberStreakSheet, BlueArcSheetA, BlueArcSheetB
	group BattleAnim, GlowOrbSheet, IceChipSheet, IceBlockSheet, SparkleDots, PinkBurstSheet
	group BattleAnim, LightFanSheet, BlueBurstSheet, DustPuffSheet, GoldShellSheet, BlastSheet
	group BattleAnim, FlameSheetB, FirePillarSheetB, RockSpireSheet, LightningBoltSheet, BeamSequenceImage
	group BattleAnim, TwelveModeImage, WindStreakSheet, YellowPaletteB, BlueRingSheet, RedPaletteC
	group BattleAnim, VioletPaletteD, BlueBeamSheet, VortexSheet, TornadoSheet, CrystalSheet
	group BattleAnim, WaterSparkleSheet, LightningPillarSheet, StagedParticlePath, DualStreamPath
	group Field, PerspectiveDataA, DefaultGridCells, DefaultTileAnimation, DefaultMetatileAttributes
	resource WorldMapPaletteA, WorldMap_PaletteA
	resource WorldMapTilesA, WorldMap_TilesA
	resource WorldMapTilesB, WorldMap_TilesB
	resource WorldMapTilesC, WorldMap_TilesC
	resource WorldMapTilesD, WorldMap_TilesD
	resource WorldMapTilesE, WorldMap_TilesE
	resource WorldMapPaletteB, WorldMap_PaletteB
	resource WorldMapTilesF, WorldMap_TilesF
	resource WorldMapTilesG, WorldMap_TilesG
	resource WorldMapTilesH, WorldMap_TilesH
	resource WorldMapTilesI, WorldMap_TilesI
	resource WorldMapTilesJ, WorldMap_TilesJ
	group Colosso, OpponentPathA, OpponentPathB, OpponentPathC, Lettering
	resource MenuCursorFrames, MenuCursor_FrameA
	resource , MenuCursor_FrameB
	resource , MenuCursor_FrameC
	resource , MenuCursor_FrameD
	resource , MenuCursor_FrameE
	resource , MenuCursor_FrameF
	resource , MenuCursor_FrameG
	resource , MenuCursor_FrameH
	group Ui, Icons, CommandIcons
	group Monster, AxeGoblinSprites, GhoulSprites, HarpySprites, TrollSprites, WitchSprites
	group Monster, GriffinSprites, ShieldKnightSprites, OrcSprites, ChimeraSprites, LivingArmorSprites
	group Monster, ManticoreSprites, OrcLordSprites, GargoyleSprites, LizardManSprites, OgreSprites
	group Monster, TailedImpSprites, WispGhostSprites, SalamanderSprites, AquaBeastSprites, HoundSprites
	group Monster, BearSprites, SirenSprites, BlueWispSprites, MushroomSprites, RedWormSprites
	group Monster, FairySprites, BatSprites, SmallLizardSprites, WalkingPlantSprites, FlySprites
	group Monster, CrabSprites, SmallBirdSprites, MothSprites, FrogSprites, ManedLionSprites
	group Monster, SerpentSprites, WingedDragonSprites, BlueMageSprites, SkeletonSprites, FlameSkullSprites
	group Monster, FireDragonSprites, CrawlerSprites, MimicSprites, SeaBeastSprites, SpiritHorseSprites
	group Monster, KrakenSprites, SlimeSprites, SaturosSprites, MenardiSprites, GhostHeadSprites
	group Monster, FusionDragonSprites, PurpleBeastSprites, RedWarriorSprites, SwordGirlSprites
	group Field, Map001
	resource , Tileset_BlankPalette
	resource , Tileset_BlankTilesA
	resource , Tileset_BlankTilesB
	resource , Tileset_BlankTilesC
	resource , Tileset_BlankTilesD
	tileset Set00, ABCD, 000
	tileset Set01, ABCD, 002
	tileset Set02, ABCD, 003
	tileset Set03, ABCD, 004
	tileset Set04, ABCD, 005
	tileset Set05, ABCD, 006
	tileset Set06, ABCD, 007
	tileset Set07, ABCD, 008
	tileset Set08, ABCD, 009
	tileset Set09, ABC, 010
	tileset Set10, ABCD, 011
	tileset Set11, ABCD, 012, 013
	tileset Set12, ABCD, 014
	tileset Set13, ABCD, 015
	recolor 00, 016
	tileset Set14, ABCD, 017
	tileset Set15, ABCD, 018
	tileset Set16, ABCD, 019
	tileset Set17, ABCD, 020
	tileset Set18, ABCD, 021
	tileset Set19, ABCD, 022
	tileset Set20, ABCD, 023, 024, 025
	tileset Set21, ABCD, 026, 027, 028
	tileset Set22, ABC, 029
	tileset Set23, ABCD, 030, 031
	tileset Set24, AB, 032
	tileset Set25, A, 033
	tileset Set26, ABC, 034
	tileset Set27, ABCD, 035
	tileset Set28, ABCD, 036
	tileset Set29, ABCD, 037
	tileset Set30, A, 038
	tileset Set31, ABCD, 039
	recolor 01, 040
	tileset Set32, ABCD, 041
	tileset Set33, A, 042
	recolor 02, 043
	tileset Set34, ABCD, 044
	tileset Set35, ABCD, 045
	tileset Set36, ABCD, 046
	tileset Set37, ABCD, 047
	tileset Set38, A, 048
	tileset Set39, A, 049
	tileset Set40, A, 050
	tileset Set41, ABCD, 051
	tileset Set42, ABCD, 052
	tileset Set43, ABCD, 053, 054
	tileset Set44, A, 055, 056, 057, 058, 059, 060
	tileset Set45, ABCD, 061
	recolor 03, 062
	tileset Set46, ABCD, 063, 064, 065, 066, 067, 068
	tileset Set47, ABCD, 069, 070, 071, 072, 073
	recolor 04, 074
	tileset Set48, ABCD, 075
	tileset Set49, A, 076
	recolor 05, 077
	recolor 06, 078, 079, 080, 081, 082, 083, 084, 085, 086
	recolor 07, 087, 088
	tileset Set50, ABCD, 089, 090
	tileset Set51, ABCD, 091, 092, 093
	tileset Set52, ABCD, 094
	recolor 08, 095, 096, 097
	tileset Set53, AB, 098
	recolor 09, 099
	recolor 10, 100
	tileset Set54, ABC, 101
	tileset Set55, A, 102
	tileset Set56, ABCD, 103
	recolor 11, 104
	tileset Set57, ABCD, 105
	recolor 12, 106
	recolor 13, 107
	tileset Set58, ABCD, 108
	recolor 14, 109
	recolor 15, 110
	recolor 16, 111
	recolor 17, 112
	resource , Tileset_Palette18
	recolor 19, 113
	recolor 20, 114
	recolor 21, 115
	recolor 22, 116
	recolor 23, 117
	recolor 24, 118
	recolor 25, 119
	recolor 26, 120
	recolor 27, 121, 122
	recolor 28, 123
	tileset Set59, ABCD, 124
	recolor 29, 125
	recolor 30, 126
	tileset Set60, ABCD, 127
	tileset Set61, ABCD, 128
	tileset Set62, ABCD, 129
	recolor 31, 130
	recolor 32, 131, 132, 133
	resource , Field_Map134
	resource , Field_Map135
	resource , Field_GondowanPassage
	resource , Tileset_Palette33
	recolor 34, 136
	recolor 35, 137, 138
	recolor 36, 139
	recolor 37, 140, 141, 142, 143
	recolor 38, 144
	tileset Set63, A, 145
	recolor 39, 146, 147
	recolor 40, 148, 149
	tileset Set64, ABCD, 150
	tileset Set65, ABCD, 151
	recolor 41, 152
	recolor 42, 153, 154
	recolor 43, 155
	recolor 44, 156, 157
	resource , Tileset_Palette45
	recolor 46, 158
	recolor 47, 159
	recolor 48, 160
	resource , Field_Map161
	resource , Field_Map162
	resource , Field_VenusEntrance
	resource , Tileset_Palette49
	recolor 50, 163
	recolor 51, 164
	recolor 52, 165, 166, 167, 168
	tileset Set66, ABCD, 169
	tileset Set67, ABCD, 170
	recolor 53, 171
	tileset Set68, ABCD, 172
	tileset Set69, ABCD, 173
	tileset Set70, ABCD, 174
	tileset Set71, ABCD, 175
	tileset Set72, ABCD, 176
	tileset Set73, ABCD, 177
	tileset Set74, ABCD, 178
	tileset Set75, ABCD, 179
	overlays 36F, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 37A
	overlays 37B, 37C, 37D, 37E, 37F, 380, 381, 382, 383, 384, 385, 386
	overlays 387, 388, 389, 38A, 38B, 38C, 38D, 38E, 38F, 390, 391, 392
	overlays 393, 394, 395, 396, 397, 398, 399, 39A, 39B, 39C, 39D, 39E
	overlays 39F, 3A0, 3A1, 3A2, 3A3, 3A4, 3A5, 3A6, 3A7, 3A8, 3A9, 3AA
	overlays 3AB, 3AC, 3AD, 3AE, 3AF, 3B0, 3B1, 3B2, 3B3, 3B4, 3B5, 3B6
	overlays 3B7, 3B8, 3B9, 3BA, 3BB, 3BC, 3BD, 3BE, 3BF, 3C0, 3C1, 3C2
	overlays 3C3, 3C4, 3C5, 3C6, 3C7, 3C8, 3C9, 3CA, 3CB, 3CC, 3CD, 3CE
@ XXX (no evidence): whether these rows were left for later resources; they
@ are empty and nothing reads them.
	resource KegareSprites, Monster_KegareSprites
	resource SarahSprites, Monster_SarahSprites
	resource HeartBackdrop, Battle_HeartBackdrop
	resource MysterySprites, Monster_MysterySprites
	resource MysteryBackdrop, Battle_MysteryBackdrop
	resource UmbralThroneMap, Field_Map180
	overlays 3D5
	resource UmbralThronePalette, Tileset_PaletteUmbral
	resource UmbralFountainMap, Field_Map181
	resource UmbralFountainPalette, Tileset_PaletteUmbralMerc
	resource UmbralMazeMap, Field_Map182
	resource UmbralMemoryMap, Field_Map183
	resource UmbralMemoryPalette, Tileset_PaletteUmbralHome
	resource UmbralCausewayMap, Field_Map184
	resource UmbralBeaconMap, Field_Map190
	resource UmbralBeaconPalette, Tileset_PaletteUmbralVenus
	resource UmbralRiftBackdrop, Battle_UmbralRiftBackdrop
	resource UmbralThroneBackdrop, Battle_UmbralThroneBackdrop
	resource UmbralCrossboneMap, Field_Map191
	resource UmbralCrossbonePalette, Tileset_PaletteUmbralCross
	resource UmbralRitualMap, Field_Map192
	resource UmbralRitualTilesC, Tileset_UmbralRitualTilesC
	resource WraithSprites, Monster_WraithSprites
	resource MenardiAtroposSprites, Monster_MenardiAtroposSprites
	resource AjaSprites, Monster_AjaSprites

	resource Field_EditorExportTrial, Field_EditorExportTrial
	resource Tileset_EditorExportTrialPalette, Tileset_EditorExportTrialPalette
	resource Tileset_EditorExportTrialTilesA, Tileset_EditorExportTrialTilesA
	resource Tileset_EditorExportTrialTilesB, Tileset_EditorExportTrialTilesB
	resource Tileset_EditorExportTrialTilesC, Tileset_EditorExportTrialTilesC
	resource Tileset_EditorExportTrialTilesD, Tileset_EditorExportTrialTilesD
	resource Field_HarmelChapel, Field_HarmelChapel
	resource Tileset_HarmelChapelPalette, Tileset_HarmelChapelPalette
	resource Tileset_HarmelChapelTilesA, Tileset_HarmelChapelTilesA
	resource Tileset_HarmelChapelTilesB, Tileset_HarmelChapelTilesB
	resource Tileset_HarmelChapelTilesC, Tileset_HarmelChapelTilesC
	resource Tileset_HarmelChapelTilesD, Tileset_HarmelChapelTilesD

	resource Field_Alderwatch_Exterior, Field_Alderwatch_Exterior
	resource Field_Alderwatch_Exterior_Palette, Field_Alderwatch_Exterior_Palette
	resource Field_Alderwatch_Exterior_TilesA, Field_Alderwatch_Exterior_TilesA
	resource Field_Alderwatch_Exterior_TilesB, Field_Alderwatch_Exterior_TilesB
	resource Field_Alderwatch_Exterior_TilesC, Field_Alderwatch_Exterior_TilesC
	resource Field_Alderwatch_Exterior_TilesD, Field_Alderwatch_Exterior_TilesD
	resource Field_Alderwatch_inn, Field_Alderwatch_inn
	resource Field_Alderwatch_inn_Palette, Field_Alderwatch_inn_Palette
	resource Field_Alderwatch_inn_TilesA, Field_Alderwatch_inn_TilesA
	resource Field_Alderwatch_inn_TilesB, Field_Alderwatch_inn_TilesB
	resource Field_Alderwatch_inn_TilesC, Field_Alderwatch_inn_TilesC
	resource Field_Alderwatch_inn_TilesD, Field_Alderwatch_inn_TilesD
	resource Field_Alderwatch_item_shop, Field_Alderwatch_item_shop
	resource Field_Alderwatch_item_shop_Palette, Field_Alderwatch_item_shop_Palette
	resource Field_Alderwatch_item_shop_TilesA, Field_Alderwatch_item_shop_TilesA
	resource Field_Alderwatch_item_shop_TilesB, Field_Alderwatch_item_shop_TilesB
	resource Field_Alderwatch_item_shop_TilesC, Field_Alderwatch_item_shop_TilesC
	resource Field_Alderwatch_item_shop_TilesD, Field_Alderwatch_item_shop_TilesD
	resource Field_Alderwatch_hall, Field_Alderwatch_hall
	resource Field_Alderwatch_hall_Palette, Field_Alderwatch_hall_Palette
	resource Field_Alderwatch_hall_TilesA, Field_Alderwatch_hall_TilesA
	resource Field_Alderwatch_hall_TilesB, Field_Alderwatch_hall_TilesB
	resource Field_Alderwatch_hall_TilesC, Field_Alderwatch_hall_TilesC
	resource Field_Alderwatch_hall_TilesD, Field_Alderwatch_hall_TilesD
	resource Field_Alderwatch_west_home, Field_Alderwatch_west_home
	resource Field_Alderwatch_west_home_Palette, Field_Alderwatch_west_home_Palette
	resource Field_Alderwatch_west_home_TilesA, Field_Alderwatch_west_home_TilesA
	resource Field_Alderwatch_west_home_TilesB, Field_Alderwatch_west_home_TilesB
	resource Field_Alderwatch_west_home_TilesC, Field_Alderwatch_west_home_TilesC
	resource Field_Alderwatch_west_home_TilesD, Field_Alderwatch_west_home_TilesD
	resource Field_Alderwatch_weapon_shop, Field_Alderwatch_weapon_shop
	resource Field_Alderwatch_weapon_shop_Palette, Field_Alderwatch_weapon_shop_Palette
	resource Field_Alderwatch_weapon_shop_TilesA, Field_Alderwatch_weapon_shop_TilesA
	resource Field_Alderwatch_weapon_shop_TilesB, Field_Alderwatch_weapon_shop_TilesB
	resource Field_Alderwatch_weapon_shop_TilesC, Field_Alderwatch_weapon_shop_TilesC
	resource Field_Alderwatch_weapon_shop_TilesD, Field_Alderwatch_weapon_shop_TilesD
	resource Field_Alderwatch_east_home, Field_Alderwatch_east_home
	resource Field_Alderwatch_east_home_Palette, Field_Alderwatch_east_home_Palette
	resource Field_Alderwatch_east_home_TilesA, Field_Alderwatch_east_home_TilesA
	resource Field_Alderwatch_east_home_TilesB, Field_Alderwatch_east_home_TilesB
	resource Field_Alderwatch_east_home_TilesC, Field_Alderwatch_east_home_TilesC
	resource Field_Alderwatch_east_home_TilesD, Field_Alderwatch_east_home_TilesD
	resource Field_Alderwatch_south_home, Field_Alderwatch_south_home
	resource Field_Alderwatch_south_home_Palette, Field_Alderwatch_south_home_Palette
	resource Field_Alderwatch_south_home_TilesA, Field_Alderwatch_south_home_TilesA
	resource Field_Alderwatch_south_home_TilesB, Field_Alderwatch_south_home_TilesB
	resource Field_Alderwatch_south_home_TilesC, Field_Alderwatch_south_home_TilesC
	resource Field_Alderwatch_south_home_TilesD, Field_Alderwatch_south_home_TilesD
	overlays 424
	resource AjaBackdrop, Battle_AjaBackdrop

	resource Field_EditorKalaySurveyCavern, Field_EditorKalaySurveyCavern
	resource Tileset_EditorKalaySurveyCavernPalette, Tileset_EditorKalaySurveyCavernPalette
	resource Tileset_EditorKalaySurveyCavernTilesA, Tileset_EditorKalaySurveyCavernTilesA
	resource Tileset_EditorKalaySurveyCavernTilesB, Tileset_EditorKalaySurveyCavernTilesB
	resource Tileset_EditorKalaySurveyCavernTilesC, Tileset_EditorKalaySurveyCavernTilesC
	resource Tileset_EditorKalaySurveyCavernTilesD, Tileset_EditorKalaySurveyCavernTilesD

@ Survey Cavern resource-only staging; no scene activation.
	resource Field_EditorKalaySurveyEntranceStudy, Field_EditorKalaySurveyEntranceStudy
	resource Tileset_EditorKalaySurveyEntranceStudyPalette, Tileset_EditorKalaySurveyEntranceStudyPalette
	resource Tileset_EditorKalaySurveyEntranceStudyTilesA, Tileset_EditorKalaySurveyEntranceStudyTilesA
	resource Tileset_EditorKalaySurveyEntranceStudyTilesB, Tileset_EditorKalaySurveyEntranceStudyTilesB
	resource Tileset_EditorKalaySurveyEntranceStudyTilesC, Tileset_EditorKalaySurveyEntranceStudyTilesC
	resource Tileset_EditorKalaySurveyEntranceStudyTilesD, Tileset_EditorKalaySurveyEntranceStudyTilesD
	resource Field_EditorKalaySurveyFloodedOriginal, Field_EditorKalaySurveyFloodedOriginal
	resource Tileset_EditorKalaySurveyFloodedOriginalPalette, Tileset_EditorKalaySurveyFloodedOriginalPalette
	resource Tileset_EditorKalaySurveyFloodedOriginalTilesA, Tileset_EditorKalaySurveyFloodedOriginalTilesA
	resource Tileset_EditorKalaySurveyFloodedOriginalTilesB, Tileset_EditorKalaySurveyFloodedOriginalTilesB
	resource Tileset_EditorKalaySurveyFloodedOriginalTilesC, Tileset_EditorKalaySurveyFloodedOriginalTilesC
	resource Tileset_EditorKalaySurveyFloodedOriginalTilesD, Tileset_EditorKalaySurveyFloodedOriginalTilesD
	resource Field_EditorKalaySurveyExcavationOriginal, Field_EditorKalaySurveyExcavationOriginal
	resource Tileset_EditorKalaySurveyExcavationOriginalPalette, Tileset_EditorKalaySurveyExcavationOriginalPalette
	resource Tileset_EditorKalaySurveyExcavationOriginalTilesA, Tileset_EditorKalaySurveyExcavationOriginalTilesA
	resource Tileset_EditorKalaySurveyExcavationOriginalTilesB, Tileset_EditorKalaySurveyExcavationOriginalTilesB
	resource Tileset_EditorKalaySurveyExcavationOriginalTilesC, Tileset_EditorKalaySurveyExcavationOriginalTilesC
	resource Tileset_EditorKalaySurveyExcavationOriginalTilesD, Tileset_EditorKalaySurveyExcavationOriginalTilesD
	resource Field_EditorKalaySurveyAncientChamber, Field_EditorKalaySurveyAncientChamber
	resource Tileset_EditorKalaySurveyAncientChamberPalette, Tileset_EditorKalaySurveyAncientChamberPalette
	resource Tileset_EditorKalaySurveyAncientChamberTilesA, Tileset_EditorKalaySurveyAncientChamberTilesA
	resource Tileset_EditorKalaySurveyAncientChamberTilesB, Tileset_EditorKalaySurveyAncientChamberTilesB
	resource Tileset_EditorKalaySurveyAncientChamberTilesC, Tileset_EditorKalaySurveyAncientChamberTilesC
	resource Tileset_EditorKalaySurveyAncientChamberTilesD, Tileset_EditorKalaySurveyAncientChamberTilesD
	resource Field_EditorKalaySurveyRiftGolemSanctuary, Field_EditorKalaySurveyRiftGolemSanctuary
	resource Tileset_EditorKalaySurveyRiftGolemSanctuaryPalette, Tileset_EditorKalaySurveyRiftGolemSanctuaryPalette
	resource Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesA, Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesA
	resource Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesB, Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesB
	resource Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesC, Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesC
	resource Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesD, Tileset_EditorKalaySurveyRiftGolemSanctuaryTilesD

@ Dedicated Survey Cavern scene overlay appended after map assets.
	overlays 44A

@ Aja HD multi-part battle sprite (4 x 64x64 parts), appended last: ids stay stable.
	resource AjaHdSprites0, Monster_AjaHdSprites0
	resource AjaHdSprites1, Monster_AjaHdSprites1
	resource AjaHdSprites2, Monster_AjaHdSprites2
	resource AjaHdSprites3, Monster_AjaHdSprites3
@ Northroad: registered by native_registrar (spec fd464aa1fc2d)
	overlays 44F
	resource Field_EditorNorthroadWaystation, Field_EditorNorthroadWaystation
	resource Tileset_EditorNorthroadWaystationPalette, Tileset_EditorNorthroadWaystationPalette
	resource Tileset_EditorNorthroadWaystationTilesA, Tileset_EditorNorthroadWaystationTilesA
	resource Tileset_EditorNorthroadWaystationTilesB, Tileset_EditorNorthroadWaystationTilesB
	resource Tileset_EditorNorthroadWaystationTilesC, Tileset_EditorNorthroadWaystationTilesC
	resource Tileset_EditorNorthroadWaystationTilesD, Tileset_EditorNorthroadWaystationTilesD
	resource Field_EditorNorthroadRefuge, Field_EditorNorthroadRefuge
	resource Tileset_EditorNorthroadRefugePalette, Tileset_EditorNorthroadRefugePalette
	resource Tileset_EditorNorthroadRefugeTilesA, Tileset_EditorNorthroadRefugeTilesA
	resource Tileset_EditorNorthroadRefugeTilesB, Tileset_EditorNorthroadRefugeTilesB
	resource Tileset_EditorNorthroadRefugeTilesC, Tileset_EditorNorthroadRefugeTilesC
	resource Tileset_EditorNorthroadRefugeTilesD, Tileset_EditorNorthroadRefugeTilesD
	resource Field_EditorNorthroadStorehouse, Field_EditorNorthroadStorehouse
	resource Tileset_EditorNorthroadStorehousePalette, Tileset_EditorNorthroadStorehousePalette
	resource Tileset_EditorNorthroadStorehouseTilesA, Tileset_EditorNorthroadStorehouseTilesA
	resource Tileset_EditorNorthroadStorehouseTilesB, Tileset_EditorNorthroadStorehouseTilesB
	resource Tileset_EditorNorthroadStorehouseTilesC, Tileset_EditorNorthroadStorehouseTilesC
	resource Tileset_EditorNorthroadStorehouseTilesD, Tileset_EditorNorthroadStorehouseTilesD
	resource Field_EditorNorthroadHome, Field_EditorNorthroadHome
	resource Tileset_EditorNorthroadHomePalette, Tileset_EditorNorthroadHomePalette
	resource Tileset_EditorNorthroadHomeTilesA, Tileset_EditorNorthroadHomeTilesA
	resource Tileset_EditorNorthroadHomeTilesB, Tileset_EditorNorthroadHomeTilesB
	resource Tileset_EditorNorthroadHomeTilesC, Tileset_EditorNorthroadHomeTilesC
	resource Tileset_EditorNorthroadHomeTilesD, Tileset_EditorNorthroadHomeTilesD

@ Forgotten Gaol: diagnostic-only candidate; no inbound campaign portal.
	overlays 468
	resource Field_EditorGaolIntake, Field_EditorGaolIntake
	resource Tileset_EditorGaolIntakePalette, Tileset_EditorGaolIntakePalette
	resource Tileset_EditorGaolIntakeTilesA, Tileset_EditorGaolIntakeTilesA
	resource Tileset_EditorGaolIntakeTilesB, Tileset_EditorGaolIntakeTilesB
	resource Tileset_EditorGaolIntakeTilesC, Tileset_EditorGaolIntakeTilesC
	resource Tileset_EditorGaolIntakeTilesD, Tileset_EditorGaolIntakeTilesD
	resource Field_EditorGaolWard, Field_EditorGaolWard
	resource Tileset_EditorGaolWardPalette, Tileset_EditorGaolWardPalette
	resource Tileset_EditorGaolWardTilesA, Tileset_EditorGaolWardTilesA
	resource Tileset_EditorGaolWardTilesB, Tileset_EditorGaolWardTilesB
	resource Tileset_EditorGaolWardTilesC, Tileset_EditorGaolWardTilesC
	resource Tileset_EditorGaolWardTilesD, Tileset_EditorGaolWardTilesD

@ Blackmere diagnostic map, append resources without renumbering existing scenes.
	resource Field_EditorBlackmere, Field_EditorBlackmere
	resource Tileset_EditorBlackmerePalette, Tileset_EditorBlackmerePalette
	resource Tileset_EditorBlackmereTilesA, Tileset_EditorBlackmereTilesA
	resource Tileset_EditorBlackmereTilesB, Tileset_EditorBlackmereTilesB
	resource Tileset_EditorBlackmereTilesC, Tileset_EditorBlackmereTilesC
	resource Tileset_EditorBlackmereTilesD, Tileset_EditorBlackmereTilesD

@ Blackmere depot: isolated local palette; reuse the native storehouse tile sheets.
	resource Field_EditorBlackmereDepot, Field_EditorBlackmereDepot
	resource Tileset_EditorBlackmereDepotPalette, Tileset_EditorBlackmereDepotPalette
	resource Field_EditorBlackmereHome, Field_EditorBlackmereHome
	resource Tileset_EditorBlackmereHomePalette, Tileset_EditorBlackmereHomePalette
	resource Field_EditorGaolArchive, Field_EditorGaolArchive
	resource Field_EditorOssuaryGallery, Field_EditorOssuaryGallery
	resource Field_EditorOssuaryVault, Field_EditorOssuaryVault
	resource Tileset_EditorOssuaryTilesC, Tileset_EditorOssuaryTilesC
	resource Field_EditorBlackmereClerkHome, Field_EditorBlackmereClerkHome
	resource Tileset_EditorBlackmereClerkHomePalette, Tileset_EditorBlackmereClerkHomePalette
	resource Field_EditorBlackmereFamilyHome, Field_EditorBlackmereFamilyHome
	resource Tileset_EditorBlackmereFamilyHomePalette, Tileset_EditorBlackmereFamilyHomePalette
	resource Field_EditorBlackmereWorkshop, Field_EditorBlackmereWorkshop
	resource Tileset_EditorBlackmereWorkshopPalette, Tileset_EditorBlackmereWorkshopPalette
	resource Field_EditorMournhollow, Field_EditorMournhollow
	resource Tileset_EditorMournhollowPalette, Tileset_EditorMournhollowPalette
	resource Tileset_EditorMournhollowTilesA, Tileset_EditorMournhollowTilesA
	resource Tileset_EditorMournhollowTilesB, Tileset_EditorMournhollowTilesB
	resource Tileset_EditorMournhollowTilesC, Tileset_EditorMournhollowTilesC
	resource Tileset_EditorMournhollowTilesD, Tileset_EditorMournhollowTilesD
	resource Field_EditorMournhollowRecords, Field_EditorMournhollowRecords
	resource Tileset_EditorMournhollowRecordsPalette, Tileset_EditorMournhollowRecordsPalette
	resource Field_EditorMournhollowCottage, Field_EditorMournhollowCottage
	resource Tileset_EditorMournhollowCottagePalette, Tileset_EditorMournhollowCottagePalette
	resource Field_EditorMournhollowHome, Field_EditorMournhollowHome
	resource Tileset_EditorMournhollowHomePalette, Tileset_EditorMournhollowHomePalette
	resource Field_EditorMournhollowProvisioner, Field_EditorMournhollowProvisioner
	resource Tileset_EditorMournhollowProvisionerPalette, Tileset_EditorMournhollowProvisionerPalette
	resource Field_EditorParishExterior, Field_EditorParishExterior
	resource Tileset_EditorParishExteriorPalette, Tileset_EditorParishExteriorPalette
	resource Field_EditorParishHall, Field_EditorParishHall
	resource Tileset_EditorParishHallPalette, Tileset_EditorParishHallPalette
	resource Field_EditorVeilrestExterior, Field_EditorVeilrestExterior
	resource Tileset_EditorVeilrestExteriorPalette, Tileset_EditorVeilrestExteriorPalette
	resource Field_EditorVeilrestInfirmary, Field_EditorVeilrestInfirmary
	resource Tileset_EditorVeilrestInfirmaryPalette, Tileset_EditorVeilrestInfirmaryPalette
	resource Field_ParishReaderHome, Field_ParishReaderHome
	resource Tileset_ParishReaderHomePalette, Tileset_ParishReaderHomePalette
	resource Field_ParishShelter, Field_ParishShelter
	resource Tileset_ParishShelterPalette, Tileset_ParishShelterPalette
	resource Field_AqueductGallery, Field_AqueductGallery
	resource Tileset_AqueductGalleryPalette, Tileset_AqueductGalleryPalette
	resource Field_AqueductRegulator, Field_AqueductRegulator
	resource Tileset_AqueductRegulatorPalette, Tileset_AqueductRegulatorPalette
	resource Field_ParishMenderHome, Field_ParishMenderHome
	resource Tileset_ParishMenderHomePalette, Tileset_ParishMenderHomePalette
	resource Field_ParishPantry, Field_ParishPantry
	resource Tileset_ParishPantryPalette, Tileset_ParishPantryPalette
	resource Field_VeilrestFamilyHome, Field_VeilrestFamilyHome
	resource Tileset_VeilrestFamilyHomePalette, Tileset_VeilrestFamilyHomePalette
	resource Field_VeilrestProvisioner, Field_VeilrestProvisioner
	resource Tileset_VeilrestProvisionerPalette, Tileset_VeilrestProvisionerPalette
	resource Field_VeilrestKitchen, Field_VeilrestKitchen
	resource Tileset_VeilrestKitchenPalette, Tileset_VeilrestKitchenPalette
	resource Field_VeilrestLodging, Field_VeilrestLodging
	resource Tileset_VeilrestLodgingPalette, Tileset_VeilrestLodgingPalette
	resource Field_FabPortVeylan, Field_FabPortVeylan
	resource Field_FabVeylanStorehouse, Field_FabVeylanStorehouse
	resource Field_FabVeylanLodging, Field_FabVeylanLodging
	resource UmbralCrossCompositeA, Tileset_UmbralCrossCompositeA
	resource UmbralCrossCompositeB, Tileset_UmbralCrossCompositeB
	resource UmbralCrossCompositeC, Tileset_UmbralCrossCompositeC
	resource UmbralCrossCompositeD, Tileset_UmbralCrossCompositeD
	resource Tileset_EditorParishExteriorTilesA, Tileset_Set21TilesA
	resource Field_FabPortVeylan_Palette, Field_FabPortVeylan_Palette
	resource Field_FabPortVeylan_TilesA, Field_FabPortVeylan_TilesA
	resource Field_FabPortVeylan_TilesB, Field_FabPortVeylan_TilesB
	resource Field_FabPortVeylan_TilesC, Field_FabPortVeylan_TilesC
	resource Field_FabPortVeylan_TilesD, Field_FabPortVeylan_TilesD
	resource Field_EditorMournhollowEastHome, Field_EditorMournhollowEastHome
	resource Field_FabVeylanNetmaker, Field_FabVeylanNetmaker
	resource Field_FabVeylanQuayHome, Field_FabVeylanQuayHome
	resource Field_FabVeylanPilotHome, Field_FabVeylanPilotHome
	resource UmbralThroneTilesA, Tileset_UmbralThroneTilesA
	resource Field_FabRiftNexus, Field_FabRiftNexus
	resource Field_FabRiftFractured, Field_FabRiftFractured
	resource Field_FabRiftFractured_Palette, Field_FabRiftFractured_Palette
	resource Field_FabRiftFractured_TilesA, Field_FabRiftFractured_TilesA
	resource Field_FabRiftFractured_TilesB, Field_FabRiftFractured_TilesB
	resource Field_FabRiftFractured_TilesC, Field_FabRiftFractured_TilesC
	resource Field_FabRiftFractured_TilesD, Field_FabRiftFractured_TilesD
	resource Field_FabRiftArchive, Field_FabRiftArchive
	resource Field_FabRiftArchive_Palette, Field_FabRiftArchive_Palette
	resource Field_FabRiftArchive_TilesA, Field_FabRiftArchive_TilesA
	resource Field_FabRiftArchive_TilesB, Field_FabRiftArchive_TilesB
	resource Field_FabRiftArchive_TilesC, Field_FabRiftArchive_TilesC
	resource Field_FabRiftArchive_TilesD, Field_FabRiftArchive_TilesD
	resource Field_FabForbiddenSanctum, Field_FabForbiddenSanctum
	resource TlaTreantSprites, Monster_TlaTreantSprites
	resource TlaManEaterSprites, Monster_TlaManEaterSprites
	resource TlaMummySprites, Monster_TlaMummySprites
	resource TlaSkullMageSprites, Monster_TlaSkullMageSprites
	resource Field_FabObservatoryDesertHall, Field_FabObservatoryDesertHall
	resource Field_FabObservatoryDesertHall_Palette, Field_FabObservatoryDesertHall_Palette
	resource Field_FabObservatoryDesertHall_TilesA, Field_FabObservatoryDesertHall_TilesA
	resource Field_FabObservatoryDesertHall_TilesB, Field_FabObservatoryDesertHall_TilesB
	resource Field_FabObservatoryDesertHall_TilesC, Field_FabObservatoryDesertHall_TilesC
	resource Field_FabObservatoryDesertHall_TilesD, Field_FabObservatoryDesertHall_TilesD
	resource Field_FabObservatoryDesertSummit, Field_FabObservatoryDesertSummit
	resource Field_FabObservatoryDesertSummit_Palette, Field_FabObservatoryDesertSummit_Palette
	resource Field_FabObservatoryDesertSummit_TilesA, Field_FabObservatoryDesertSummit_TilesA
	resource Field_FabObservatoryDesertSummit_TilesB, Field_FabObservatoryDesertSummit_TilesB
	resource Field_FabObservatoryDesertSummit_TilesC, Field_FabObservatoryDesertSummit_TilesC
	resource Field_FabObservatoryDesertSummit_TilesD, Field_FabObservatoryDesertSummit_TilesD
	resource Field_FabForbiddenSanctum_Palette, Field_FabForbiddenSanctum_Palette
	resource Field_FabForbiddenSanctum_TilesA, Field_FabForbiddenSanctum_TilesA
	resource Field_FabForbiddenSanctum_TilesB, Field_FabForbiddenSanctum_TilesB
	resource Field_FabForbiddenSanctum_TilesC, Field_FabForbiddenSanctum_TilesC
	resource Field_FabForbiddenSanctum_TilesD, Field_FabForbiddenSanctum_TilesD
	unused 18
	resource Field_FabMoonlightKeeperHome, Field_FabMoonlightKeeperHome
	resource Field_FabMoonlightInn, Field_FabMoonlightInn
	resource Field_FabMoonlightWestHome, Field_FabMoonlightWestHome
	resource Field_FabMoonlightEastHome, Field_FabMoonlightEastHome
	resource Field_FabMoonlightMeeting, Field_FabMoonlightMeeting
	resource Field_FabMoonlightMeeting_Palette, Field_FabMoonlightMeeting_Palette
	resource Field_FabMoonlightMeeting_TilesA, Field_FabMoonlightMeeting_TilesA
	resource Field_FabMoonlightMeeting_TilesB, Field_FabMoonlightMeeting_TilesB
	resource Field_FabMoonlightMeeting_TilesC, Field_FabMoonlightMeeting_TilesC
	resource Field_FabMoonlightMeeting_TilesD, Field_FabMoonlightMeeting_TilesD
	resource Field_FabMoonlightVillage, Field_FabMoonlightVillage
	resource Field_FabMoonlightVillage_Palette, Field_FabMoonlightVillage_Palette
	resource Field_FabMoonlightVillage_TilesA, Field_FabMoonlightVillage_TilesA
	resource Field_FabMoonlightVillage_TilesB, Field_FabMoonlightVillage_TilesB
	resource Field_FabMoonlightVillage_TilesC, Field_FabMoonlightVillage_TilesC
	resource Field_FabMoonlightVillage_TilesD, Field_FabMoonlightVillage_TilesD
	resource Field_NytheraInterior_Palette, Field_NytheraInterior_Palette
	resource Field_FabNytheraAccess, Field_FabNytheraAccess
	resource Field_FabNytheraAccess_Palette, Field_FabNytheraAccess_Palette
	resource Field_FabNytheraAccess_TilesA, Field_FabNytheraAccess_TilesA
	resource Field_FabNytheraAccess_TilesB, Field_FabNytheraAccess_TilesB
	resource Field_FabNytheraAccess_TilesC, Field_FabNytheraAccess_TilesC
	resource Field_FabNytheraAccess_TilesD, Field_FabNytheraAccess_TilesD
	resource Field_FabNytheraReflection, Field_FabNytheraReflection
	resource Field_FabNytheraReflection_Palette, Field_FabNytheraReflection_Palette
	resource Field_FabNytheraReflection_TilesA, Field_FabNytheraReflection_TilesA
	resource Field_FabNytheraReflection_TilesB, Field_FabNytheraReflection_TilesB
	resource Field_FabNytheraReflection_TilesC, Field_FabNytheraReflection_TilesC
	resource Field_FabNytheraReflection_TilesD, Field_FabNytheraReflection_TilesD
	resource Field_FabNytheraSpillway, Field_FabNytheraSpillway
	resource Field_FabNytheraSpillway_Palette, Field_FabNytheraSpillway_Palette
	resource Field_FabNytheraSpillway_TilesA, Field_FabNytheraSpillway_TilesA
	resource Field_FabNytheraSpillway_TilesB, Field_FabNytheraSpillway_TilesB
	resource Field_FabNytheraSpillway_TilesC, Field_FabNytheraSpillway_TilesC
	resource Field_FabNytheraSpillway_TilesD, Field_FabNytheraSpillway_TilesD
	resource Field_FabNytheraReceiver, Field_FabNytheraReceiver
	resource Field_FabNytheraReceiver_Palette, Field_FabNytheraReceiver_Palette
	resource Field_FabNytheraReceiver_TilesA, Field_FabNytheraReceiver_TilesA
	resource Field_FabNytheraReceiver_TilesB, Field_FabNytheraReceiver_TilesB
	resource Field_FabNytheraReceiver_TilesC, Field_FabNytheraReceiver_TilesC
	resource Field_FabNytheraReceiver_TilesD, Field_FabNytheraReceiver_TilesD
	resource Field_FabObservatoryAscent, Field_FabObservatoryAscent
	resource Field_FabObservatoryAscent_Palette, Field_FabObservatoryAscent_Palette
	resource Field_FabObservatoryAscent_TilesA, Field_FabObservatoryAscent_TilesA
	resource Field_FabObservatoryAscent_TilesB, Field_FabObservatoryAscent_TilesB
	resource Field_FabObservatoryAscent_TilesC, Field_FabObservatoryAscent_TilesC
	resource Field_FabObservatoryAscent_TilesD, Field_FabObservatoryAscent_TilesD
	resource Field_FabObservatoryExterior, Field_FabObservatoryExterior
	resource Field_FabObservatoryExterior_Palette, Field_FabObservatoryExterior_Palette
	resource Field_FabObservatoryExterior_TilesA, Field_FabObservatoryExterior_TilesA
	resource Field_FabObservatoryExterior_TilesB, Field_FabObservatoryExterior_TilesB
	resource Field_FabObservatoryExterior_TilesC, Field_FabObservatoryExterior_TilesC
	resource Field_FabObservatoryExterior_TilesD, Field_FabObservatoryExterior_TilesD
	resource Field_FabGaolServiceLower, Field_FabGaolServiceLower
	resource Field_FabEldermere, Field_FabEldermere
	resource Field_FabEldermere_Palette, Field_FabEldermere_Palette
	resource Field_FabEldermere_TilesA, Field_FabEldermere_TilesA
	resource Field_FabEldermere_TilesB, Field_FabEldermere_TilesB
	resource Field_FabEldermere_TilesC, Field_FabEldermere_TilesC
	resource Field_FabEldermere_TilesD, Field_FabEldermere_TilesD
	resource Field_FabEldermereIn01, Field_FabEldermereIn01
	resource Field_FabEldermereIn02, Field_FabEldermereIn02
	resource Field_FabEldermereIn03, Field_FabEldermereIn03
	resource Field_FabEldermereIn04, Field_FabEldermereIn04
	resource Field_FabEldermereIn05, Field_FabEldermereIn05
	resource Field_FabEldermereIn06, Field_FabEldermereIn06
	resource Field_FabCaerVareth, Field_FabCaerVareth
	resource Field_FabCaerVarethIn01, Field_FabCaerVarethIn01
	resource Field_FabCaerVarethIn02, Field_FabCaerVarethIn02
	resource Field_FabCaerVarethIn03, Field_FabCaerVarethIn03
	resource Field_FabCaerVarethIn04, Field_FabCaerVarethIn04
	resource Field_FabCaerVarethIn05, Field_FabCaerVarethIn05
	resource Field_FabCaerVarethIn06, Field_FabCaerVarethIn06
	resource Field_FabCaerVarethIn07, Field_FabCaerVarethIn07
	resource Field_FabCaerVarethIn08, Field_FabCaerVarethIn08
	resource Field_FabCaerVarethIn09, Field_FabCaerVarethIn09
	resource Tileset_FabGaolServiceLowerPalette, Tileset_FabGaolServiceLowerPalette
	resource Tileset_FabGaolServiceLowerTilesA, Tileset_FabGaolServiceLowerTilesA
	resource Field_FabDunrathCitadelF1, Field_FabDunrathCitadelF1
	resource Field_FabDunrathCitadelF2, Field_FabDunrathCitadelF2
	resource Field_FabDunrathCitadelF3, Field_FabDunrathCitadelF3
	resource Field_FabHollowCrownF1, Field_FabHollowCrownF1
	resource Field_FabHollowCrownF2, Field_FabHollowCrownF2
	resource Field_FabSepulcherF1, Field_FabSepulcherF1
	resource Field_FabSepulcherF2, Field_FabSepulcherF2
	resource Field_FabCaerVareth_AtmospherePalette, Field_FabCaerVareth_AtmospherePalette
	resource Field_FabCaerVareth_AtmosphereTilesA, Field_FabCaerVareth_AtmosphereTilesA
	resource Field_FabCaerVareth_AtmosphereTilesB, Field_FabCaerVareth_AtmosphereTilesB
	resource Field_FabCaerVareth_AtmosphereTilesC, Field_FabCaerVareth_AtmosphereTilesC
	resource Field_FabRiftNexus_RefractionTilesA, Field_FabRiftNexus_RefractionTilesA
	resource Field_FabGaolDetention, Field_FabGaolDetention
	resource Tileset_FabGaolDetentionPalette, Tileset_FabGaolDetentionPalette
	resource Tileset_FabGaolDetentionTilesA, Tileset_FabGaolDetentionTilesA
	resource Overlay557, Resource_Overlay557
	resource Tileset_EditorOssuaryPalette, Tileset_EditorOssuaryPalette
	resource WiseOneSprites, Monster_WiseOneSprites
	resource Overlay55A, Resource_Overlay55A
	resource AnotherValeBackdrop, Battle_AnotherValeBackdrop
	resource Overlay55C, Resource_Overlay55C
	resource PerspectiveDataLower, Field_PerspectiveDataLower
	resource WorldMapPaletteLower, WorldMap_PaletteLower
	resource WorldMapPictureLower, Field_WorldMapPictureLower
	resource JezeraSprites, Monster_JezeraSprites
	resource Field_FabHarbourMercy, Field_FabHarbourMercy
	resource Field_FabHarbourMercy_Palette, Field_FabHarbourMercy_Palette
	resource Field_FabHollowCrownF1_Palette, Field_FabHollowCrownF1_Palette
	resource Field_FabSepulcherF1_Palette, Field_FabSepulcherF1_Palette
	resource Field_FabSepulcherF2_Palette, Field_FabSepulcherF2_Palette
	resource Field_FabCaerVarethRooms_Palette, Field_FabCourtRooms_Palette @ no room uses it now; it keeps its number
	resource Field_FabVeylanRooms_Palette, Field_FabVeylanRooms_Palette
	resource Field_FabVeylanRooms_TilesA, Field_FabVeylanRooms_TilesA
	resource Field_FabVeylanRooms_TilesB, Field_FabVeylanRooms_TilesB
	resource Field_FabVeylanRooms_TilesC, Field_FabVeylanRooms_TilesC
	resource Field_FabVeylanRooms_TilesD, Field_FabVeylanRooms_TilesD
	resource Field_FabCabinRooms_Palette, Field_FabCabinRooms_Palette
	resource Field_FabCabinRooms_TilesA, Field_FabCabinRooms_TilesA
	resource Field_FabCabinRooms_TilesB, Field_FabCabinRooms_TilesB
	resource Field_FabCabinRooms_TilesC, Field_FabCabinRooms_TilesC
	resource Field_FabCabinRooms_TilesD, Field_FabCabinRooms_TilesD
	resource NerethGroundBackdrop, Battle_NerethGroundBackdrop
	resource TlaWolfSprites, Monster_TlaWolfSprites
	resource TlaWyvernSprites, Monster_TlaWyvernSprites
	resource TlaLittleDeathSprites, Monster_TlaLittleDeathSprites
	resource TlaSoulArmySprites, Monster_TlaSoulArmySprites
	resource TlaCrownArmorSprites, Monster_TlaCrownArmorSprites
	resource TlaSentinelSprites, Monster_TlaSentinelSprites
	resource SwordswomanSprites, Monster_SwordswomanSprites
	resource HeadsmanSprites, Monster_HeadsmanSprites
	resource HornRaptorSprites, Monster_HornRaptorSprites
	resource Field_FabCourtRooms_Palette, Field_FabCourtRooms_Palette
	resource Field_FabCourtRooms_TilesA, Field_FabCourtRooms_TilesA
	resource Field_FabCourtRooms_TilesB, Field_FabCourtRooms_TilesB
	resource Field_FabCourtRooms_TilesC, Field_FabCourtRooms_TilesC
	resource Field_FabCourtRooms_TilesD, Field_FabCourtRooms_TilesD
	resource NerethDeckBackdrop, Battle_NerethDeckBackdrop
	resource WreckerSprites, Monster_WreckerSprites
	resource ReefbackSprites, Monster_ReefbackSprites
	resource LampJellySprites, Monster_LampJellySprites
	resource Field_FabEndlessStair, Field_FabEndlessStair
	resource Field_FabEndlessStair_Palette, Field_FabEndlessStair_Palette
	resource Field_FabEndlessStair_TilesA, Field_FabEndlessStair_TilesA
	resource Field_FabEndlessStair_TilesB, Field_FabEndlessStair_TilesB
	resource Field_FabEndlessStair_TilesC, Field_FabEndlessStair_TilesC
	resource Field_FabEndlessStair_TilesD, Field_FabEndlessStair_TilesD
	resource Field_FabCaerVarethIn10, Field_FabCaerVarethIn10
	resource Field_FabBleakwatch, Field_FabBleakwatch
	resource Field_FabBleakwatch_Palette, Field_FabBleakwatch_Palette
	resource Field_FabBleakwatch_TilesA, Field_FabBleakwatch_TilesA
	resource Field_FabBleakwatch_TilesB, Field_FabBleakwatch_TilesB
	resource Field_FabBleakwatch_TilesC, Field_FabBleakwatch_TilesC
	resource Field_FabBleakwatch_TilesD, Field_FabBleakwatch_TilesD
	resource Field_FabBleakwatchRooms, Field_FabBleakwatchRooms
	resource Field_FabBleakwatchRooms_Palette, Field_FabBleakwatchRooms_Palette
	resource Field_FabBleakwatchRooms_TilesA, Field_FabBleakwatchRooms_TilesA
	resource Field_FabBleakwatchRooms_TilesB, Field_FabBleakwatchRooms_TilesB
	resource Field_FabBleakwatchRooms_TilesC, Field_FabBleakwatchRooms_TilesC
	resource Field_FabBleakwatchRooms_TilesD, Field_FabBleakwatchRooms_TilesD
	resource Field_FabWeighhouse, Field_FabWeighhouse
	resource Field_FabWeighhouse_Palette, Field_FabWeighhouse_Palette
	resource Field_FabWeighhouse_TilesA, Field_FabWeighhouse_TilesA
	resource Field_FabWeighhouse_TilesB, Field_FabWeighhouse_TilesB
	resource Field_FabWeighhouse_TilesC, Field_FabWeighhouse_TilesC
	resource Field_FabWeighhouse_TilesD, Field_FabWeighhouse_TilesD
	resource Field_FabMirehaven, Field_FabMirehaven
	resource Field_FabMirehaven_Palette, Field_FabMirehaven_Palette
	resource Field_FabMirehaven_TilesA, Field_FabMirehaven_TilesA
	resource Field_FabMirehaven_TilesB, Field_FabMirehaven_TilesB
	resource Field_FabMirehaven_TilesC, Field_FabMirehaven_TilesC
	resource Field_FabMirehaven_TilesD, Field_FabMirehaven_TilesD
	resource Field_FabMirehavenRooms, Field_FabMirehavenRooms
	resource Field_FabMirehavenRooms_Palette, Field_FabMirehavenRooms_Palette
	resource Field_FabMirehavenRooms_TilesA, Field_FabMirehavenRooms_TilesA
	resource Field_FabMirehavenRooms_TilesB, Field_FabMirehavenRooms_TilesB
	resource Field_FabMirehavenRooms_TilesC, Field_FabMirehavenRooms_TilesC
	resource Field_FabMirehavenRooms_TilesD, Field_FabMirehavenRooms_TilesD
	resource CorvusSprites, Monster_CorvusSprites
	resource SaltWardenSprites, Monster_SaltWardenSprites
	resource Field_FabSilentThreshold, Field_FabSilentThreshold
	resource Field_FabSilentThreshold_Palette, Field_FabSilentThreshold_Palette
	resource Field_FabSilentThreshold_TilesA, Field_FabSilentThreshold_TilesA
	resource Field_FabSilentThreshold_TilesB, Field_FabSilentThreshold_TilesB
	resource Field_FabSilentThreshold_TilesC, Field_FabSilentThreshold_TilesC
	resource Field_FabSilentThreshold_TilesD, Field_FabSilentThreshold_TilesD
	resource Field_FabThresholdStones, Field_FabThresholdStones
	resource Field_FabThresholdStones_Palette, Field_FabThresholdStones_Palette
	resource Field_FabThresholdStones_TilesA, Field_FabThresholdStones_TilesA
	resource Field_FabThresholdStones_TilesB, Field_FabThresholdStones_TilesB
	resource Field_FabThresholdStones_TilesC, Field_FabThresholdStones_TilesC
	resource Field_FabThresholdStones_TilesD, Field_FabThresholdStones_TilesD
	resource NerethShoreBackdrop, Battle_NerethShoreBackdrop
	resource NerethSeaCaveBackdrop, Battle_NerethSeaCaveBackdrop
	resource MaelisSprites, Monster_MaelisSprites
	resource VaelenSprites, Monster_VaelenSprites
	resource Field_FabLaidTable, Field_FabLaidTable
	resource Field_FabLaidTable_Palette, Field_FabLaidTable_Palette
	resource Field_FabLaidTable_TilesA, Field_FabLaidTable_TilesA
	resource Field_FabLaidTable_TilesB, Field_FabLaidTable_TilesB
	resource Field_FabLaidTable_TilesC, Field_FabLaidTable_TilesC
	resource Field_FabLaidTable_TilesD, Field_FabLaidTable_TilesD
	resource Field_FabSaltVein, Field_FabSaltVein
	resource Field_FabSaltVein_Palette, Field_FabSaltVein_Palette
	resource Field_FabSaltVein_TilesA, Field_FabSaltVein_TilesA
	resource Field_FabSaltVein_TilesB, Field_FabSaltVein_TilesB
	resource Field_FabSaltVein_TilesC, Field_FabSaltVein_TilesC
	resource Field_FabSaltVein_TilesD, Field_FabSaltVein_TilesD
	resource SaltmawSprites, Monster_SaltmawSprites
	resource SaltLouseSprites, Monster_SaltLouseSprites
	resource NerethSaltBackdrop, Battle_NerethSaltBackdrop
	resource Field_FabAqueduct, Field_FabAqueduct
	resource Field_FabAqueduct_Palette, Field_FabAqueduct_Palette
	resource Field_FabAqueduct_TilesA, Field_FabAqueduct_TilesA
	resource Field_FabAqueduct_TilesB, Field_FabAqueduct_TilesB
	resource Field_FabAqueduct_TilesC, Field_FabAqueduct_TilesC
	resource Field_FabAqueduct_TilesD, Field_FabAqueduct_TilesD
	resource Field_FabCistern, Field_FabCistern
	resource Field_FabCistern_Palette, Field_FabCistern_Palette
	resource Field_FabCistern_TilesA, Field_FabCistern_TilesA
	resource Field_FabCistern_TilesB, Field_FabCistern_TilesB
	resource Field_FabCistern_TilesC, Field_FabCistern_TilesC
	resource Field_FabCistern_TilesD, Field_FabCistern_TilesD
	resource Field_FabOssuary, Field_FabOssuary
	resource Field_FabOssuary_Palette, Field_FabOssuary_Palette
	resource Field_FabOssuary_TilesA, Field_FabOssuary_TilesA
	resource Field_FabOssuary_TilesB, Field_FabOssuary_TilesB
	resource Field_FabOssuary_TilesC, Field_FabOssuary_TilesC
	resource Field_FabOssuary_TilesD, Field_FabOssuary_TilesD
	resource Field_FabSurvey, Field_FabSurvey
	resource Field_FabSurvey_Palette, Field_FabSurvey_Palette
	resource Field_FabSurvey_TilesA, Field_FabSurvey_TilesA
	resource Field_FabSurvey_TilesB, Field_FabSurvey_TilesB
	resource Field_FabSurvey_TilesC, Field_FabSurvey_TilesC
	resource Field_FabSurvey_TilesD, Field_FabSurvey_TilesD
	resource Field_FabDeepberth, Field_FabDeepberth
	resource Field_FabDeepberth_Palette, Field_FabDeepberth_Palette
	resource Field_FabDeepberth_TilesA, Field_FabDeepberth_TilesA
	resource Field_FabDeepberth_TilesB, Field_FabDeepberth_TilesB
	resource Field_FabDeepberth_TilesC, Field_FabDeepberth_TilesC
	resource Field_FabDeepberth_TilesD, Field_FabDeepberth_TilesD
	resource Overlay5E8, Resource_Overlay5E8 @ Zealandia (scene/zealandia.c)
	resource Field_FabDeepberthRooms, Field_FabDeepberthRooms
	resource Field_FabDeepberthRooms_Palette, Field_FabDeepberthRooms_Palette
	resource Field_FabDeepberthRooms_TilesA, Field_FabDeepberthRooms_TilesA
	resource Field_FabDeepberthRooms_TilesB, Field_FabDeepberthRooms_TilesB
	resource Field_FabDeepberthRooms_TilesC, Field_FabDeepberthRooms_TilesC
	resource Field_FabDeepberthRooms_TilesD, Field_FabDeepberthRooms_TilesD
	resource Field_FabDeepberthShip, Field_FabDeepberthShip
	resource Field_FabDeepberthShip_Palette, Field_FabDeepberthShip_Palette
	resource Field_FabDeepberthShip_TilesA, Field_FabDeepberthShip_TilesA
	resource Field_FabDeepberthShip_TilesB, Field_FabDeepberthShip_TilesB
	resource Field_FabDeepberthShip_TilesC, Field_FabDeepberthShip_TilesC
	resource Field_FabDeepberthShip_TilesD, Field_FabDeepberthShip_TilesD
	resource Field_FabShoal, Field_FabShoal
	resource Field_FabShoal_Palette, Field_FabShoal_Palette
	resource Field_FabShoal_TilesA, Field_FabShoal_TilesA
	resource Field_FabShoal_TilesB, Field_FabShoal_TilesB
	resource Field_FabShoal_TilesC, Field_FabShoal_TilesC
	resource Field_FabShoal_TilesD, Field_FabShoal_TilesD
	resource Field_FabShoalRooms, Field_FabShoalRooms
	resource Field_FabShoalRooms_Palette, Field_FabShoalRooms_Palette
	resource Field_FabShoalRooms_TilesA, Field_FabShoalRooms_TilesA
	resource Field_FabShoalRooms_TilesB, Field_FabShoalRooms_TilesB
	resource Field_FabShoalRooms_TilesC, Field_FabShoalRooms_TilesC
	resource Field_FabShoalRooms_TilesD, Field_FabShoalRooms_TilesD
	resource Field_FabLockworks, Field_FabLockworks
	resource Field_FabLockworks_Palette, Field_FabLockworks_Palette
	resource Field_FabLockworks_TilesA, Field_FabLockworks_TilesA
	resource Field_FabLockworks_TilesB, Field_FabLockworks_TilesB
	resource Field_FabLockworks_TilesC, Field_FabLockworks_TilesC
	resource Field_FabLockworks_TilesD, Field_FabLockworks_TilesD
	resource DreskSprites, Monster_DreskSprites
	resource DrillKeeperSprites, Monster_DrillKeeperSprites
	resource NerethDrillBackdrop, Battle_NerethDrillBackdrop
	resource Field_FabTrench, Field_FabTrench
	resource Field_FabTrench_Palette, Field_FabTrench_Palette
	resource Field_FabTrench_TilesA, Field_FabTrench_TilesA
	resource Field_FabTrench_TilesB, Field_FabTrench_TilesB
	resource Field_FabTrench_TilesC, Field_FabTrench_TilesC
	resource Field_FabTrench_TilesD, Field_FabTrench_TilesD
	resource LampMothSprites, Monster_LampMothSprites
	resource SootMothSprites, Monster_SootMothSprites
	resource NerethTrenchBackdrop, Battle_NerethTrenchBackdrop
	resource Overlay613, Resource_Overlay613 @ the Drowned Reach (scene/drowned_reach.c)
	resource Field_FabLastQuays, Field_FabLastQuays
	resource Field_FabLastQuays_Palette, Field_FabLastQuays_Palette
	resource Field_FabLastQuays_TilesA, Field_FabLastQuays_TilesA
	resource Field_FabLastQuays_TilesB, Field_FabLastQuays_TilesB
	resource Field_FabLastQuays_TilesC, Field_FabLastQuays_TilesC
	resource Field_FabLastQuays_TilesD, Field_FabLastQuays_TilesD
	resource WorldMapTilesLowerC, WorldMap_TilesLowerC
	resource WorldMapTilesLowerD, WorldMap_TilesLowerD
	resource AchlysSprites, Monster_AchlysSprites
	resource LetheSprites, Monster_LetheSprites
	resource NemesisSprites, Monster_NemesisSprites
	resource KingsSoldierSprites, Monster_KingsSoldierSprites
	resource Tileset_EditorVeilrestExteriorTilesA, Tileset_EditorVeilrestExteriorTilesA
	resource Tileset_EditorVeilrestExteriorTilesB, Tileset_EditorVeilrestExteriorTilesB
	resource Tileset_EditorVeilrestExteriorTilesC, Tileset_EditorVeilrestExteriorTilesC
	resource Tileset_EditorVeilrestExteriorTilesD, Tileset_EditorVeilrestExteriorTilesD
	resource Field_FabRiftNexus_Palette, Field_FabRiftNexus_Palette
	resource Field_FabRiftNexus_TornTilesB, Field_FabRiftNexus_TornTilesB
	resource Field_FabQuaysRooms, Field_FabQuaysRooms
	resource Field_FabQuaysRooms_Palette, Field_FabQuaysRooms_Palette
	resource Field_FabQuaysRooms_TilesA, Field_FabQuaysRooms_TilesA
	resource Field_FabQuaysRooms_TilesB, Field_FabQuaysRooms_TilesB
	resource Field_FabQuaysRooms_TilesC, Field_FabQuaysRooms_TilesC
	resource Field_FabQuaysRooms_TilesD, Field_FabQuaysRooms_TilesD
	resource Field_FabLowerQuays, Field_FabLowerQuays
	resource Field_FabLowerQuays_Palette, Field_FabLowerQuays_Palette
	resource Field_FabLowerQuays_TilesA, Field_FabLowerQuays_TilesA
	resource Field_FabLowerQuays_TilesB, Field_FabLowerQuays_TilesB
	resource Field_FabLowerQuays_TilesC, Field_FabLowerQuays_TilesC
	resource Field_FabLowerQuays_TilesD, Field_FabLowerQuays_TilesD
	resource Field_FabLowerQuaysDry, Field_FabLowerQuaysDry
	resource Field_FabLowerQuaysDry_Palette, Field_FabLowerQuaysDry_Palette
	resource Field_FabLowerQuaysDry_TilesA, Field_FabLowerQuaysDry_TilesA
	resource Field_FabLowerQuaysDry_TilesB, Field_FabLowerQuaysDry_TilesB
	resource Field_FabLowerQuaysDry_TilesC, Field_FabLowerQuaysDry_TilesC
	resource Field_FabLowerQuaysDry_TilesD, Field_FabLowerQuaysDry_TilesD
	resource Field_FabLowerRooms, Field_FabLowerRooms
	resource Field_FabLowerRooms_Palette, Field_FabLowerRooms_Palette
	resource Field_FabLowerRooms_TilesA, Field_FabLowerRooms_TilesA
	resource Field_FabLowerRooms_TilesB, Field_FabLowerRooms_TilesB
	resource Field_FabLowerRooms_TilesC, Field_FabLowerRooms_TilesC
	resource Field_FabLowerRooms_TilesD, Field_FabLowerRooms_TilesD
	resource Field_FabUndertow, Field_FabUndertow
	resource Field_FabUndertow_Palette, Field_FabUndertow_Palette
	resource Field_FabUndertow_TilesA, Field_FabUndertow_TilesA
	resource Field_FabUndertow_TilesB, Field_FabUndertow_TilesB
	resource Field_FabUndertow_TilesC, Field_FabUndertow_TilesC
	resource Field_FabUndertow_TilesD, Field_FabUndertow_TilesD
	resource MakariaSprites, Monster_MakariaSprites
	resource KeresSprites, Monster_KeresSprites
	resource MelinoeSprites, Monster_MelinoeSprites
	resource AlectoSprites, Monster_AlectoSprites
	resource UndertowSprites, Monster_UndertowSprites
	resource DrainUrchinSprites, Monster_DrainUrchinSprites
	resource SluiceCrabSprites, Monster_SluiceCrabSprites
	resource PipeSnailSprites, Monster_PipeSnailSprites
	resource Field_FabInfirmary, Field_FabInfirmary
	resource Field_FabInfirmary_Palette, Field_FabInfirmary_Palette
	resource Field_FabInfirmary_TilesA, Field_FabInfirmary_TilesA
	resource Field_FabInfirmary_TilesB, Field_FabInfirmary_TilesB
	resource Field_FabInfirmary_TilesC, Field_FabInfirmary_TilesC
	resource Field_FabInfirmary_TilesD, Field_FabInfirmary_TilesD
	resource Field_FabHighRoost, Field_FabHighRoost
	resource Field_FabHighRoost_Palette, Field_FabHighRoost_Palette
	resource Field_FabHighRoost_TilesA, Field_FabHighRoost_TilesA
	resource Field_FabHighRoost_TilesB, Field_FabHighRoost_TilesB
	resource Field_FabHighRoost_TilesC, Field_FabHighRoost_TilesC
	resource Field_FabHighRoost_TilesD, Field_FabHighRoost_TilesD
	resource Field_FabHighRoostHuts, Field_FabHighRoostHuts
	resource Field_FabHighRoostHuts_Palette, Field_FabHighRoostHuts_Palette
	resource Field_FabHighRoostHuts_TilesA, Field_FabHighRoostHuts_TilesA
	resource Field_FabHighRoostHuts_TilesB, Field_FabHighRoostHuts_TilesB
	resource Field_FabHighRoostHuts_TilesC, Field_FabHighRoostHuts_TilesC
	resource Field_FabHighRoostHuts_TilesD, Field_FabHighRoostHuts_TilesD
	resource KrakenRightSprites, Monster_KrakenRightSprites
	resource FusionDragonRightSprites, Monster_FusionDragonRightSprites
	resource Field_FabReedhaven, Field_FabReedhaven
	resource Field_FabReedhaven_Palette, Field_FabReedhaven_Palette
	resource Field_FabReedhaven_TilesA, Field_FabReedhaven_TilesA
	resource Field_FabReedhaven_TilesB, Field_FabReedhaven_TilesB
	resource Field_FabReedhaven_TilesC, Field_FabReedhaven_TilesC
	resource Field_FabReedhaven_TilesD, Field_FabReedhaven_TilesD
	resource Field_FabReedhavenHut, Field_FabReedhavenHut
	resource Field_FabReedhavenHut_Palette, Field_FabReedhavenHut_Palette
	resource Field_FabReedhavenHut_TilesA, Field_FabReedhavenHut_TilesA
	resource Field_FabReedhavenHut_TilesB, Field_FabReedhavenHut_TilesB
	resource Field_FabReedhavenHut_TilesC, Field_FabReedhavenHut_TilesC
	resource Field_FabReedhavenHut_TilesD, Field_FabReedhavenHut_TilesD
	resource Field_FabCascadeGrotto, Field_FabCascadeGrotto
	resource Field_FabCascadeGrotto_Palette, Field_FabCascadeGrotto_Palette
	resource Field_FabCascadeGrotto_TilesA, Field_FabCascadeGrotto_TilesA
	resource Field_FabCascadeGrotto_TilesB, Field_FabCascadeGrotto_TilesB
	resource Field_FabCascadeGrotto_TilesC, Field_FabCascadeGrotto_TilesC
	resource Field_FabCascadeGrotto_TilesD, Field_FabCascadeGrotto_TilesD
	resource Field_FabRopeBridge, Field_FabRopeBridge
	resource Field_FabRopeBridge_Palette, Field_FabRopeBridge_Palette
	resource Field_FabRopeBridge_TilesA, Field_FabRopeBridge_TilesA
	resource Field_FabRopeBridge_TilesB, Field_FabRopeBridge_TilesB
	resource Field_FabRopeBridge_TilesC, Field_FabRopeBridge_TilesC
	resource Field_FabRopeBridge_TilesD, Field_FabRopeBridge_TilesD
	resource Overlay678, Resource_Overlay678 @ the Cascade Grotto (scene/cascade_grotto.c)
	resource FallsHeronSprites, Monster_FallsHeronSprites
	resource GrottoMawSprites, Monster_GrottoMawSprites
	resource WheelbackSprites, Monster_WheelbackSprites
	resource Field_FabDuskwatch, Field_FabDuskwatch
	resource Field_FabDuskwatch_Palette, Field_FabDuskwatch_Palette
	resource Field_FabDuskwatch_TilesA, Field_FabDuskwatch_TilesA
	resource Field_FabDuskwatch_TilesB, Field_FabDuskwatch_TilesB
	resource Field_FabDuskwatch_TilesC, Field_FabDuskwatch_TilesC
	resource Field_FabDuskwatch_TilesD, Field_FabDuskwatch_TilesD
	resource Field_FabDuskwatchRooms, Field_FabDuskwatchRooms
	resource Field_FabDuskwatchRooms_Palette, Field_FabDuskwatchRooms_Palette
	resource Field_FabDuskwatchRooms_TilesA, Field_FabDuskwatchRooms_TilesA
	resource Field_FabDuskwatchRooms_TilesB, Field_FabDuskwatchRooms_TilesB
	resource Field_FabDuskwatchRooms_TilesC, Field_FabDuskwatchRooms_TilesC
	resource Field_FabDuskwatchRooms_TilesD, Field_FabDuskwatchRooms_TilesD
	resource Overlay688, Resource_Overlay688 @ Namaris (scene/namaris.c)
	resource Field_FabVioletForest, Field_FabVioletForest
	resource Field_FabVioletForest_Palette, Field_FabVioletForest_Palette
	resource Field_FabVioletForest_TilesA, Field_FabVioletForest_TilesA
	resource Field_FabVioletForest_TilesB, Field_FabVioletForest_TilesB
	resource Field_FabVioletForest_TilesC, Field_FabVioletForest_TilesC
	resource Field_FabVioletForest_TilesD, Field_FabVioletForest_TilesD
	resource Overlay68F, Resource_Overlay68F @ the violet forest (scene/violet_forest.c)
	resource Field_FabSolace, Field_FabSolace
	resource Field_FabSolace_Palette, Field_FabSolace_Palette
	resource Field_FabSolace_TilesA, Field_FabSolace_TilesA
	resource Field_FabSolace_TilesB, Field_FabSolace_TilesB
	resource Field_FabSolace_TilesC, Field_FabSolace_TilesC
	resource Field_FabSolace_TilesD, Field_FabSolace_TilesD
	resource Field_FabSolaceHut, Field_FabSolaceHut
	resource Field_FabSolaceHut_Palette, Field_FabSolaceHut_Palette
	resource Field_FabSolaceHut_TilesA, Field_FabSolaceHut_TilesA
	resource Field_FabSolaceHut_TilesB, Field_FabSolaceHut_TilesB
	resource Field_FabSolaceHut_TilesC, Field_FabSolaceHut_TilesC
	resource Field_FabSolaceHut_TilesD, Field_FabSolaceHut_TilesD
	resource Overlay69C, Resource_Overlay69C @ Solace-Terrace (scene/solace.c)
	resource Field_FabCanyon, Field_FabCanyon
	resource Field_FabCanyon_Palette, Field_FabCanyon_Palette
	resource Field_FabCanyon_TilesA, Field_FabCanyon_TilesA
	resource Field_FabCanyon_TilesB, Field_FabCanyon_TilesB
	resource Field_FabCanyon_TilesC, Field_FabCanyon_TilesC
	resource Field_FabCanyon_TilesD, Field_FabCanyon_TilesD
	resource Overlay6A3, Resource_Overlay6A3 @ Ropewalk Canyon (scene/canyon.c)
	resource CliffApeSprites, Monster_CliffApeSprites
	resource FrostTrunkSprites, Monster_FrostTrunkSprites
	resource Field_FabCathedral, Field_FabCathedral
	resource Field_FabCathedral_Palette, Field_FabCathedral_Palette
	resource Field_FabCathedral_TilesA, Field_FabCathedral_TilesA
	resource Field_FabCathedral_TilesB, Field_FabCathedral_TilesB
	resource Field_FabCathedral_TilesC, Field_FabCathedral_TilesC
	resource Field_FabCathedral_TilesD, Field_FabCathedral_TilesD
	resource Field_FabSunRoom, Field_FabSunRoom
	resource Field_FabSunRoom_Palette, Field_FabSunRoom_Palette
	resource Field_FabSunRoom_TilesA, Field_FabSunRoom_TilesA
	resource Field_FabSunRoom_TilesB, Field_FabSunRoom_TilesB
	resource Field_FabSunRoom_TilesC, Field_FabSunRoom_TilesC
	resource Field_FabSunRoom_TilesD, Field_FabSunRoom_TilesD
	resource Overlay6B2, Resource_Overlay6B2 @ the Cathedral of the Unsetting Flame (scene/cathedral.c)
	resource Field_FabFoundry, Field_FabFoundry
	resource Field_FabFoundry_Palette, Field_FabFoundry_Palette
	resource Field_FabFoundry_TilesA, Field_FabFoundry_TilesA
	resource Field_FabFoundry_TilesB, Field_FabFoundry_TilesB
	resource Field_FabFoundry_TilesC, Field_FabFoundry_TilesC
	resource Field_FabFoundry_TilesD, Field_FabFoundry_TilesD
	resource Field_FabFoundryHeart, Field_FabFoundryHeart
	resource Field_FabFoundryHeart_Palette, Field_FabFoundryHeart_Palette
	resource Field_FabFoundryHeart_TilesA, Field_FabFoundryHeart_TilesA
	resource Field_FabFoundryHeart_TilesB, Field_FabFoundryHeart_TilesB
	resource Field_FabFoundryHeart_TilesC, Field_FabFoundryHeart_TilesC
	resource Field_FabFoundryHeart_TilesD, Field_FabFoundryHeart_TilesD
	resource Overlay6BF, Resource_Overlay6BF @ the Mirror-Foundry (scene/foundry.c)
	resource SnowJackalSprites, Monster_SnowJackalSprites
	resource RimeVultureSprites, Monster_RimeVultureSprites
	resource ThicketImpSprites, Monster_ThicketImpSprites
	resource ChoirKnightSprites, Monster_ChoirKnightSprites
	resource SlagScorpionSprites, Monster_SlagScorpionSprites
	resource StokerSprites, Monster_StokerSprites
	resource NightOrbSprites, Monster_NightOrbSprites
	resource GraveSpriteSprites, Monster_GraveSpriteSprites
	resource RustBeetleSprites, Monster_RustBeetleSprites
	resource CisternDrakeSprites, Monster_CisternDrakeSprites
	resource LanternMoleSprites, Monster_LanternMoleSprites
	resource DustScorpionSprites, Monster_DustScorpionSprites
	resource SundialHawkSprites, Monster_SundialHawkSprites
	resource RiteKeeperSprites, Monster_RiteKeeperSprites
	resource SanctumFiendSprites, Monster_SanctumFiendSprites
	resource NerethCathedralBackdrop, Battle_NerethCathedralBackdrop
	resource NerethFoundryBackdrop, Battle_NerethFoundryBackdrop
	resource NerethCanyonBackdrop, Battle_NerethCanyonBackdrop
	resource NerethForestBackdrop, Battle_NerethForestBackdrop
	resource NerethGrottoBackdrop, Battle_NerethGrottoBackdrop
	resource NerethNamarisBackdrop, Battle_NerethNamarisBackdrop
	resource NerethZealandiaBackdrop, Battle_NerethZealandiaBackdrop
	resource OssuaryBackdrop, Battle_OssuaryBackdrop
	resource NytheraBackdrop, Battle_NytheraBackdrop
	resource ObservatoryBackdrop, Battle_ObservatoryBackdrop
	resource HollowCrownBackdrop, Battle_HollowCrownBackdrop
	resource SepulcherBackdrop, Battle_SepulcherBackdrop
	resource AqueductBackdrop, Battle_AqueductBackdrop
	resource SurveyCavernBackdrop, Battle_SurveyCavernBackdrop
	resource ObservatoryCliffsBackdrop, Battle_ObservatoryCliffsBackdrop
	resource RareLonglegsSprites, Monster_RareLonglegsSprites
	resource RareOldBriarSprites, Monster_RareOldBriarSprites
	resource RareGrummSprites, Monster_RareGrummSprites
	resource RareLinenJackSprites, Monster_RareLinenJackSprites
	resource RareMarrowSprites, Monster_RareMarrowSprites
	resource RareBrandSprites, Monster_RareBrandSprites
	resource RareVerdigrisSprites, Monster_RareVerdigrisSprites
	resource RareKingsmaneSprites, Monster_RareKingsmaneSprites
	resource RareHobnailSprites, Monster_RareHobnailSprites
	resource RareDeepwingSprites, Monster_RareDeepwingSprites
	resource RareBurrtailSprites, Monster_RareBurrtailSprites
	resource RareOldGoldSprites, Monster_RareOldGoldSprites
	resource SaltpawSprites, Monster_SaltpawSprites
	resource FalseLampSprites, Monster_FalseLampSprites
	resource OldThatchSprites, Monster_OldThatchSprites
	resource BakerSprites, Monster_BakerSprites
	resource NerethHouseBackdrop, Battle_NerethHouseBackdrop
	resource KaelenSprites, Monster_KaelenSprites
	resource PersephoneSprites, Monster_PersephoneSprites
	resource Field_FabBrennaForge, Field_FabBrennaForge
	resource Field_FabBrennaForge_Palette, Field_FabBrennaForge_Palette
	resource Field_FabBrennaForge_TilesA, Field_FabBrennaForge_TilesA
	resource Field_FabBrennaForge_TilesB, Field_FabBrennaForge_TilesB
	resource Field_FabBrennaForge_TilesC, Field_FabBrennaForge_TilesC
	resource Field_FabBrennaForge_TilesD, Field_FabBrennaForge_TilesD
	resource CinderbackSprites, Monster_CinderbackSprites
	resource Field_FabCinderpost, Field_FabCinderpost
	resource Field_FabCinderpost_Palette, Field_FabCinderpost_Palette
	resource Field_FabCinderpost_TilesA, Field_FabCinderpost_TilesA
	resource Field_FabCinderpost_TilesB, Field_FabCinderpost_TilesB
	resource Field_FabCinderpost_TilesC, Field_FabCinderpost_TilesC
	resource Field_FabCinderpost_TilesD, Field_FabCinderpost_TilesD
	resource Overlay6FE, Resource_Overlay6FE @ the Obsidian Expanse (scene/obsidian.c)
	resource Field_FabBrokenPillar, Field_FabBrokenPillar
	resource Field_FabBrokenPillar_Palette, Field_FabBrokenPillar_Palette
	resource Field_FabBrokenPillar_TilesA, Field_FabBrokenPillar_TilesA
	resource Field_FabBrokenPillar_TilesB, Field_FabBrokenPillar_TilesB
	resource Field_FabBrokenPillar_TilesC, Field_FabBrokenPillar_TilesC
	resource Field_FabBrokenPillar_TilesD, Field_FabBrokenPillar_TilesD
	resource Field_FabLavaAltar, Field_FabLavaAltar
	resource Field_FabLavaAltar_Palette, Field_FabLavaAltar_Palette
	resource Field_FabLavaAltar_TilesA, Field_FabLavaAltar_TilesA
	resource Field_FabLavaAltar_TilesB, Field_FabLavaAltar_TilesB
	resource Field_FabLavaAltar_TilesC, Field_FabLavaAltar_TilesC
	resource Field_FabLavaAltar_TilesD, Field_FabLavaAltar_TilesD
	resource Field_FabWarningGalleries, Field_FabWarningGalleries
	resource Field_FabWarningGalleries_Palette, Field_FabWarningGalleries_Palette
	resource Field_FabWarningGalleries_TilesA, Field_FabWarningGalleries_TilesA
	resource Field_FabWarningGalleries_TilesB, Field_FabWarningGalleries_TilesB
	resource Field_FabWarningGalleries_TilesC, Field_FabWarningGalleries_TilesC
	resource Field_FabWarningGalleries_TilesD, Field_FabWarningGalleries_TilesD
	resource Field_FabTheSeal, Field_FabTheSeal
	resource Field_FabTheSeal_Palette, Field_FabTheSeal_Palette
	resource Field_FabTheSeal_TilesA, Field_FabTheSeal_TilesA
	resource Field_FabTheSeal_TilesB, Field_FabTheSeal_TilesB
	resource Field_FabTheSeal_TilesC, Field_FabTheSeal_TilesC
	resource Field_FabTheSeal_TilesD, Field_FabTheSeal_TilesD
	resource NerethMineBackdrop, Battle_NerethMineBackdrop
	resource NerethSealBackdrop, Battle_NerethSealBackdrop
	resource GlassbackSprites, Monster_GlassbackSprites
	resource Field_FabSunSide, Field_FabSunSide
	resource Field_FabSunSide_Palette, Field_FabSunSide_Palette
	resource Field_FabSunSide_TilesA, Field_FabSunSide_TilesA
	resource Field_FabSunSide_TilesB, Field_FabSunSide_TilesB
	resource Field_FabSunSide_TilesC, Field_FabSunSide_TilesC
	resource Field_FabSunSide_TilesD, Field_FabSunSide_TilesD
	resource Field_FabDunrathCitadelF1_Palette, Field_FabDunrathCitadelF1_Palette
	resource Field_FabDunrathCitadelF1_TilesA, Field_FabDunrathCitadelF1_TilesA
	resource Field_FabDunrathCitadelF1_TilesB, Field_FabDunrathCitadelF1_TilesB
	resource Field_FabDunrathCitadelF1_TilesC, Field_FabDunrathCitadelF1_TilesC
	resource Field_FabDunrathCitadelF1_TilesD, Field_FabDunrathCitadelF1_TilesD
	resource Field_FabDunrathCitadelF2_Palette, Field_FabDunrathCitadelF2_Palette
	resource Field_FabDunrathCitadelF2_TilesA, Field_FabDunrathCitadelF2_TilesA
	resource Field_FabDunrathCitadelF2_TilesB, Field_FabDunrathCitadelF2_TilesB
	resource Field_FabDunrathCitadelF2_TilesC, Field_FabDunrathCitadelF2_TilesC
	resource Field_FabDunrathCitadelF2_TilesD, Field_FabDunrathCitadelF2_TilesD
	resource Field_FabDunrathCitadelF3_Palette, Field_FabDunrathCitadelF3_Palette
	resource Field_FabDunrathCitadelF3_TilesA, Field_FabDunrathCitadelF3_TilesA
	resource Field_FabDunrathCitadelF3_TilesB, Field_FabDunrathCitadelF3_TilesB
	resource Field_FabDunrathCitadelF3_TilesC, Field_FabDunrathCitadelF3_TilesC
	resource Field_FabDunrathCitadelF3_TilesD, Field_FabDunrathCitadelF3_TilesD
	resource Field_FabHollowCrownF1_TilesA, Field_FabHollowCrownF1_TilesA
	resource Field_FabHollowCrownF1_TilesB, Field_FabHollowCrownF1_TilesB
	resource Field_FabHollowCrownF1_TilesC, Field_FabHollowCrownF1_TilesC
	resource Field_FabHollowCrownF1_TilesD, Field_FabHollowCrownF1_TilesD
	resource Field_FabHollowCrownF2_Palette, Field_FabHollowCrownF2_Palette
	resource Field_FabHollowCrownF2_TilesA, Field_FabHollowCrownF2_TilesA
	resource Field_FabHollowCrownF2_TilesB, Field_FabHollowCrownF2_TilesB
	resource Field_FabHollowCrownF2_TilesC, Field_FabHollowCrownF2_TilesC
	resource Field_FabHollowCrownF2_TilesD, Field_FabHollowCrownF2_TilesD
	resource Field_FabSepulcherF1_TilesA, Field_FabSepulcherF1_TilesA
	resource Field_FabSepulcherF1_TilesB, Field_FabSepulcherF1_TilesB
	resource Field_FabSepulcherF1_TilesC, Field_FabSepulcherF1_TilesC
	resource Field_FabSepulcherF1_TilesD, Field_FabSepulcherF1_TilesD
	resource Field_FabSepulcherF2_TilesA, Field_FabSepulcherF2_TilesA
	resource Field_FabSepulcherF2_TilesB, Field_FabSepulcherF2_TilesB
	resource Field_FabSepulcherF2_TilesC, Field_FabSepulcherF2_TilesC
	resource Field_FabSepulcherF2_TilesD, Field_FabSepulcherF2_TilesD
	resource Field_FabSurveyChamber, Field_FabSurveyChamber
	resource Field_FabSurveyChamber_Palette, Field_FabSurveyChamber_Palette
	resource Field_FabSurveyChamber_TilesA, Field_FabSurveyChamber_TilesA
	resource Field_FabSurveyChamber_TilesB, Field_FabSurveyChamber_TilesB
	resource Field_FabSurveyChamber_TilesC, Field_FabSurveyChamber_TilesC
	resource Field_FabSurveyChamber_TilesD, Field_FabSurveyChamber_TilesD
	resource Field_FabSurveySanctuary, Field_FabSurveySanctuary
	resource Field_FabSurveySanctuary_Palette, Field_FabSurveySanctuary_Palette
	resource Field_FabSurveySanctuary_TilesA, Field_FabSurveySanctuary_TilesA
	resource Field_FabSurveySanctuary_TilesB, Field_FabSurveySanctuary_TilesB
	resource Field_FabSurveySanctuary_TilesC, Field_FabSurveySanctuary_TilesC
	resource Field_FabSurveySanctuary_TilesD, Field_FabSurveySanctuary_TilesD
	resource Field_FabLighthouseCliff, Field_FabLighthouseCliff
	resource Field_FabLighthouseCliff_Palette, Field_FabLighthouseCliff_Palette
	resource Field_FabLighthouseCliff_TilesA, Field_FabLighthouseCliff_TilesA
	resource Field_FabLighthouseCliff_TilesB, Field_FabLighthouseCliff_TilesB
	resource Field_FabLighthouseCliff_TilesC, Field_FabLighthouseCliff_TilesC
	resource Field_FabLighthouseCliff_TilesD, Field_FabLighthouseCliff_TilesD
@ New resources go here, never in the middle: field/maps.c names a map by its number.
@ Build timestamp: year, month, day, hour, minute and second, two digits each
	.global Resource_BuildStamp
Resource_BuildStamp:
	.ifdef TBS_EDITION_JA
	.asciz "010628184502\n"
	.endif
	.ifdef TBS_EDITION_EN
	.asciz "261130052741\n"
	.endif
	.ifdef TBS_EDITION_FR
	.asciz "011219190202\n"
	.endif
	.ifdef TBS_EDITION_DE
	.asciz "020109152237\n"
	.endif
	.ifdef TBS_EDITION_ES
	.asciz "020205181231\n"
	.endif
	.ifdef TBS_EDITION_IT
	.asciz "020206164027\n"
	.endif
	.balign 4

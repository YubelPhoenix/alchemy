@ Golden Sun: Ashfall: the Umbral Rift's battle backdrops, recolored in the
@ Rift's obsidian and violet: Venus Lighthouse's hall for its monsters, and the
@ storm over the grid floor (heart_floor.png) for the Throne Hall.
	.section .rodata
	.balign 4
	.global Battle_UmbralRiftBackdrop
Battle_UmbralRiftBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/umbral_rift.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/umbral_rift.bitmap.d7"
	.balign 4
	.global Battle_UmbralThroneBackdrop
Battle_UmbralThroneBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/umbral_throne.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/umbral_throne.bitmap.d7"
	.balign 4, 0
@ Nereth's open ground (tools/ashfall_devkit/map_factory/nereth_backdrop.py).
	.global Battle_NerethGroundBackdrop
Battle_NerethGroundBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_ground.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_ground.bitmap.d7"
	.balign 4, 0
@ The ship's deck on Nereth's sea (nereth_backdrop.py).
	.global Battle_NerethDeckBackdrop
Battle_NerethDeckBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_deck.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_deck.bitmap.d7"
	.balign 4, 0
@ The sand at the Silent Threshold (nereth_backdrop.py).
	.global Battle_NerethShoreBackdrop
Battle_NerethShoreBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_shore.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_shore.bitmap.d7"
	.balign 4, 0
@ and its sea cave (nereth_backdrop.py).
	.global Battle_NerethSeaCaveBackdrop
Battle_NerethSeaCaveBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_sea_cave.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_sea_cave.bitmap.d7"
	.balign 4, 0
@ and the salt mine under Mirehaven (salt_backdrop.py).
	.global Battle_NerethSaltBackdrop
Battle_NerethSaltBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_salt.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_salt.bitmap.d7"
	.balign 4, 0
@ and the bottom of the Sunken Lockworks (drill_backdrop.py).
	.global Battle_NerethDrillBackdrop
Battle_NerethDrillBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_drill.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_drill.bitmap.d7"
	.balign 4, 0
@ and the river at the bottom of the Rift-Scar Trench (trench_backdrop.py).
	.global Battle_NerethTrenchBackdrop
Battle_NerethTrenchBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_trench.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_trench.bitmap.d7"
	.balign 4, 0
@ The Lost Age's own, for our dungeons (tools/ashfall_devkit/map_factory/more_backdrops.py).
	.global Battle_NerethCathedralBackdrop
Battle_NerethCathedralBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_cathedral.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_cathedral.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethMineBackdrop
Battle_NerethMineBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_mine.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_mine.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethSealBackdrop
Battle_NerethSealBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_seal.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_seal.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethFoundryBackdrop
Battle_NerethFoundryBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_foundry.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_foundry.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethCanyonBackdrop
Battle_NerethCanyonBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_canyon.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_canyon.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethForestBackdrop
Battle_NerethForestBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_forest.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_forest.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethGrottoBackdrop
Battle_NerethGrottoBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_grotto.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_grotto.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethNamarisBackdrop
Battle_NerethNamarisBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_namaris.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_namaris.bitmap.d7"
	.balign 4, 0
	.global Battle_NerethZealandiaBackdrop
Battle_NerethZealandiaBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_zealandia.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_zealandia.bitmap.d7"
	.balign 4, 0
	.global Battle_OssuaryBackdrop
Battle_OssuaryBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/ossuary.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/ossuary.bitmap.d7"
	.balign 4, 0
	.global Battle_NytheraBackdrop
Battle_NytheraBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nythera.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nythera.bitmap.d7"
	.balign 4, 0
	.global Battle_ObservatoryBackdrop
Battle_ObservatoryBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/observatory.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/observatory.bitmap.d7"
	.balign 4, 0
	.global Battle_HollowCrownBackdrop
Battle_HollowCrownBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/hollow_crown.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/hollow_crown.bitmap.d7"
	.balign 4, 0
	.global Battle_SepulcherBackdrop
Battle_SepulcherBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/sepulcher.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/sepulcher.bitmap.d7"
	.balign 4, 0
	.global Battle_AqueductBackdrop
Battle_AqueductBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/aqueduct.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/aqueduct.bitmap.d7"
	.balign 4, 0
	.global Battle_SurveyCavernBackdrop
Battle_SurveyCavernBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/survey_cavern.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/survey_cavern.bitmap.d7"
	.balign 4, 0
	.global Battle_ObservatoryCliffsBackdrop
Battle_ObservatoryCliffsBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/observatory_cliffs.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/observatory_cliffs.bitmap.d7"
	.balign 4, 0

	.balign 4, 0
	.global Battle_NerethHouseBackdrop
Battle_NerethHouseBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/nereth_house.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/nereth_house.bitmap.d7"

	.balign 4, 0
	.global Battle_IrisArenaBackdrop
Battle_IrisArenaBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/iris_arena.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/iris_arena.bitmap.d7"
	.balign 4, 0

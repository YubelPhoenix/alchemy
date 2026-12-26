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
	.global Battle_IrisArenaBackdrop
Battle_IrisArenaBackdrop:
	.incbin "games/tbs/src/graphics/battle_bg/iris_arena.gbapal"
	.incbin "games/tbs/src/graphics/battle_bg/iris_arena.bitmap.d7"
	.balign 4, 0

	.section .rodata
	.balign 4, 0
	.global Field_PerspectiveDataLower
Field_PerspectiveDataLower:
	.incbin "games/tbs/src/map/lower_world/blocks.blocks"
	.balign 4, 0
	.global WorldMap_PaletteLower
WorldMap_PaletteLower:
	.incbin "games/tbs/src/graphics/world_map/palette_lower.gbapal.plz"
	.balign 4, 0
	.global Field_WorldMapPictureLower
Field_WorldMapPictureLower:
	.incbin "games/tbs/src/graphics/world_map/picture_lower.gbapal"
	.incbin "games/tbs/src/graphics/world_map/picture_lower.8bpp.lz"
	.balign 4, 0

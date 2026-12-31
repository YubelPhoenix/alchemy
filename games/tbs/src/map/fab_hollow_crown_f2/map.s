	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/hollow_halls.py
	.global Field_FabHollowCrownF2
Field_FabHollowCrownF2:
	map_header 0, 0, 96, 80, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 96, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 80, 16, 16, 0, 0, 255, 255
	map_offset Field_FabHollowCrownF2, .LField_FabHollowCrownF2_METATILES
	map_offset Field_FabHollowCrownF2, .LField_FabHollowCrownF2_SHAPES
	map_offset Field_FabHollowCrownF2, .LField_FabHollowCrownF2_GRID
	map_offset Field_FabHollowCrownF2
	map_offset Field_FabHollowCrownF2
	map_offset Field_FabHollowCrownF2, .LField_FabHollowCrownF2_MARKERS
.LField_FabHollowCrownF2_METATILES:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabHollowCrownF2_SHAPES:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/shapes.table.lz"
	.balign 4, 0
.LField_FabHollowCrownF2_GRID:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/map.grid.lz"
	.balign 4, 0
.LField_FabHollowCrownF2_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabHollowCrownF2_Palette
Field_FabHollowCrownF2_Palette:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabHollowCrownF2_TilesA
Field_FabHollowCrownF2_TilesA:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHollowCrownF2_TilesB
Field_FabHollowCrownF2_TilesB:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHollowCrownF2_TilesC
Field_FabHollowCrownF2_TilesC:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHollowCrownF2_TilesD
Field_FabHollowCrownF2_TilesD:
	.incbin "games/tbs/src/map/fab_hollow_crown_f2/tiles_d.4bpp.mtf"
	.balign 4, 0

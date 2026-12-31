	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/dunrath_halls.py
	.global Field_FabDunrathCitadelF2
Field_FabDunrathCitadelF2:
	map_header 0, 0, 104, 88, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 104, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 88, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDunrathCitadelF2, .LField_FabDunrathCitadelF2_METATILES
	map_offset Field_FabDunrathCitadelF2, .LField_FabDunrathCitadelF2_SHAPES
	map_offset Field_FabDunrathCitadelF2, .LField_FabDunrathCitadelF2_GRID
	map_offset Field_FabDunrathCitadelF2
	map_offset Field_FabDunrathCitadelF2
	map_offset Field_FabDunrathCitadelF2, .LField_FabDunrathCitadelF2_MARKERS
.LField_FabDunrathCitadelF2_METATILES:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF2_SHAPES:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/shapes.table.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF2_GRID:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/map.grid.lz"
	.balign 4, 0
.LField_FabDunrathCitadelF2_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDunrathCitadelF2_Palette
Field_FabDunrathCitadelF2_Palette:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDunrathCitadelF2_TilesA
Field_FabDunrathCitadelF2_TilesA:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF2_TilesB
Field_FabDunrathCitadelF2_TilesB:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF2_TilesC
Field_FabDunrathCitadelF2_TilesC:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDunrathCitadelF2_TilesD
Field_FabDunrathCitadelF2_TilesD:
	.incbin "games/tbs/src/map/fab_dunrath_citadel_f2/tiles_d.4bpp.mtf"
	.balign 4, 0

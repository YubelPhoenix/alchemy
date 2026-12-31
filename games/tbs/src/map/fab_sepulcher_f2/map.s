	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/first_kings.py
	.global Field_FabSepulcherF2
Field_FabSepulcherF2:
	map_header 0, 0, 128, 80, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 106, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSepulcherF2, .LField_FabSepulcherF2_METATILES
	map_offset Field_FabSepulcherF2, .LField_FabSepulcherF2_SHAPES
	map_offset Field_FabSepulcherF2, .LField_FabSepulcherF2_GRID
	map_offset Field_FabSepulcherF2
	map_offset Field_FabSepulcherF2
	map_offset Field_FabSepulcherF2, .LField_FabSepulcherF2_MARKERS
.LField_FabSepulcherF2_METATILES:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSepulcherF2_SHAPES:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/shapes.table.lz"
	.balign 4, 0
.LField_FabSepulcherF2_GRID:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/map.grid.lz"
	.balign 4, 0
.LField_FabSepulcherF2_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSepulcherF2_Palette
Field_FabSepulcherF2_Palette:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSepulcherF2_TilesA
Field_FabSepulcherF2_TilesA:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSepulcherF2_TilesB
Field_FabSepulcherF2_TilesB:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSepulcherF2_TilesC
Field_FabSepulcherF2_TilesC:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSepulcherF2_TilesD
Field_FabSepulcherF2_TilesD:
	.incbin "games/tbs/src/map/fab_sepulcher_f2/tiles_d.4bpp.mtf"
	.balign 4, 0

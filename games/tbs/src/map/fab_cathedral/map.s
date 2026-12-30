	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own nave, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/cathedral.py
	.global Field_FabCathedral
Field_FabCathedral:
	map_header 0, 0, 78, 66, 2, 1, 3, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 156, 0, 16, 16, 0, 0, 255, 255
	map_layer 156, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCathedral, .LField_FabCathedral_METATILES
	map_offset Field_FabCathedral, .LField_FabCathedral_SHAPES
	map_offset Field_FabCathedral, .LField_FabCathedral_GRID
	map_offset Field_FabCathedral
	map_offset Field_FabCathedral
	map_offset Field_FabCathedral, .LField_FabCathedral_MARKERS
.LField_FabCathedral_METATILES:
	.incbin "games/tbs/src/map/fab_cathedral/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCathedral_SHAPES:
	.incbin "games/tbs/src/map/fab_cathedral/shapes.table.lz"
	.balign 4, 0
.LField_FabCathedral_GRID:
	.incbin "games/tbs/src/map/fab_cathedral/map.grid.lz"
	.balign 4, 0
.LField_FabCathedral_MARKERS:
	treasure_spot 34, 28, 100
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCathedral_Palette
Field_FabCathedral_Palette:
	.incbin "games/tbs/src/map/fab_cathedral/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCathedral_TilesA
Field_FabCathedral_TilesA:
	.incbin "games/tbs/src/map/fab_cathedral/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCathedral_TilesB
Field_FabCathedral_TilesB:
	.incbin "games/tbs/src/map/fab_cathedral/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCathedral_TilesC
Field_FabCathedral_TilesC:
	.incbin "games/tbs/src/map/fab_cathedral/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCathedral_TilesD
Field_FabCathedral_TilesD:
	.incbin "games/tbs/src/map/fab_cathedral/tiles_d.4bpp.mtf"
	.balign 4, 0

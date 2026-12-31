	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lighthouse_cliff.py
	.global Field_FabLighthouseCliff
Field_FabLighthouseCliff:
	map_header 0, 0, 48, 44, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 44, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLighthouseCliff, .LField_FabLighthouseCliff_METATILES
	map_offset Field_FabLighthouseCliff, .LField_FabLighthouseCliff_SHAPES
	map_offset Field_FabLighthouseCliff, .LField_FabLighthouseCliff_GRID
	map_offset Field_FabLighthouseCliff
	map_offset Field_FabLighthouseCliff
	map_offset Field_FabLighthouseCliff, .LField_FabLighthouseCliff_MARKERS
.LField_FabLighthouseCliff_METATILES:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLighthouseCliff_SHAPES:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/shapes.table.lz"
	.balign 4, 0
.LField_FabLighthouseCliff_GRID:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/map.grid.lz"
	.balign 4, 0
.LField_FabLighthouseCliff_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLighthouseCliff_Palette
Field_FabLighthouseCliff_Palette:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLighthouseCliff_TilesA
Field_FabLighthouseCliff_TilesA:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLighthouseCliff_TilesB
Field_FabLighthouseCliff_TilesB:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLighthouseCliff_TilesC
Field_FabLighthouseCliff_TilesC:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLighthouseCliff_TilesD
Field_FabLighthouseCliff_TilesD:
	.incbin "games/tbs/src/map/fab_lighthouse_cliff/tiles_d.4bpp.mtf"
	.balign 4, 0

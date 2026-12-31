	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/broken_pillar.py
	.global Field_FabBrokenPillar
Field_FabBrokenPillar:
	map_header 0, 0, 80, 128, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 80, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 128, 16, 16, 0, 0, 255, 255
	map_offset Field_FabBrokenPillar, .LField_FabBrokenPillar_METATILES
	map_offset Field_FabBrokenPillar, .LField_FabBrokenPillar_SHAPES
	map_offset Field_FabBrokenPillar, .LField_FabBrokenPillar_GRID
	map_offset Field_FabBrokenPillar
	map_offset Field_FabBrokenPillar
	map_offset Field_FabBrokenPillar, .LField_FabBrokenPillar_MARKERS
.LField_FabBrokenPillar_METATILES:
	.incbin "games/tbs/src/map/fab_broken_pillar/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabBrokenPillar_SHAPES:
	.incbin "games/tbs/src/map/fab_broken_pillar/shapes.table.lz"
	.balign 4, 0
.LField_FabBrokenPillar_GRID:
	.incbin "games/tbs/src/map/fab_broken_pillar/map.grid.lz"
	.balign 4, 0
.LField_FabBrokenPillar_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabBrokenPillar_Palette
Field_FabBrokenPillar_Palette:
	.incbin "games/tbs/src/map/fab_broken_pillar/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabBrokenPillar_TilesA
Field_FabBrokenPillar_TilesA:
	.incbin "games/tbs/src/map/fab_broken_pillar/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBrokenPillar_TilesB
Field_FabBrokenPillar_TilesB:
	.incbin "games/tbs/src/map/fab_broken_pillar/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBrokenPillar_TilesC
Field_FabBrokenPillar_TilesC:
	.incbin "games/tbs/src/map/fab_broken_pillar/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBrokenPillar_TilesD
Field_FabBrokenPillar_TilesD:
	.incbin "games/tbs/src/map/fab_broken_pillar/tiles_d.4bpp.mtf"
	.balign 4, 0

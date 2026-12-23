	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's rock: tools/ashfall_devkit/map_factory/weighhouse.py
	.global Field_FabWeighhouse
Field_FabWeighhouse:
	map_header 0, 0, 76, 88, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 76, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 88, 16, 16, 0, 0, 255, 255
	map_offset Field_FabWeighhouse, .LField_FabWeighhouse_METATILES
	map_offset Field_FabWeighhouse, .LField_FabWeighhouse_SHAPES
	map_offset Field_FabWeighhouse, .LField_FabWeighhouse_GRID
	map_offset Field_FabWeighhouse
	map_offset Field_FabWeighhouse, .LField_FabWeighhouse_BLEND
	map_offset Field_FabWeighhouse, .LField_FabWeighhouse_MARKERS
.LField_FabWeighhouse_METATILES:
	.incbin "games/tbs/src/map/fab_weighhouse/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabWeighhouse_SHAPES:
	.incbin "games/tbs/src/map/fab_weighhouse/shapes.table.lz"
	.balign 4, 0
.LField_FabWeighhouse_GRID:
	.incbin "games/tbs/src/map/fab_weighhouse/map.grid.lz"
	.balign 4, 0
.LField_FabWeighhouse_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabWeighhouse_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabWeighhouse_Palette
Field_FabWeighhouse_Palette:
	.incbin "games/tbs/src/map/fab_weighhouse/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabWeighhouse_TilesA
Field_FabWeighhouse_TilesA:
	.incbin "games/tbs/src/map/fab_weighhouse/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabWeighhouse_TilesB
Field_FabWeighhouse_TilesB:
	.incbin "games/tbs/src/map/fab_weighhouse/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabWeighhouse_TilesC
Field_FabWeighhouse_TilesC:
	.incbin "games/tbs/src/map/fab_weighhouse/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabWeighhouse_TilesD
Field_FabWeighhouse_TilesD:
	.incbin "games/tbs/src/map/fab_weighhouse/tiles_d.4bpp.mtf"
	.balign 4, 0

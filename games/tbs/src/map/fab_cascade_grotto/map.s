	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own cave, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/grotto.py
	.global Field_FabCascadeGrotto
Field_FabCascadeGrotto:
	map_header 0, 0, 128, 128, 3, 2, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 128, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCascadeGrotto, .LField_FabCascadeGrotto_METATILES
	map_offset Field_FabCascadeGrotto, .LField_FabCascadeGrotto_SHAPES
	map_offset Field_FabCascadeGrotto, .LField_FabCascadeGrotto_GRID
	map_offset Field_FabCascadeGrotto, .LField_FabCascadeGrotto_ANIMATION
	map_offset Field_FabCascadeGrotto
	map_offset Field_FabCascadeGrotto, .LField_FabCascadeGrotto_MARKERS
.LField_FabCascadeGrotto_METATILES:
	.incbin "games/tbs/src/map/fab_cascade_grotto/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCascadeGrotto_SHAPES:
	.incbin "games/tbs/src/map/fab_cascade_grotto/shapes.table.lz"
	.balign 4, 0
.LField_FabCascadeGrotto_GRID:
	.incbin "games/tbs/src/map/fab_cascade_grotto/map.grid.lz"
	.balign 4, 0
.LField_FabCascadeGrotto_ANIMATION:
	.incbin "games/tbs/src/map/fab_cascade_grotto/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCascadeGrotto_MARKERS:
	treasure_spot 23, 22, 100
	treasure_spot 59, 31, 101
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCascadeGrotto_Palette
Field_FabCascadeGrotto_Palette:
	.incbin "games/tbs/src/map/fab_cascade_grotto/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCascadeGrotto_TilesA
Field_FabCascadeGrotto_TilesA:
	.incbin "games/tbs/src/map/fab_cascade_grotto/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCascadeGrotto_TilesB
Field_FabCascadeGrotto_TilesB:
	.incbin "games/tbs/src/map/fab_cascade_grotto/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCascadeGrotto_TilesC
Field_FabCascadeGrotto_TilesC:
	.incbin "games/tbs/src/map/fab_cascade_grotto/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCascadeGrotto_TilesD
Field_FabCascadeGrotto_TilesD:
	.incbin "games/tbs/src/map/fab_cascade_grotto/tiles_d.4bpp.mtf"
	.balign 4, 0

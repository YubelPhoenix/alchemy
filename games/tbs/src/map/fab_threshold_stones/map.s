	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own shore, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/threshold_stones.py
	.global Field_FabThresholdStones
Field_FabThresholdStones:
	map_header 0, 0, 80, 84, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 80, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_FabThresholdStones, .LField_FabThresholdStones_METATILES
	map_offset Field_FabThresholdStones, .LField_FabThresholdStones_SHAPES
	map_offset Field_FabThresholdStones, .LField_FabThresholdStones_GRID
	map_offset Field_FabThresholdStones, .LField_FabThresholdStones_ANIMATION
	map_offset Field_FabThresholdStones
	map_offset Field_FabThresholdStones, .LField_FabThresholdStones_MARKERS
.LField_FabThresholdStones_METATILES:
	.incbin "games/tbs/src/map/fab_threshold_stones/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabThresholdStones_SHAPES:
	.incbin "games/tbs/src/map/fab_threshold_stones/shapes.table.lz"
	.balign 4, 0
.LField_FabThresholdStones_GRID:
	.incbin "games/tbs/src/map/fab_threshold_stones/map.grid.lz"
	.balign 4, 0
.LField_FabThresholdStones_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabThresholdStones_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabThresholdStones_Palette
Field_FabThresholdStones_Palette:
	.incbin "games/tbs/src/map/fab_threshold_stones/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabThresholdStones_TilesA
Field_FabThresholdStones_TilesA:
	.incbin "games/tbs/src/map/fab_threshold_stones/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabThresholdStones_TilesB
Field_FabThresholdStones_TilesB:
	.incbin "games/tbs/src/map/fab_threshold_stones/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabThresholdStones_TilesC
Field_FabThresholdStones_TilesC:
	.incbin "games/tbs/src/map/fab_threshold_stones/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabThresholdStones_TilesD
Field_FabThresholdStones_TilesD:
	.incbin "games/tbs/src/map/fab_threshold_stones/tiles_d.4bpp.mtf"
	.balign 4, 0

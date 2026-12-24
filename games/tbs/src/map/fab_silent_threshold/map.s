	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own caves, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/threshold.py
	.global Field_FabSilentThreshold
Field_FabSilentThreshold:
	map_header 0, 0, 128, 120, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 120, 16, 16, 0, 0, 255, 255
	map_offset Field_FabSilentThreshold, .LField_FabSilentThreshold_METATILES
	map_offset Field_FabSilentThreshold, .LField_FabSilentThreshold_SHAPES
	map_offset Field_FabSilentThreshold, .LField_FabSilentThreshold_GRID
	map_offset Field_FabSilentThreshold, .LField_FabSilentThreshold_ANIMATION
	map_offset Field_FabSilentThreshold
	map_offset Field_FabSilentThreshold, .LField_FabSilentThreshold_MARKERS
.LField_FabSilentThreshold_METATILES:
	.incbin "games/tbs/src/map/fab_silent_threshold/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabSilentThreshold_SHAPES:
	.incbin "games/tbs/src/map/fab_silent_threshold/shapes.table.lz"
	.balign 4, 0
.LField_FabSilentThreshold_GRID:
	.incbin "games/tbs/src/map/fab_silent_threshold/map.grid.lz"
	.balign 4, 0
.LField_FabSilentThreshold_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabSilentThreshold_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabSilentThreshold_Palette
Field_FabSilentThreshold_Palette:
	.incbin "games/tbs/src/map/fab_silent_threshold/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabSilentThreshold_TilesA
Field_FabSilentThreshold_TilesA:
	.incbin "games/tbs/src/map/fab_silent_threshold/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSilentThreshold_TilesB
Field_FabSilentThreshold_TilesB:
	.incbin "games/tbs/src/map/fab_silent_threshold/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSilentThreshold_TilesC
Field_FabSilentThreshold_TilesC:
	.incbin "games/tbs/src/map/fab_silent_threshold/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabSilentThreshold_TilesD
Field_FabSilentThreshold_TilesD:
	.incbin "games/tbs/src/map/fab_silent_threshold/tiles_d.4bpp.mtf"
	.balign 4, 0

	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own cave, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/rope_bridge.py
	.global Field_FabRopeBridge
Field_FabRopeBridge:
	map_header 0, 0, 68, 88, 3, 2, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 68, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 88, 16, 16, 0, 0, 255, 255
	map_offset Field_FabRopeBridge, .LField_FabRopeBridge_METATILES
	map_offset Field_FabRopeBridge, .LField_FabRopeBridge_SHAPES
	map_offset Field_FabRopeBridge, .LField_FabRopeBridge_GRID
	map_offset Field_FabRopeBridge, .LField_FabRopeBridge_ANIMATION
	map_offset Field_FabRopeBridge
	map_offset Field_FabRopeBridge, .LField_FabRopeBridge_MARKERS
.LField_FabRopeBridge_METATILES:
	.incbin "games/tbs/src/map/fab_rope_bridge/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabRopeBridge_SHAPES:
	.incbin "games/tbs/src/map/fab_rope_bridge/shapes.table.lz"
	.balign 4, 0
.LField_FabRopeBridge_GRID:
	.incbin "games/tbs/src/map/fab_rope_bridge/map.grid.lz"
	.balign 4, 0
.LField_FabRopeBridge_ANIMATION:
	.incbin "games/tbs/src/map/fab_rope_bridge/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabRopeBridge_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabRopeBridge_Palette
Field_FabRopeBridge_Palette:
	.incbin "games/tbs/src/map/fab_rope_bridge/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabRopeBridge_TilesA
Field_FabRopeBridge_TilesA:
	.incbin "games/tbs/src/map/fab_rope_bridge/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabRopeBridge_TilesB
Field_FabRopeBridge_TilesB:
	.incbin "games/tbs/src/map/fab_rope_bridge/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabRopeBridge_TilesC
Field_FabRopeBridge_TilesC:
	.incbin "games/tbs/src/map/fab_rope_bridge/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabRopeBridge_TilesD
Field_FabRopeBridge_TilesD:
	.incbin "games/tbs/src/map/fab_rope_bridge/tiles_d.4bpp.mtf"
	.balign 4, 0

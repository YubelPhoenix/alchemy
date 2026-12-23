	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py
	.global Field_FabCaerVarethIn05
Field_FabCaerVarethIn05:
	map_header 0, 0, 40, 28, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCaerVarethIn05, .LField_FabCaerVarethIn05_METATILES
	map_offset Field_FabCaerVarethIn05, .LField_FabCaerVarethIn05_SHAPES
	map_offset Field_FabCaerVarethIn05, .LField_FabCaerVarethIn05_GRID
	map_offset Field_FabCaerVarethIn05, .LField_FabCaerVarethIn05_ANIMATION
	map_offset Field_FabCaerVarethIn05, .LField_FabCaerVarethIn05_BLEND
	map_offset Field_FabCaerVarethIn05, .LField_FabCaerVarethIn05_MARKERS
.LField_FabCaerVarethIn05_METATILES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in05/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCaerVarethIn05_SHAPES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in05/shapes.table.lz"
	.balign 4, 0
.LField_FabCaerVarethIn05_GRID:
	.incbin "games/tbs/src/map/fab_caer_vareth_in05/map.grid.lz"
	.balign 4, 0
.LField_FabCaerVarethIn05_ANIMATION:
	.incbin "games/tbs/src/map/map_037/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn05_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn05_MARKERS:
	treasure_spots_end
	.balign 4, 0

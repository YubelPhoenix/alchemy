	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py
	.global Field_FabCaerVarethIn04
Field_FabCaerVarethIn04:
	map_header 0, 0, 32, 26, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCaerVarethIn04, .LField_FabCaerVarethIn04_METATILES
	map_offset Field_FabCaerVarethIn04, .LField_FabCaerVarethIn04_SHAPES
	map_offset Field_FabCaerVarethIn04, .LField_FabCaerVarethIn04_GRID
	map_offset Field_FabCaerVarethIn04, .LField_FabCaerVarethIn04_ANIMATION
	map_offset Field_FabCaerVarethIn04, .LField_FabCaerVarethIn04_BLEND
	map_offset Field_FabCaerVarethIn04, .LField_FabCaerVarethIn04_MARKERS
.LField_FabCaerVarethIn04_METATILES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in04/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCaerVarethIn04_SHAPES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in04/shapes.table.lz"
	.balign 4, 0
.LField_FabCaerVarethIn04_GRID:
	.incbin "games/tbs/src/map/fab_caer_vareth_in04/map.grid.lz"
	.balign 4, 0
.LField_FabCaerVarethIn04_ANIMATION:
	.incbin "games/tbs/src/map/map_037/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn04_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn04_MARKERS:
	treasure_spots_end
	.balign 4, 0

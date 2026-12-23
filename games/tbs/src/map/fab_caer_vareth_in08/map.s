	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py
	.global Field_FabCaerVarethIn08
Field_FabCaerVarethIn08:
	map_header 0, 0, 36, 40, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 36, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCaerVarethIn08, .LField_FabCaerVarethIn08_METATILES
	map_offset Field_FabCaerVarethIn08, .LField_FabCaerVarethIn08_SHAPES
	map_offset Field_FabCaerVarethIn08, .LField_FabCaerVarethIn08_GRID
	map_offset Field_FabCaerVarethIn08, .LField_FabCaerVarethIn08_ANIMATION
	map_offset Field_FabCaerVarethIn08, .LField_FabCaerVarethIn08_BLEND
	map_offset Field_FabCaerVarethIn08, .LField_FabCaerVarethIn08_MARKERS
.LField_FabCaerVarethIn08_METATILES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in08/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_SHAPES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in08/shapes.table.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_GRID:
	.incbin "games/tbs/src/map/fab_caer_vareth_in08/map.grid.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_ANIMATION:
	.incbin "games/tbs/src/map/map_037/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_MARKERS:
	treasure_spots_end
	.balign 4, 0

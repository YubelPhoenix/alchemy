	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py
	.global Field_FabCaerVarethIn01
Field_FabCaerVarethIn01:
	map_header 0, 0, 32, 26, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCaerVarethIn01, .LField_FabCaerVarethIn01_METATILES
	map_offset Field_FabCaerVarethIn01, .LField_FabCaerVarethIn01_SHAPES
	map_offset Field_FabCaerVarethIn01, .LField_FabCaerVarethIn01_GRID
	map_offset Field_FabCaerVarethIn01, .LField_FabCaerVarethIn01_ANIMATION
	map_offset Field_FabCaerVarethIn01, .LField_FabCaerVarethIn01_BLEND
	map_offset Field_FabCaerVarethIn01, .LField_FabCaerVarethIn01_MARKERS
.LField_FabCaerVarethIn01_METATILES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in01/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCaerVarethIn01_SHAPES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in01/shapes.table.lz"
	.balign 4, 0
.LField_FabCaerVarethIn01_GRID:
	.incbin "games/tbs/src/map/fab_caer_vareth_in01/map.grid.lz"
	.balign 4, 0
.LField_FabCaerVarethIn01_ANIMATION:
	.incbin "games/tbs/src/map/map_037/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn01_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn01_MARKERS:
	treasure_spots_end
	.balign 4, 0

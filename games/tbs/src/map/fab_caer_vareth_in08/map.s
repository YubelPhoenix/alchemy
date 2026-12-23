	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ The assembly hall of Tolbi (map_120), as Caer Vareth's hearing house.
	.global Field_FabCaerVarethIn08
Field_FabCaerVarethIn08:
	map_header 0, 0, 34, 38, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 34, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 38, 16, 16, 0, 0, 255, 255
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
	.incbin "games/tbs/src/map/map_094/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_BLEND:
	.incbin "games/tbs/src/map/map_018/blend.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn08_MARKERS:
	treasure_spots_end
	.balign 4, 0

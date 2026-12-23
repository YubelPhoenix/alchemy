	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py
	.global Field_FabCaerVarethIn09
Field_FabCaerVarethIn09:
	map_header 0, 0, 32, 26, 3, 1, 2, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 32, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 26, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCaerVarethIn09, .LField_FabCaerVarethIn09_METATILES
	map_offset Field_FabCaerVarethIn09, .LField_FabCaerVarethIn09_SHAPES
	map_offset Field_FabCaerVarethIn09, .LField_FabCaerVarethIn09_GRID
	map_offset Field_FabCaerVarethIn09, .LField_FabCaerVarethIn09_ANIMATION
	map_offset Field_FabCaerVarethIn09, .LField_FabCaerVarethIn09_BLEND
	map_offset Field_FabCaerVarethIn09, .LField_FabCaerVarethIn09_MARKERS
.LField_FabCaerVarethIn09_METATILES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCaerVarethIn09_SHAPES:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/shapes.table.lz"
	.balign 4, 0
.LField_FabCaerVarethIn09_GRID:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/map.grid.lz"
	.balign 4, 0
.LField_FabCaerVarethIn09_ANIMATION:
	.incbin "games/tbs/src/map/map_037/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn09_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabCaerVarethIn09_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCourtRooms_Palette
Field_FabCourtRooms_Palette:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCourtRooms_TilesA
Field_FabCourtRooms_TilesA:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCourtRooms_TilesB
Field_FabCourtRooms_TilesB:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCourtRooms_TilesC
Field_FabCourtRooms_TilesC:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCourtRooms_TilesD
Field_FabCourtRooms_TilesD:
	.incbin "games/tbs/src/map/fab_caer_vareth_in09/tiles_d.4bpp.mtf"
	.balign 4, 0

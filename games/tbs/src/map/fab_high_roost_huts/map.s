	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own huts from Lost Age pieces: tools/ashfall_devkit/map_factory/high_roost_rooms.py
	.global Field_FabHighRoostHuts
Field_FabHighRoostHuts:
	map_header 0, 0, 72, 72, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 72, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 72, 16, 16, 0, 0, 255, 255
	map_offset Field_FabHighRoostHuts, .LField_FabHighRoostHuts_METATILES
	map_offset Field_FabHighRoostHuts, .LField_FabHighRoostHuts_SHAPES
	map_offset Field_FabHighRoostHuts, .LField_FabHighRoostHuts_GRID
	map_offset Field_FabHighRoostHuts
	map_offset Field_FabHighRoostHuts, .LField_FabHighRoostHuts_BLEND
	map_offset Field_FabHighRoostHuts, .LField_FabHighRoostHuts_MARKERS
.LField_FabHighRoostHuts_METATILES:
	.incbin "games/tbs/src/map/fab_high_roost_huts/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabHighRoostHuts_SHAPES:
	.incbin "games/tbs/src/map/fab_high_roost_huts/shapes.table.lz"
	.balign 4, 0
.LField_FabHighRoostHuts_GRID:
	.incbin "games/tbs/src/map/fab_high_roost_huts/map.grid.lz"
	.balign 4, 0
.LField_FabHighRoostHuts_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabHighRoostHuts_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabHighRoostHuts_Palette
Field_FabHighRoostHuts_Palette:
	.incbin "games/tbs/src/map/fab_high_roost_huts/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabHighRoostHuts_TilesA
Field_FabHighRoostHuts_TilesA:
	.incbin "games/tbs/src/map/fab_high_roost_huts/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHighRoostHuts_TilesB
Field_FabHighRoostHuts_TilesB:
	.incbin "games/tbs/src/map/fab_high_roost_huts/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHighRoostHuts_TilesC
Field_FabHighRoostHuts_TilesC:
	.incbin "games/tbs/src/map/fab_high_roost_huts/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHighRoostHuts_TilesD
Field_FabHighRoostHuts_TilesD:
	.incbin "games/tbs/src/map/fab_high_roost_huts/tiles_d.4bpp.mtf"
	.balign 4, 0

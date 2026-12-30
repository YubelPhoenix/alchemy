	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own ledges of straw huts, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/high_roost.py
	.global Field_FabHighRoost
Field_FabHighRoost:
	map_header 0, 0, 72, 88, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 72, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 88, 16, 16, 0, 0, 255, 255
	map_offset Field_FabHighRoost, .LField_FabHighRoost_METATILES
	map_offset Field_FabHighRoost, .LField_FabHighRoost_SHAPES
	map_offset Field_FabHighRoost, .LField_FabHighRoost_GRID
	map_offset Field_FabHighRoost, .LField_FabHighRoost_ANIMATION
	map_offset Field_FabHighRoost
	map_offset Field_FabHighRoost, .LField_FabHighRoost_MARKERS
.LField_FabHighRoost_METATILES:
	.incbin "games/tbs/src/map/fab_high_roost/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabHighRoost_SHAPES:
	.incbin "games/tbs/src/map/fab_high_roost/shapes.table.lz"
	.balign 4, 0
.LField_FabHighRoost_GRID:
	.incbin "games/tbs/src/map/fab_high_roost/map.grid.lz"
	.balign 4, 0
.LField_FabHighRoost_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabHighRoost_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabHighRoost_Palette
Field_FabHighRoost_Palette:
	.incbin "games/tbs/src/map/fab_high_roost/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabHighRoost_TilesA
Field_FabHighRoost_TilesA:
	.incbin "games/tbs/src/map/fab_high_roost/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHighRoost_TilesB
Field_FabHighRoost_TilesB:
	.incbin "games/tbs/src/map/fab_high_roost/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHighRoost_TilesC
Field_FabHighRoost_TilesC:
	.incbin "games/tbs/src/map/fab_high_roost/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabHighRoost_TilesD
Field_FabHighRoost_TilesD:
	.incbin "games/tbs/src/map/fab_high_roost/tiles_d.4bpp.mtf"
	.balign 4, 0

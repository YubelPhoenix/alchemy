	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/port_veylan.py
	.global Field_FabPortVeylan
Field_FabPortVeylan:
	map_header 0, 0, 92, 84, 2, 1, 3, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 92, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_FabPortVeylan, .LField_FabPortVeylan_METATILES
	map_offset Field_FabPortVeylan, .LField_FabPortVeylan_SHAPES
	map_offset Field_FabPortVeylan, .LField_FabPortVeylan_GRID
	map_offset Field_FabPortVeylan, .LField_FabPortVeylan_ANIMATION
	map_offset Field_FabPortVeylan
	map_offset Field_FabPortVeylan, .LField_FabPortVeylan_MARKERS
.LField_FabPortVeylan_METATILES:
	.incbin "games/tbs/src/map/fab_port_veylan/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabPortVeylan_SHAPES:
	.incbin "games/tbs/src/map/fab_port_veylan/shapes.table.lz"
	.balign 4, 0
.LField_FabPortVeylan_GRID:
	.incbin "games/tbs/src/map/fab_port_veylan/map.grid.lz"
	.balign 4, 0
.LField_FabPortVeylan_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabPortVeylan_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabPortVeylan_Palette
Field_FabPortVeylan_Palette:
	.incbin "games/tbs/src/map/fab_port_veylan/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabPortVeylan_TilesA
Field_FabPortVeylan_TilesA:
	.incbin "games/tbs/src/map/fab_port_veylan/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabPortVeylan_TilesB
Field_FabPortVeylan_TilesB:
	.incbin "games/tbs/src/map/fab_port_veylan/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabPortVeylan_TilesC
Field_FabPortVeylan_TilesC:
	.incbin "games/tbs/src/map/fab_port_veylan/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabPortVeylan_TilesD
Field_FabPortVeylan_TilesD:
	.incbin "games/tbs/src/map/fab_port_veylan/tiles_d.4bpp.mtf"
	.balign 4, 0

	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/bleakwatch_shore.py
	.global Field_FabBleakwatch
Field_FabBleakwatch:
	map_header 0, 0, 92, 84, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 92, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_FabBleakwatch, .LField_FabBleakwatch_METATILES
	map_offset Field_FabBleakwatch, .LField_FabBleakwatch_SHAPES
	map_offset Field_FabBleakwatch, .LField_FabBleakwatch_GRID
	map_offset Field_FabBleakwatch, .LField_FabBleakwatch_ANIMATION
	map_offset Field_FabBleakwatch
	map_offset Field_FabBleakwatch, .LField_FabBleakwatch_MARKERS
.LField_FabBleakwatch_METATILES:
	.incbin "games/tbs/src/map/fab_bleakwatch/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabBleakwatch_SHAPES:
	.incbin "games/tbs/src/map/fab_bleakwatch/shapes.table.lz"
	.balign 4, 0
.LField_FabBleakwatch_GRID:
	.incbin "games/tbs/src/map/fab_bleakwatch/map.grid.lz"
	.balign 4, 0
.LField_FabBleakwatch_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabBleakwatch_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabBleakwatch_Palette
Field_FabBleakwatch_Palette:
	.incbin "games/tbs/src/map/fab_bleakwatch/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabBleakwatch_TilesA
Field_FabBleakwatch_TilesA:
	.incbin "games/tbs/src/map/fab_bleakwatch/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBleakwatch_TilesB
Field_FabBleakwatch_TilesB:
	.incbin "games/tbs/src/map/fab_bleakwatch/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBleakwatch_TilesC
Field_FabBleakwatch_TilesC:
	.incbin "games/tbs/src/map/fab_bleakwatch/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBleakwatch_TilesD
Field_FabBleakwatch_TilesD:
	.incbin "games/tbs/src/map/fab_bleakwatch/tiles_d.4bpp.mtf"
	.balign 4, 0

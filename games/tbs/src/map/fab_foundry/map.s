	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own foundry, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/foundry.py
	.global Field_FabFoundry
Field_FabFoundry:
	map_header 0, 0, 78, 66, 2, 1, 3, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 156, 0, 16, 16, 0, 0, 255, 255
	map_layer 156, 0, 16, 16, 0, 0, 255, 255
	map_offset Field_FabFoundry, .LField_FabFoundry_METATILES
	map_offset Field_FabFoundry, .LField_FabFoundry_SHAPES
	map_offset Field_FabFoundry, .LField_FabFoundry_GRID
	map_offset Field_FabFoundry
	map_offset Field_FabFoundry
	map_offset Field_FabFoundry, .LField_FabFoundry_MARKERS
.LField_FabFoundry_METATILES:
	.incbin "games/tbs/src/map/fab_foundry/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabFoundry_SHAPES:
	.incbin "games/tbs/src/map/fab_foundry/shapes.table.lz"
	.balign 4, 0
.LField_FabFoundry_GRID:
	.incbin "games/tbs/src/map/fab_foundry/map.grid.lz"
	.balign 4, 0
.LField_FabFoundry_MARKERS:
	treasure_spot 28, 16, 100
	treasure_spots_end
	.balign 4, 0
	.global Field_FabFoundry_Palette
Field_FabFoundry_Palette:
	.incbin "games/tbs/src/map/fab_foundry/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabFoundry_TilesA
Field_FabFoundry_TilesA:
	.incbin "games/tbs/src/map/fab_foundry/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabFoundry_TilesB
Field_FabFoundry_TilesB:
	.incbin "games/tbs/src/map/fab_foundry/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabFoundry_TilesC
Field_FabFoundry_TilesC:
	.incbin "games/tbs/src/map/fab_foundry/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabFoundry_TilesD
Field_FabFoundry_TilesD:
	.incbin "games/tbs/src/map/fab_foundry/tiles_d.4bpp.mtf"
	.balign 4, 0

	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own tidal market, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/shoal.py
	.global Field_FabShoal
Field_FabShoal:
	map_header 0, 0, 108, 88, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 108, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 88, 16, 16, 0, 0, 255, 255
	map_offset Field_FabShoal, .LField_FabShoal_METATILES
	map_offset Field_FabShoal, .LField_FabShoal_SHAPES
	map_offset Field_FabShoal, .LField_FabShoal_GRID
	map_offset Field_FabShoal, .LField_FabShoal_ANIMATION
	map_offset Field_FabShoal
	map_offset Field_FabShoal, .LField_FabShoal_MARKERS
.LField_FabShoal_METATILES:
	.incbin "games/tbs/src/map/fab_shoal/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabShoal_SHAPES:
	.incbin "games/tbs/src/map/fab_shoal/shapes.table.lz"
	.balign 4, 0
.LField_FabShoal_GRID:
	.incbin "games/tbs/src/map/fab_shoal/map.grid.lz"
	.balign 4, 0
.LField_FabShoal_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabShoal_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabShoal_Palette
Field_FabShoal_Palette:
	.incbin "games/tbs/src/map/fab_shoal/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabShoal_TilesA
Field_FabShoal_TilesA:
	.incbin "games/tbs/src/map/fab_shoal/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabShoal_TilesB
Field_FabShoal_TilesB:
	.incbin "games/tbs/src/map/fab_shoal/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabShoal_TilesC
Field_FabShoal_TilesC:
	.incbin "games/tbs/src/map/fab_shoal/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabShoal_TilesD
Field_FabShoal_TilesD:
	.incbin "games/tbs/src/map/fab_shoal/tiles_d.4bpp.mtf"
	.balign 4, 0

	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own canyon, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/canyon.py
	.global Field_FabCanyon
Field_FabCanyon:
	map_header 0, 0, 92, 108, 2, 1, 3, 1, 1, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 92, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 108, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCanyon, .LField_FabCanyon_METATILES
	map_offset Field_FabCanyon, .LField_FabCanyon_SHAPES
	map_offset Field_FabCanyon, .LField_FabCanyon_GRID
	map_offset Field_FabCanyon
	map_offset Field_FabCanyon
	map_offset Field_FabCanyon, .LField_FabCanyon_MARKERS
.LField_FabCanyon_METATILES:
	.incbin "games/tbs/src/map/fab_canyon/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCanyon_SHAPES:
	.incbin "games/tbs/src/map/fab_canyon/shapes.table.lz"
	.balign 4, 0
.LField_FabCanyon_GRID:
	.incbin "games/tbs/src/map/fab_canyon/map.grid.lz"
	.balign 4, 0
.LField_FabCanyon_MARKERS:
	treasure_spot 40, 35, 100
	treasure_spot 23, 31, 101
	treasure_spot 6, 17, 102
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCanyon_Palette
Field_FabCanyon_Palette:
	.incbin "games/tbs/src/map/fab_canyon/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCanyon_TilesA
Field_FabCanyon_TilesA:
	.incbin "games/tbs/src/map/fab_canyon/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCanyon_TilesB
Field_FabCanyon_TilesB:
	.incbin "games/tbs/src/map/fab_canyon/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCanyon_TilesC
Field_FabCanyon_TilesC:
	.incbin "games/tbs/src/map/fab_canyon/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCanyon_TilesD
Field_FabCanyon_TilesD:
	.incbin "games/tbs/src/map/fab_canyon/tiles_d.4bpp.mtf"
	.balign 4, 0

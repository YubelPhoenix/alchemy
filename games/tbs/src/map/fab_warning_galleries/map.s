	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/warning_galleries.py
	.global Field_FabWarningGalleries
Field_FabWarningGalleries:
	map_header 0, 0, 104, 56, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 104, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 56, 16, 16, 0, 0, 255, 255
	map_offset Field_FabWarningGalleries, .LField_FabWarningGalleries_METATILES
	map_offset Field_FabWarningGalleries, .LField_FabWarningGalleries_SHAPES
	map_offset Field_FabWarningGalleries, .LField_FabWarningGalleries_GRID
	map_offset Field_FabWarningGalleries
	map_offset Field_FabWarningGalleries
	map_offset Field_FabWarningGalleries, .LField_FabWarningGalleries_MARKERS
.LField_FabWarningGalleries_METATILES:
	.incbin "games/tbs/src/map/fab_warning_galleries/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabWarningGalleries_SHAPES:
	.incbin "games/tbs/src/map/fab_warning_galleries/shapes.table.lz"
	.balign 4, 0
.LField_FabWarningGalleries_GRID:
	.incbin "games/tbs/src/map/fab_warning_galleries/map.grid.lz"
	.balign 4, 0
.LField_FabWarningGalleries_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabWarningGalleries_Palette
Field_FabWarningGalleries_Palette:
	.incbin "games/tbs/src/map/fab_warning_galleries/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabWarningGalleries_TilesA
Field_FabWarningGalleries_TilesA:
	.incbin "games/tbs/src/map/fab_warning_galleries/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabWarningGalleries_TilesB
Field_FabWarningGalleries_TilesB:
	.incbin "games/tbs/src/map/fab_warning_galleries/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabWarningGalleries_TilesC
Field_FabWarningGalleries_TilesC:
	.incbin "games/tbs/src/map/fab_warning_galleries/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabWarningGalleries_TilesD
Field_FabWarningGalleries_TilesD:
	.incbin "games/tbs/src/map/fab_warning_galleries/tiles_d.4bpp.mtf"
	.balign 4, 0

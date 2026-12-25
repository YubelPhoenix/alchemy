	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ The Observatory seen from the south: tools/ashfall_devkit/map_factory/observatory_front.py
	.global Field_FabObservatoryExterior
Field_FabObservatoryExterior:
	map_header 0, 0, 64, 72, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 64, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 72, 16, 16, 0, 0, 255, 255
	map_offset Field_FabObservatoryExterior, .LField_FabObservatoryExterior_METATILES
	map_offset Field_FabObservatoryExterior, .LField_FabObservatoryExterior_SHAPES
	map_offset Field_FabObservatoryExterior, .LField_FabObservatoryExterior_GRID
	map_offset Field_FabObservatoryExterior
	map_offset Field_FabObservatoryExterior
	map_offset Field_FabObservatoryExterior, .LField_FabObservatoryExterior_MARKERS
.LField_FabObservatoryExterior_METATILES:
	.incbin "games/tbs/src/map/fab_observatory_exterior/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabObservatoryExterior_SHAPES:
	.incbin "games/tbs/src/map/fab_observatory_exterior/shapes.table.lz"
	.balign 4, 0
.LField_FabObservatoryExterior_GRID:
	.incbin "games/tbs/src/map/fab_observatory_exterior/map.grid.lz"
	.balign 4, 0
.LField_FabObservatoryExterior_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabObservatoryExterior_Palette
Field_FabObservatoryExterior_Palette:
	.incbin "games/tbs/src/map/fab_observatory_exterior/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabObservatoryExterior_TilesA
Field_FabObservatoryExterior_TilesA:
	.incbin "games/tbs/src/map/fab_observatory_exterior/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabObservatoryExterior_TilesB
Field_FabObservatoryExterior_TilesB:
	.incbin "games/tbs/src/map/fab_observatory_exterior/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabObservatoryExterior_TilesC
Field_FabObservatoryExterior_TilesC:
	.incbin "games/tbs/src/map/fab_observatory_exterior/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabObservatoryExterior_TilesD
Field_FabObservatoryExterior_TilesD:
	.incbin "games/tbs/src/map/fab_observatory_exterior/tiles_d.4bpp.mtf"
	.balign 4, 0

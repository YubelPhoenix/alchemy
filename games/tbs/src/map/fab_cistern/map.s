	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's rock and stone: tools/ashfall_devkit/map_factory/aqueduct.py
	.global Field_FabCistern
Field_FabCistern:
	map_header 0, 0, 34, 44, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 34, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 44, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCistern, .LField_FabCistern_METATILES
	map_offset Field_FabCistern, .LField_FabCistern_SHAPES
	map_offset Field_FabCistern, .LField_FabCistern_GRID
	map_offset Field_FabCistern, .LField_FabCistern_ANIMATION
	map_offset Field_FabCistern, .LField_FabCistern_BLEND
	map_offset Field_FabCistern, .LField_FabCistern_MARKERS
.LField_FabCistern_METATILES:
	.incbin "games/tbs/src/map/fab_cistern/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCistern_SHAPES:
	.incbin "games/tbs/src/map/fab_cistern/shapes.table.lz"
	.balign 4, 0
.LField_FabCistern_GRID:
	.incbin "games/tbs/src/map/fab_cistern/map.grid.lz"
	.balign 4, 0
.LField_FabCistern_ANIMATION:
	.incbin "games/tbs/src/map/fab_cistern/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCistern_BLEND:
	.incbin "games/tbs/src/map/fab_aqueduct/blend.script.lz"
	.balign 4, 0
.LField_FabCistern_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCistern_Palette
Field_FabCistern_Palette:
	.incbin "games/tbs/src/map/fab_cistern/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCistern_TilesA
Field_FabCistern_TilesA:
	.incbin "games/tbs/src/map/fab_cistern/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCistern_TilesB
Field_FabCistern_TilesB:
	.incbin "games/tbs/src/map/fab_cistern/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCistern_TilesC
Field_FabCistern_TilesC:
	.incbin "games/tbs/src/map/fab_cistern/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCistern_TilesD
Field_FabCistern_TilesD:
	.incbin "games/tbs/src/map/fab_cistern/tiles_d.4bpp.mtf"
	.balign 4, 0

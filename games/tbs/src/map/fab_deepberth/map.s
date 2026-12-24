	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own harbour, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/deepberth.py
	.global Field_FabDeepberth
Field_FabDeepberth:
	map_header 0, 0, 120, 100, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 120, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 100, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDeepberth, .LField_FabDeepberth_METATILES
	map_offset Field_FabDeepberth, .LField_FabDeepberth_SHAPES
	map_offset Field_FabDeepberth, .LField_FabDeepberth_GRID
	map_offset Field_FabDeepberth, .LField_FabDeepberth_ANIMATION
	map_offset Field_FabDeepberth
	map_offset Field_FabDeepberth, .LField_FabDeepberth_MARKERS
.LField_FabDeepberth_METATILES:
	.incbin "games/tbs/src/map/fab_deepberth/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDeepberth_SHAPES:
	.incbin "games/tbs/src/map/fab_deepberth/shapes.table.lz"
	.balign 4, 0
.LField_FabDeepberth_GRID:
	.incbin "games/tbs/src/map/fab_deepberth/map.grid.lz"
	.balign 4, 0
.LField_FabDeepberth_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabDeepberth_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDeepberth_Palette
Field_FabDeepberth_Palette:
	.incbin "games/tbs/src/map/fab_deepberth/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDeepberth_TilesA
Field_FabDeepberth_TilesA:
	.incbin "games/tbs/src/map/fab_deepberth/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberth_TilesB
Field_FabDeepberth_TilesB:
	.incbin "games/tbs/src/map/fab_deepberth/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberth_TilesC
Field_FabDeepberth_TilesC:
	.incbin "games/tbs/src/map/fab_deepberth/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberth_TilesD
Field_FabDeepberth_TilesD:
	.incbin "games/tbs/src/map/fab_deepberth/tiles_d.4bpp.mtf"
	.balign 4, 0

	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ The Crucible's own square, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/crucible_square.py
	.global Field_FabCrucible
Field_FabCrucible:
	map_header 0, 0, 124, 116, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 124, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 116, 16, 16, 0, 0, 255, 255
	map_offset Field_FabCrucible, .LField_FabCrucible_METATILES
	map_offset Field_FabCrucible, .LField_FabCrucible_SHAPES
	map_offset Field_FabCrucible, .LField_FabCrucible_GRID
	map_offset Field_FabCrucible, .LField_FabCrucible_ANIMATION
	map_offset Field_FabCrucible
	map_offset Field_FabCrucible, .LField_FabCrucible_MARKERS
.LField_FabCrucible_METATILES:
	.incbin "games/tbs/src/map/fab_crucible/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabCrucible_SHAPES:
	.incbin "games/tbs/src/map/fab_crucible/shapes.table.lz"
	.balign 4, 0
.LField_FabCrucible_GRID:
	.incbin "games/tbs/src/map/fab_crucible/map.grid.lz"
	.balign 4, 0
.LField_FabCrucible_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabCrucible_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabCrucible_Palette
Field_FabCrucible_Palette:
	.incbin "games/tbs/src/map/fab_crucible/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabCrucible_TilesA
Field_FabCrucible_TilesA:
	.incbin "games/tbs/src/map/fab_crucible/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCrucible_TilesB
Field_FabCrucible_TilesB:
	.incbin "games/tbs/src/map/fab_crucible/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCrucible_TilesC
Field_FabCrucible_TilesC:
	.incbin "games/tbs/src/map/fab_crucible/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabCrucible_TilesD
Field_FabCrucible_TilesD:
	.incbin "games/tbs/src/map/fab_crucible/tiles_d.4bpp.mtf"
	.balign 4, 0

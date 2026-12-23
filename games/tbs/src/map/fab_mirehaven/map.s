	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own village, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/mirehaven.py
	.global Field_FabMirehaven
Field_FabMirehaven:
	map_header 0, 0, 92, 84, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 92, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_FabMirehaven, .LField_FabMirehaven_METATILES
	map_offset Field_FabMirehaven, .LField_FabMirehaven_SHAPES
	map_offset Field_FabMirehaven, .LField_FabMirehaven_GRID
	map_offset Field_FabMirehaven, .LField_FabMirehaven_ANIMATION
	map_offset Field_FabMirehaven
	map_offset Field_FabMirehaven, .LField_FabMirehaven_MARKERS
.LField_FabMirehaven_METATILES:
	.incbin "games/tbs/src/map/fab_mirehaven/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabMirehaven_SHAPES:
	.incbin "games/tbs/src/map/fab_mirehaven/shapes.table.lz"
	.balign 4, 0
.LField_FabMirehaven_GRID:
	.incbin "games/tbs/src/map/fab_mirehaven/map.grid.lz"
	.balign 4, 0
.LField_FabMirehaven_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabMirehaven_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabMirehaven_Palette
Field_FabMirehaven_Palette:
	.incbin "games/tbs/src/map/fab_mirehaven/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabMirehaven_TilesA
Field_FabMirehaven_TilesA:
	.incbin "games/tbs/src/map/fab_mirehaven/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabMirehaven_TilesB
Field_FabMirehaven_TilesB:
	.incbin "games/tbs/src/map/fab_mirehaven/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabMirehaven_TilesC
Field_FabMirehaven_TilesC:
	.incbin "games/tbs/src/map/fab_mirehaven/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabMirehaven_TilesD
Field_FabMirehaven_TilesD:
	.incbin "games/tbs/src/map/fab_mirehaven/tiles_d.4bpp.mtf"
	.balign 4, 0

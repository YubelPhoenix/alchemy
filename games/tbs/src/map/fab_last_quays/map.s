	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own harbour town round a drowned cove, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/last_quays.py
	.global Field_FabLastQuays
Field_FabLastQuays:
	map_header 0, 0, 104, 100, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 104, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 100, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLastQuays, .LField_FabLastQuays_METATILES
	map_offset Field_FabLastQuays, .LField_FabLastQuays_SHAPES
	map_offset Field_FabLastQuays, .LField_FabLastQuays_GRID
	map_offset Field_FabLastQuays, .LField_FabLastQuays_ANIMATION
	map_offset Field_FabLastQuays
	map_offset Field_FabLastQuays, .LField_FabLastQuays_MARKERS
.LField_FabLastQuays_METATILES:
	.incbin "games/tbs/src/map/fab_last_quays/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLastQuays_SHAPES:
	.incbin "games/tbs/src/map/fab_last_quays/shapes.table.lz"
	.balign 4, 0
.LField_FabLastQuays_GRID:
	.incbin "games/tbs/src/map/fab_last_quays/map.grid.lz"
	.balign 4, 0
.LField_FabLastQuays_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabLastQuays_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLastQuays_Palette
Field_FabLastQuays_Palette:
	.incbin "games/tbs/src/map/fab_last_quays/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLastQuays_TilesA
Field_FabLastQuays_TilesA:
	.incbin "games/tbs/src/map/fab_last_quays/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLastQuays_TilesB
Field_FabLastQuays_TilesB:
	.incbin "games/tbs/src/map/fab_last_quays/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLastQuays_TilesC
Field_FabLastQuays_TilesC:
	.incbin "games/tbs/src/map/fab_last_quays/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLastQuays_TilesD
Field_FabLastQuays_TilesD:
	.incbin "games/tbs/src/map/fab_last_quays/tiles_d.4bpp.mtf"
	.balign 4, 0

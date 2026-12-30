	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own camp on a beach, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/reedhaven.py
	.global Field_FabReedhaven
Field_FabReedhaven:
	map_header 0, 0, 76, 72, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 76, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 72, 16, 16, 0, 0, 255, 255
	map_offset Field_FabReedhaven, .LField_FabReedhaven_METATILES
	map_offset Field_FabReedhaven, .LField_FabReedhaven_SHAPES
	map_offset Field_FabReedhaven, .LField_FabReedhaven_GRID
	map_offset Field_FabReedhaven, .LField_FabReedhaven_ANIMATION
	map_offset Field_FabReedhaven
	map_offset Field_FabReedhaven, .LField_FabReedhaven_MARKERS
.LField_FabReedhaven_METATILES:
	.incbin "games/tbs/src/map/fab_reedhaven/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabReedhaven_SHAPES:
	.incbin "games/tbs/src/map/fab_reedhaven/shapes.table.lz"
	.balign 4, 0
.LField_FabReedhaven_GRID:
	.incbin "games/tbs/src/map/fab_reedhaven/map.grid.lz"
	.balign 4, 0
.LField_FabReedhaven_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabReedhaven_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabReedhaven_Palette
Field_FabReedhaven_Palette:
	.incbin "games/tbs/src/map/fab_reedhaven/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabReedhaven_TilesA
Field_FabReedhaven_TilesA:
	.incbin "games/tbs/src/map/fab_reedhaven/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabReedhaven_TilesB
Field_FabReedhaven_TilesB:
	.incbin "games/tbs/src/map/fab_reedhaven/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabReedhaven_TilesC
Field_FabReedhaven_TilesC:
	.incbin "games/tbs/src/map/fab_reedhaven/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabReedhaven_TilesD
Field_FabReedhaven_TilesD:
	.incbin "games/tbs/src/map/fab_reedhaven/tiles_d.4bpp.mtf"
	.balign 4, 0

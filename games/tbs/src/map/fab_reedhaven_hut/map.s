	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own hut from Lost Age pieces: tools/ashfall_devkit/map_factory/reedhaven_room.py
	.global Field_FabReedhavenHut
Field_FabReedhavenHut:
	map_header 0, 0, 40, 40, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 40, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_FabReedhavenHut, .LField_FabReedhavenHut_METATILES
	map_offset Field_FabReedhavenHut, .LField_FabReedhavenHut_SHAPES
	map_offset Field_FabReedhavenHut, .LField_FabReedhavenHut_GRID
	map_offset Field_FabReedhavenHut
	map_offset Field_FabReedhavenHut, .LField_FabReedhavenHut_BLEND
	map_offset Field_FabReedhavenHut, .LField_FabReedhavenHut_MARKERS
.LField_FabReedhavenHut_METATILES:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabReedhavenHut_SHAPES:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/shapes.table.lz"
	.balign 4, 0
.LField_FabReedhavenHut_GRID:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/map.grid.lz"
	.balign 4, 0
.LField_FabReedhavenHut_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabReedhavenHut_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabReedhavenHut_Palette
Field_FabReedhavenHut_Palette:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabReedhavenHut_TilesA
Field_FabReedhavenHut_TilesA:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabReedhavenHut_TilesB
Field_FabReedhavenHut_TilesB:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabReedhavenHut_TilesC
Field_FabReedhavenHut_TilesC:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabReedhavenHut_TilesD
Field_FabReedhavenHut_TilesD:
	.incbin "games/tbs/src/map/fab_reedhaven_hut/tiles_d.4bpp.mtf"
	.balign 4, 0

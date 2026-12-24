	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/deepberth_rooms.py
	.global Field_FabDeepberthShip
Field_FabDeepberthShip:
	map_header 0, 0, 28, 86, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 28, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 86, 16, 16, 0, 0, 255, 255
	map_offset Field_FabDeepberthShip, .LField_FabDeepberthShip_METATILES
	map_offset Field_FabDeepberthShip, .LField_FabDeepberthShip_SHAPES
	map_offset Field_FabDeepberthShip, .LField_FabDeepberthShip_GRID
	map_offset Field_FabDeepberthShip
	map_offset Field_FabDeepberthShip, .LField_FabDeepberthShip_BLEND
	map_offset Field_FabDeepberthShip, .LField_FabDeepberthShip_MARKERS
.LField_FabDeepberthShip_METATILES:
	.incbin "games/tbs/src/map/fab_deepberth_ship/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabDeepberthShip_SHAPES:
	.incbin "games/tbs/src/map/fab_deepberth_ship/shapes.table.lz"
	.balign 4, 0
.LField_FabDeepberthShip_GRID:
	.incbin "games/tbs/src/map/fab_deepberth_ship/map.grid.lz"
	.balign 4, 0
.LField_FabDeepberthShip_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabDeepberthShip_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabDeepberthShip_Palette
Field_FabDeepberthShip_Palette:
	.incbin "games/tbs/src/map/fab_deepberth_ship/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabDeepberthShip_TilesA
Field_FabDeepberthShip_TilesA:
	.incbin "games/tbs/src/map/fab_deepberth_ship/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberthShip_TilesB
Field_FabDeepberthShip_TilesB:
	.incbin "games/tbs/src/map/fab_deepberth_ship/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberthShip_TilesC
Field_FabDeepberthShip_TilesC:
	.incbin "games/tbs/src/map/fab_deepberth_ship/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabDeepberthShip_TilesD
Field_FabDeepberthShip_TilesD:
	.incbin "games/tbs/src/map/fab_deepberth_ship/tiles_d.4bpp.mtf"
	.balign 4, 0

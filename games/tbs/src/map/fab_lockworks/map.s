	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own locks, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lockworks.py
	.global Field_FabLockworks
Field_FabLockworks:
	map_header 0, 0, 128, 128, 2, 1, 3, 1, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 128, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 128, 16, 16, 0, 0, 255, 255
	map_offset Field_FabLockworks, .LField_FabLockworks_METATILES
	map_offset Field_FabLockworks, .LField_FabLockworks_SHAPES
	map_offset Field_FabLockworks, .LField_FabLockworks_GRID
	map_offset Field_FabLockworks, .LField_FabLockworks_ANIMATION
	map_offset Field_FabLockworks
	map_offset Field_FabLockworks, .LField_FabLockworks_MARKERS
.LField_FabLockworks_METATILES:
	.incbin "games/tbs/src/map/fab_lockworks/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabLockworks_SHAPES:
	.incbin "games/tbs/src/map/fab_lockworks/shapes.table.lz"
	.balign 4, 0
.LField_FabLockworks_GRID:
	.incbin "games/tbs/src/map/fab_lockworks/map.grid.lz"
	.balign 4, 0
.LField_FabLockworks_ANIMATION:
	.incbin "games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabLockworks_MARKERS:
	treasure_spot 36, 10, 100
	treasure_spots_end
	.balign 4, 0
	.global Field_FabLockworks_Palette
Field_FabLockworks_Palette:
	.incbin "games/tbs/src/map/fab_lockworks/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabLockworks_TilesA
Field_FabLockworks_TilesA:
	.incbin "games/tbs/src/map/fab_lockworks/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLockworks_TilesB
Field_FabLockworks_TilesB:
	.incbin "games/tbs/src/map/fab_lockworks/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLockworks_TilesC
Field_FabLockworks_TilesC:
	.incbin "games/tbs/src/map/fab_lockworks/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabLockworks_TilesD
Field_FabLockworks_TilesD:
	.incbin "games/tbs/src/map/fab_lockworks/tiles_d.4bpp.mtf"
	.balign 4, 0

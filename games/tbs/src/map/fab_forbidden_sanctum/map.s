	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's stone: tools/ashfall_devkit/map_factory/sanctum.py
	.global Field_FabForbiddenSanctum
Field_FabForbiddenSanctum:
	map_header 0, 0, 30, 92, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 30, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 92, 16, 16, 0, 0, 255, 255
	map_offset Field_FabForbiddenSanctum, .LField_FabForbiddenSanctum_METATILES
	map_offset Field_FabForbiddenSanctum, .LField_FabForbiddenSanctum_SHAPES
	map_offset Field_FabForbiddenSanctum, .LField_FabForbiddenSanctum_GRID
	map_offset Field_FabForbiddenSanctum
	map_offset Field_FabForbiddenSanctum, .LField_FabForbiddenSanctum_BLEND
	map_offset Field_FabForbiddenSanctum, .LField_FabForbiddenSanctum_MARKERS
.LField_FabForbiddenSanctum_METATILES:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabForbiddenSanctum_SHAPES:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/shapes.table.lz"
	.balign 4, 0
.LField_FabForbiddenSanctum_GRID:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/map.grid.lz"
	.balign 4, 0
.LField_FabForbiddenSanctum_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabForbiddenSanctum_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabForbiddenSanctum_Palette
Field_FabForbiddenSanctum_Palette:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabForbiddenSanctum_TilesA
Field_FabForbiddenSanctum_TilesA:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabForbiddenSanctum_TilesB
Field_FabForbiddenSanctum_TilesB:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabForbiddenSanctum_TilesC
Field_FabForbiddenSanctum_TilesC:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabForbiddenSanctum_TilesD
Field_FabForbiddenSanctum_TilesD:
	.incbin "games/tbs/src/map/fab_forbidden_sanctum/tiles_d.4bpp.mtf"
	.balign 4, 0

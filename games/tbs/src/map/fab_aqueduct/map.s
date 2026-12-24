	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Our own plan in the Lost Age's rock and stone: tools/ashfall_devkit/map_factory/aqueduct.py
	.global Field_FabAqueduct
Field_FabAqueduct:
	map_header 0, 0, 92, 84, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 92, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 84, 16, 16, 0, 0, 255, 255
	map_offset Field_FabAqueduct, .LField_FabAqueduct_METATILES
	map_offset Field_FabAqueduct, .LField_FabAqueduct_SHAPES
	map_offset Field_FabAqueduct, .LField_FabAqueduct_GRID
	map_offset Field_FabAqueduct, .LField_FabAqueduct_ANIMATION
	map_offset Field_FabAqueduct, .LField_FabAqueduct_BLEND
	map_offset Field_FabAqueduct, .LField_FabAqueduct_MARKERS
.LField_FabAqueduct_METATILES:
	.incbin "games/tbs/src/map/fab_aqueduct/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabAqueduct_SHAPES:
	.incbin "games/tbs/src/map/fab_aqueduct/shapes.table.lz"
	.balign 4, 0
.LField_FabAqueduct_GRID:
	.incbin "games/tbs/src/map/fab_aqueduct/map.grid.lz"
	.balign 4, 0
.LField_FabAqueduct_ANIMATION:
	.incbin "games/tbs/src/map/fab_aqueduct/tileset_anims.script.lz"
	.balign 4, 0
.LField_FabAqueduct_BLEND:
	.incbin "games/tbs/src/map/fab_aqueduct/blend.script.lz"
	.balign 4, 0
.LField_FabAqueduct_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabAqueduct_Palette
Field_FabAqueduct_Palette:
	.incbin "games/tbs/src/map/fab_aqueduct/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabAqueduct_TilesA
Field_FabAqueduct_TilesA:
	.incbin "games/tbs/src/map/fab_aqueduct/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabAqueduct_TilesB
Field_FabAqueduct_TilesB:
	.incbin "games/tbs/src/map/fab_aqueduct/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabAqueduct_TilesC
Field_FabAqueduct_TilesC:
	.incbin "games/tbs/src/map/fab_aqueduct/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabAqueduct_TilesD
Field_FabAqueduct_TilesD:
	.incbin "games/tbs/src/map/fab_aqueduct/tiles_d.4bpp.mtf"
	.balign 4, 0

	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
@ Brenna's forge from Lost Age pieces: tools/ashfall_devkit/map_factory/brenna_forge.py
	.global Field_FabBrennaForge
Field_FabBrennaForge:
	map_header 0, 0, 34, 28, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 34, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_FabBrennaForge, .LField_FabBrennaForge_METATILES
	map_offset Field_FabBrennaForge, .LField_FabBrennaForge_SHAPES
	map_offset Field_FabBrennaForge, .LField_FabBrennaForge_GRID
	map_offset Field_FabBrennaForge
	map_offset Field_FabBrennaForge, .LField_FabBrennaForge_BLEND
	map_offset Field_FabBrennaForge, .LField_FabBrennaForge_MARKERS
.LField_FabBrennaForge_METATILES:
	.incbin "games/tbs/src/map/fab_brenna_forge/metatiles.delta1.lz"
	.balign 4, 0
.LField_FabBrennaForge_SHAPES:
	.incbin "games/tbs/src/map/fab_brenna_forge/shapes.table.lz"
	.balign 4, 0
.LField_FabBrennaForge_GRID:
	.incbin "games/tbs/src/map/fab_brenna_forge/map.grid.lz"
	.balign 4, 0
.LField_FabBrennaForge_BLEND:
	.incbin "games/tbs/src/map/fab_veylan_storehouse/blend.script.lz"
	.balign 4, 0
.LField_FabBrennaForge_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_FabBrennaForge_Palette
Field_FabBrennaForge_Palette:
	.incbin "games/tbs/src/map/fab_brenna_forge/palette.gbapal.lz"
	.balign 4, 0
	.global Field_FabBrennaForge_TilesA
Field_FabBrennaForge_TilesA:
	.incbin "games/tbs/src/map/fab_brenna_forge/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBrennaForge_TilesB
Field_FabBrennaForge_TilesB:
	.incbin "games/tbs/src/map/fab_brenna_forge/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBrennaForge_TilesC
Field_FabBrennaForge_TilesC:
	.incbin "games/tbs/src/map/fab_brenna_forge/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_FabBrennaForge_TilesD
Field_FabBrennaForge_TilesD:
	.incbin "games/tbs/src/map/fab_brenna_forge/tiles_d.4bpp.mtf"
	.balign 4, 0

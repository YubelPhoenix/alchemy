	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorRegionTrialTrail
Field_EditorRegionTrialTrail:
	map_header 0, 0, 48, 36, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 36, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorRegionTrialTrail, .LField_EditorRegionTrialTrail_METATILES
	map_offset Field_EditorRegionTrialTrail, .LField_EditorRegionTrialTrail_SHAPES
	map_offset Field_EditorRegionTrialTrail, .LField_EditorRegionTrialTrail_GRID
	map_offset Field_EditorRegionTrialTrail
	map_offset Field_EditorRegionTrialTrail
	map_offset Field_EditorRegionTrialTrail, .LField_EditorRegionTrialTrail_MARKERS
.LField_EditorRegionTrialTrail_METATILES:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorRegionTrialTrail_SHAPES:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/shapes.table.lz"
	.balign 4, 0
.LField_EditorRegionTrialTrail_GRID:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/map.grid.lz"
	.balign 4, 0
.LField_EditorRegionTrialTrail_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorRegionTrialTrailPalette
Tileset_EditorRegionTrialTrailPalette:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/palette.gbapal.lz"
	.balign 4, 0
	.global Tileset_EditorRegionTrialTrailTilesA
Tileset_EditorRegionTrialTrailTilesA:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialTrailTilesB
Tileset_EditorRegionTrialTrailTilesB:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialTrailTilesC
Tileset_EditorRegionTrialTrailTilesC:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Tileset_EditorRegionTrialTrailTilesD
Tileset_EditorRegionTrialTrailTilesD:
	.incbin "games/tbs/src/map/map_editor_regiontrialtrail/tiles_d.4bpp.mtf"
	.balign 4, 0

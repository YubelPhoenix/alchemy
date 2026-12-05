	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_EditorMournhollowCottage
Field_EditorMournhollowCottage:
	map_header 0, 0, 32, 38, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 32, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 64, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_EditorMournhollowCottage, .LField_EditorMournhollowCottage_METATILES
	map_offset Field_EditorMournhollowCottage, .LField_EditorMournhollowCottage_SHAPES
	map_offset Field_EditorMournhollowCottage, .LField_EditorMournhollowCottage_GRID
	map_offset Field_EditorMournhollowCottage
	map_offset Field_EditorMournhollowCottage
	map_offset Field_EditorMournhollowCottage , .LField_EditorMournhollowCottage_MARKERS
.LField_EditorMournhollowCottage_METATILES:
	.incbin "games/tbs/src/map/map_editor_mournhollowcottage/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorMournhollowCottage_SHAPES:
	.incbin "games/tbs/src/map/map_editor_mournhollowcottage/shapes.table.lz"
	.balign 4, 0
.LField_EditorMournhollowCottage_GRID:
	.incbin "games/tbs/src/map/map_editor_mournhollowcottage/map.grid.lz"
	.balign 4, 0
.LField_EditorMournhollowCottage_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorMournhollowCottagePalette
Tileset_EditorMournhollowCottagePalette:
	.incbin "games/tbs/src/map/map_editor_mournhollowcottage/palette.gbapal.lz"
	.balign 4, 0

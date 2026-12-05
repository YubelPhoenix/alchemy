	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorMournhollowRecords
Field_EditorMournhollowRecords:
	map_header 0, 0, 36, 28, 3, 1, 2, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 36, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 28, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorMournhollowRecords, .LField_EditorMournhollowRecords_METATILES
	map_offset Field_EditorMournhollowRecords, .LField_EditorMournhollowRecords_SHAPES
	map_offset Field_EditorMournhollowRecords, .LField_EditorMournhollowRecords_GRID
	map_offset Field_EditorMournhollowRecords, .LField_EditorMournhollowRecords_ANIMATION
	map_offset Field_EditorMournhollowRecords, .LField_EditorMournhollowRecords_BLEND
	map_offset Field_EditorMournhollowRecords, .LField_EditorMournhollowRecords_MARKERS
.LField_EditorMournhollowRecords_METATILES:
	.incbin "games/tbs/src/map/map_editor_mournhollowrecords/metatiles.delta1.lz"
	.balign 4, 0
.LField_EditorMournhollowRecords_SHAPES:
	.incbin "games/tbs/src/map/map_editor_mournhollowrecords/shapes.table.lz"
	.balign 4, 0
.LField_EditorMournhollowRecords_GRID:
	.incbin "games/tbs/src/map/map_editor_mournhollowrecords/map.grid.lz"
	.balign 4, 0
.LField_EditorMournhollowRecords_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_mournhollowrecords/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorMournhollowRecords_BLEND:
	.incbin "games/tbs/src/map/map_editor_mournhollowrecords/blend.script.lz"
	.balign 4, 0
.LField_EditorMournhollowRecords_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorMournhollowRecordsPalette
Tileset_EditorMournhollowRecordsPalette:
	.incbin "games/tbs/src/map/map_editor_mournhollowrecords/palette.gbapal.lz"
	.balign 4, 0

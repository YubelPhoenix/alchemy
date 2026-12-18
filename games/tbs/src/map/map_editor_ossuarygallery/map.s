	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorOssuaryGallery
Field_EditorOssuaryGallery:
	map_header 0, 0, 60, 46, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 60, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 46, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorOssuaryGallery, .LField_EditorOssuaryGallery_METATILES
	map_offset Field_EditorOssuaryGallery, .LField_EditorOssuaryGallery_SHAPES
	map_offset Field_EditorOssuaryGallery, .LField_EditorOssuaryGallery_GRID
	map_offset Field_EditorOssuaryGallery, .LField_EditorOssuaryGallery_ANIMATION
	map_offset Field_EditorOssuaryGallery, .LField_EditorOssuaryGallery_BLEND
	map_offset Field_EditorOssuaryGallery, .LField_EditorOssuaryGallery_MARKERS
.LField_EditorOssuaryGallery_METATILES:
	.incbin "games/tbs/src/map/map_editor_ossuarygallery/metatiles.delta2.lz"
	.balign 4, 0
.LField_EditorOssuaryGallery_SHAPES:
	.incbin "games/tbs/src/map/map_editor_ossuarygallery/shapes.table.lz"
	.balign 4, 0
.LField_EditorOssuaryGallery_GRID:
	.incbin "games/tbs/src/map/map_editor_ossuarygallery/map.grid.lz"
	.balign 4, 0
.LField_EditorOssuaryGallery_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_ossuarygallery/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorOssuaryGallery_BLEND:
	.incbin "games/tbs/src/map/map_editor_ossuarygallery/blend.script.lz"
	.balign 4, 0
.LField_EditorOssuaryGallery_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_EditorOssuaryPalette
Tileset_EditorOssuaryPalette:
	.incbin "games/tbs/src/map/map_editor_ossuarygallery/palette.gbapal.lz"
	.balign 4, 0

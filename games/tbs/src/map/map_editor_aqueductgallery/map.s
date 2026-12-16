	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_AqueductGallery
Field_AqueductGallery:
	map_header 0, 0, 72, 110, 3, 1, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 72, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 110, 16, 16, 0, 0, 255, 255
	map_offset Field_AqueductGallery, .LField_AqueductGallery_METATILES
	map_offset Field_AqueductGallery, .LField_AqueductGallery_SHAPES
	map_offset Field_AqueductGallery, .LField_AqueductGallery_GRID
	map_offset Field_AqueductGallery, .LField_AqueductGallery_ANIMATION
	map_offset Field_AqueductGallery, .LField_AqueductGallery_BLEND
	map_offset Field_AqueductGallery, .LField_AqueductGallery_MARKERS
.LField_AqueductGallery_METATILES:
	.incbin "games/tbs/src/map/map_editor_aqueductgallery/metatiles.delta1.lz"
	.balign 4, 0
.LField_AqueductGallery_SHAPES:
	.incbin "games/tbs/src/map/map_editor_aqueductgallery/shapes.table.lz"
	.balign 4, 0
.LField_AqueductGallery_GRID:
	.incbin "games/tbs/src/map/map_editor_aqueductgallery/map.grid.lz"
	.balign 4, 0
.LField_AqueductGallery_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_aqueductgallery/tileset_anims.script.lz"
	.balign 4, 0
.LField_AqueductGallery_BLEND:
	.incbin "games/tbs/src/map/map_editor_aqueductgallery/blend.script.lz"
	.balign 4, 0
.LField_AqueductGallery_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Tileset_AqueductGalleryPalette
Tileset_AqueductGalleryPalette:
	.incbin "games/tbs/src/map/map_editor_aqueductgallery/palette.gbapal.lz"
	.balign 4, 0

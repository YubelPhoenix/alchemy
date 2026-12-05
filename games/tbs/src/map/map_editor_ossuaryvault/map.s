	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.balign 4
	.global Field_EditorOssuaryVault
Field_EditorOssuaryVault:
	map_header 0, 0, 48, 40, 3, 2, 1, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 255, 255
	map_layer 48, 0, 16, 16, 0, 0, 255, 255
	map_layer 0, 40, 16, 16, 0, 0, 255, 255
	map_offset Field_EditorOssuaryVault, .LField_EditorOssuaryVault_METATILES
	map_offset Field_EditorOssuaryVault, .LField_EditorOssuaryVault_SHAPES
	map_offset Field_EditorOssuaryVault, .LField_EditorOssuaryVault_GRID
	map_offset Field_EditorOssuaryVault, .LField_EditorOssuaryVault_ANIMATION
	map_offset Field_EditorOssuaryVault, .LField_EditorOssuaryVault_BLEND
	map_offset Field_EditorOssuaryVault, .LField_EditorOssuaryVault_MARKERS
.LField_EditorOssuaryVault_METATILES:
	.incbin "games/tbs/src/map/map_editor_ossuaryvault/metatiles.delta2.lz"
	.balign 4, 0
.LField_EditorOssuaryVault_SHAPES:
	.incbin "games/tbs/src/map/map_editor_ossuaryvault/shapes.table.lz"
	.balign 4, 0
.LField_EditorOssuaryVault_GRID:
	.incbin "games/tbs/src/map/map_editor_ossuaryvault/map.grid.lz"
	.balign 4, 0
.LField_EditorOssuaryVault_ANIMATION:
	.incbin "games/tbs/src/map/map_editor_ossuaryvault/tileset_anims.script.lz"
	.balign 4, 0
.LField_EditorOssuaryVault_BLEND:
	.incbin "games/tbs/src/map/map_editor_ossuaryvault/blend.script.lz"
	.balign 4, 0
.LField_EditorOssuaryVault_MARKERS:
	treasure_spots_end
	.balign 4, 0

	.global Tileset_EditorOssuaryTilesC
Tileset_EditorOssuaryTilesC:
	.incbin "games/tbs/src/map/map_editor_ossuaryvault/tiles_c.4bpp.mtf"
	.balign 4, 0

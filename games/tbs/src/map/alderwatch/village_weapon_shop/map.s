	.include "games/tbs/src/map/map.inc"
	.section .rodata
	.global Field_Alderwatch_weapon_shop
Field_Alderwatch_weapon_shop:
	map_header 0, 0, 30, 28, 3, 2, 0, 0, 2, 2, 0, 0
	map_layer 0, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 30, 0, 16, 16, 0, 0, 0xff, 0xff
	map_layer 60, 0, 16, 16, 0, 0, 0xff, 0xff
	map_offset Field_Alderwatch_weapon_shop, .LField_Alderwatch_weapon_shop_METATILES
	map_offset Field_Alderwatch_weapon_shop, .LField_Alderwatch_weapon_shop_SHAPES
	map_offset Field_Alderwatch_weapon_shop, .LField_Alderwatch_weapon_shop_GRID
	map_offset Field_Alderwatch_weapon_shop
	map_offset Field_Alderwatch_weapon_shop
	map_offset Field_Alderwatch_weapon_shop , .LField_Alderwatch_weapon_shop_MARKERS
.LField_Alderwatch_weapon_shop_METATILES:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/metatiles.delta1.lz"
	.balign 4, 0
.LField_Alderwatch_weapon_shop_SHAPES:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/shapes.table.lz"
	.balign 4, 0
.LField_Alderwatch_weapon_shop_GRID:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/map.grid.lz"
	.balign 4, 0
.LField_Alderwatch_weapon_shop_MARKERS:
	treasure_spots_end
	.balign 4, 0
	.global Field_Alderwatch_weapon_shop_Palette
Field_Alderwatch_weapon_shop_Palette:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/palette.gbapal.lz"
	.balign 4, 0
	.global Field_Alderwatch_weapon_shop_TilesA
Field_Alderwatch_weapon_shop_TilesA:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/tiles_a.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_weapon_shop_TilesB
Field_Alderwatch_weapon_shop_TilesB:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/tiles_b.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_weapon_shop_TilesC
Field_Alderwatch_weapon_shop_TilesC:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/tiles_c.4bpp.mtf"
	.balign 4, 0
	.global Field_Alderwatch_weapon_shop_TilesD
Field_Alderwatch_weapon_shop_TilesD:
	.incbin "games/tbs/src/map/alderwatch/village_weapon_shop/tiles_d.4bpp.mtf"
	.balign 4, 0

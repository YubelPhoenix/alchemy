"""Static source contracts for the shared alternate-Jenna weapon."""
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
TBS = ROOT / 'games/tbs'
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
from battleforge import parse_array
sys.path.insert(0, str(ROOT / 'tools/dark_story'))
from build_vengeance_art import pack, DEST


class TisiphoneVengeance(unittest.TestCase):
    def test_native_item_and_ability_values(self):
        item = parse_array(TBS/'src/game/item_table.c', 'gItem_DefinitionTable')[28]['fields']
        self.assertEqual((item['price'], item['primaryBonus'], item['unleashChance'], item['unleashAbility']), (23000,178,7,'ABILITY_VENGEANCE'))
        self.assertEqual(item['equipMask'], 0x20)
        ability = parse_array(TBS/'src/game/abilities.c', 'gAbilityDefinitions')[209]['fields']
        self.assertEqual((ability['element'], ability['power'], ability['effect'], ability['range']), ('ELEMENT_VENUS',71,'ABILITY_EFFECT_VENGEANCE',1))
        self.assertIn('ABILITY_FORMULA_ATTACK', ability['flags'])

    def test_original_art_and_icon(self):
        self.assertEqual(DEST.read_bytes(), pack())
        self.assertEqual((TBS/'src/graphics/ui/menu_icons/item_255.png').read_bytes(), (ROOT/'games/tla/src/graphics/ui/menu_icons/item_212.png').read_bytes())

    def test_source_multiplier_and_cadence(self):
        turn = (TBS/'src/battle/battle/turn.c').read_text()
        self.assertIn('roll <= 127 ? 2 : roll <= 178 ? 1 : 0',turn)
        effect = (TBS/'src/battle_anim/parts/vengeance.c').read_text()
        self.assertIn('{0, 0, 1, 0, 0, 0, 1}, {1, 0, 1, 1, 0, 0, 1}, {1, 1, 1, 1, 1, 1, 1}',effect)
        # Original TLA layout and fixed-point timing, not a rescaled redraw.
        original = (ROOT/'recon/tla/en/main/081811d4.c').read_text()
        for statement in ('REG_BG2PA = 0x100;', 'REG_BLDALPHA = 0x410;',
                          'REG_BG2Y = 0xffffd800;', 'REG_WININ = 0x3737;',
                          'REG_WINOUT = 0x2033;', '#define VENGEANCE_FRAMES 124',
                          'speed = speed * 52 / 64;', 'frame - 22) % 12 > 3',
                          'i * 12 + 26', 'blade->x -= blade->velocityX;',
                          'work->sheet + 0x2100', 'work->sheet + 0x4200',
                          'work->sheet + 0x42cc', 'work->sheet + 0x4530'):
            self.assertIn(statement, original)
            self.assertIn(statement, effect)
        self.assertEqual(len(pack()), 128 + 88*192 + 17*12 + 51*12 + 14*13)
        self.assertIn('BattleAnim_StartTiledCanvas(0)', effect)
        self.assertIn('side = args->side;', effect)
        self.assertIn('camera->yaw -= 128', effect)
        self.assertIn('camera->yaw += 128', effect)
        self.assertIn('ENEMY_ID_FIRST + ENEMY_ROW_WISE_ONE', effect)
        self.assertIn('AnotherVale_BarrierImpact(args->targets[0], WISE_BARRIER_PSYNERGY)', effect)
        self.assertIn('frame == 108', effect)

    def test_scoped_equipment_and_proc(self):
        party = (TBS/'src/game/game/party.c').read_text()
        self.assertIn('if (IS_ASH_JENNA_ENEMY(enemyId) && count < INVENTORY_SLOTS)',party)
        self.assertIn('ITEM_TISIPHONE_EDGE | INVENTORY_EQUIPPED',party)
        ai = (TBS/'src/battle/battle/enemy_ai.c').read_text()
        self.assertIn('unit->id != ENEMY_ID_FIRST + ENEMY_ROW_ASH_JENNA_BILIBIN', ai)
        self.assertIn('(35 * 65536 / 100)', ai)
        self.assertIn('abilityId = ABILITY_VENGEANCE;', ai)


if __name__ == '__main__':
    unittest.main()

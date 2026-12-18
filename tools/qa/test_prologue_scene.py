"""The playable prologue, Another Vale: its words, its way in and out, and what it must not say.
Static; the scene itself was played natively from New Game to Isaac's bedroom."""
import re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TBS = ROOT / 'games/tbs'
sys.path.insert(0, str(ROOT / 'tools'))
from dark_story_rewrite import decode_msgstr


def lines():
    found = {}
    for block in re.split(r'\n\s*\n', (TBS / 'text/en.po').read_text(encoding='utf-8')):
        m = re.search(r'^msgctxt "MsgAnotherVale(\w+)"\nmsgid "(\d+)"', block, re.M)
        if m:
            found[int(m[2])] = (m[1], decode_msgstr(block))
    return found


class PrologueScene(unittest.TestCase):
    def test_ids(self):
        self.assertEqual(sorted(lines()), list(range(13835, 13845)) + list(range(13919, 13935)))

    def test_anonymous_speakers_no_blame_and_chosen_names(self):
        said = dict(lines().values())
        non_speech = {'EnemyCasts', 'Hint', 'Skip', 'Roof', 'Voice'}
        for name, text in said.items():
            self.assertNotRegex(text, r'Heart|Empyror|\?\?\?|Garet|Aleph', name)
            if name not in non_speech:
                self.assertNotRegex(text, r'^(Ash Jenna|The Wise One):', name)
        self.assertEqual(said['EnemyCasts'], 'The Wise One casts {argument_ability_name}!')
        self.assertEqual(said['Names'], r'{actor_name:5}?\n{actor_name:1}?{end_wait}')
        self.assertEqual(said['ArrivalNames'], r'{actor_name:5}?!\n{actor_name:1}?!{end_wait}')
        turn = (TBS / 'src/battle/battle/turn.c').read_text()
        self.assertIn('request->unitId > ALLY_MAX && gBattleWork->formation == FORMATION_ANOTHER_VALE', turn)
        party = (TBS / 'src/game/game/party.c').read_text()
        self.assertIn('index == ENEMY_ROW_WISE_ONE ? MsgEnemyWiseOnePrologue', party)
        battle = (TBS / 'src/battle/another_vale_battle.c').read_text()
        self.assertIn('static const u8 she[] = "???";', battle)
        self.assertIn('{actor_name:1}, wake up!', said['Voice'])
        self.assertIn('{actor_name:1}, wake up!', (TBS / 'text/en.po').read_text(encoding='utf-8').split('msgctxt "MsgValeWake"')[1][:120])

    def test_layout(self):
        for name, text in lines().values():
            rows = re.sub(r'\{[^}]*\}', '', re.sub(r'\{actor_name:\d\}', 'X' * 8, text)).split('\\n')
            self.assertLessEqual(len(rows), 3)
            self.assertLessEqual(max(map(len, rows)), 27, name)

    def test_new_game_is_rolled_from_the_same_seed(self):
        screen = (TBS / 'src/menu/file_screen.c').read_text()
        self.assertRegex(screen, r'v5 = gRandomSeed;\s+SaveBlock_InitializeDefaults\(\);\s+ANOTHER_VALE_SEED = v5;')
        battle = (TBS / 'src/battle/another_vale_battle.c').read_text()
        self.assertRegex(battle, r'gRandomSeed = seed;\s+SaveBlock_InitializeDefaultsFar\(\);')

    def test_prologue_is_entered_only_after_confirmed_new_game(self):
        screen = (TBS / 'src/menu/file_screen.c').read_text()
        sequence = (TBS / 'src/overworld/overworld/sequence_manager.c').read_text()
        entry = screen.split('if (v6 == 0) {', 2)[2].split('// Continue a file')[0]
        self.assertIn('NameEntry_EditMemberName(v7)', entry)
        self.assertIn('goto menu_top;', entry)
        self.assertIn('gSaveBlock.sceneId = (s32)&SceneId_AnotherVale;', entry)
        self.assertEqual(screen.count('&SceneId_AnotherVale'), 1)
        self.assertNotIn('SceneId_AnotherVale', sequence)
        self.assertIn('gSaveBlock.sceneId = (s32)&SceneId_Title;', sequence)

    def test_temporary_weapon_is_equipped_before_final_stat_calculation(self):
        battle = (TBS / "src/battle/another_vale_battle.c").read_text()
        prepare = battle.split("void AnotherVale_PrepareParty(void)")[1].split("void AnotherVale_RestoreNewGame(void)")[0]
        self.assertRegex(prepare, r"weaponSlot = Inventory_AddItemFar\(JENNA, ITEM_TISIPHONE_EDGE\);\s+if \(weaponSlot >= 0\)\s+Inventory_EquipFar\(JENNA, weaponSlot\);")
        self.assertLess(prepare.index("Inventory_EquipFar"), prepare.index("Unit_CalculateFar"))
        self.assertNotIn("Inventory_AddItemFar", battle.split("void AnotherVale_RestoreNewGame(void)")[1])

    def test_skip_remains_outside_battle(self):
        scene = (TBS / 'src/scene/another_vale.c').read_text()
        self.assertRegex(scene, r'if \(gKeysPressed & KEY_START\)\s+AskSkip\(\);')
        self.assertIn('FieldMessage_Show(MsgAnotherValeSkip', scene)
        for path in ('include/another_vale.h', 'src/window/screens/command_row.c',
                     'src/window/screens/party_commands.c', 'src/battle/battle/encounter.c'):
            source = (TBS / path).read_text()
            self.assertNotIn('ANOTHER_VALE_SKIP_COMMAND', source)
            self.assertNotIn('ANOTHER_VALE_SKIPPED_BATTLE', source)
            self.assertNotIn('MsgAnotherValeSkip', source)

    def test_backdrop_is_reproducible(self):
        self.assertEqual(subprocess.run([sys.executable, str(ROOT / 'tools/dark_story/build_another_vale_backdrop.py'), '--check']).returncode, 0)


if __name__ == '__main__':
    unittest.main()

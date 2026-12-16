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
        self.assertEqual(sorted(lines()), list(range(13835, 13845)))

    def test_no_name_no_blame_and_chosen_names(self):
        for name, text in lines().values():
            self.assertNotRegex(text, r'Jenna|Ash|Heart|Wise|Empyror|\?\?\?|Isaac|Garet|Aleph|\{actor_name:[3-9]\}', name)
        said = dict(lines().values())
        self.assertIn('{actor_name:1}, wake up!', said['Voice'])     # the words MsgValeWake begins with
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

    def test_temporary_weapon_is_equipped_before_final_stat_calculation(self):
        battle = (TBS / "src/battle/another_vale_battle.c").read_text()
        prepare = battle.split("void AnotherVale_PrepareParty(void)")[1].split("void AnotherVale_RestoreNewGame(void)")[0]
        self.assertRegex(prepare, r"weaponSlot = Inventory_AddItemFar\(JENNA, ITEM_HUNTERS_SWORD\);\s+if \(weaponSlot >= 0\)\s+Inventory_EquipFar\(JENNA, weaponSlot\);")
        self.assertLess(prepare.index("Inventory_EquipFar"), prepare.index("Unit_CalculateFar"))
        self.assertNotIn("Inventory_AddItemFar", battle.split("void AnotherVale_RestoreNewGame(void)")[1])

    def test_battle_skip_is_formation_scoped_and_uses_normal_cleanup(self):
        row = (TBS / 'src/window/screens/command_row.c').read_text()
        party = (TBS / 'src/window/screens/party_commands.c').read_text()
        encounter = (TBS / 'src/battle/battle/encounter.c').read_text()
        scene = (TBS / 'src/scene/another_vale.c').read_text()
        self.assertRegex(row, r'if \(\(keys & KEY_START\) &&\s+gBattleWork->formation == FORMATION_ANOTHER_VALE\)')
        self.assertIn('YesNoMenu_Run(1, 0, 0, NO)', row)
        self.assertLess(row.index('Free(selectionUi)'), row.index('Message_ShowAndWait(MsgAnotherValeSkip'))
        self.assertRegex(row, r'if \(answer != YES\)\s+goto restart_row;\s+gSaveBlock.afterBattleEntrance = ANOTHER_VALE_SKIPPED_BATTLE;')
        self.assertEqual(party.count('mode == ANOTHER_VALE_SKIP_COMMAND'), 2)
        self.assertIn('goto commands_done;', party)
        self.assertRegex(encounter, r'if \(AnotherVale_IsBattle\(\) &&\s+gSaveBlock.afterBattleEntrance == ANOTHER_VALE_SKIPPED_BATTLE\)\s+goto won;')
        self.assertRegex(scene, r'if \(gSaveBlock.entrance == ANOTHER_VALE_SKIPPED_BATTLE\) \{\s+Event_Start\(\);\s+Leave\(1\);\s+Event_End\(\);')

    def test_backdrop_is_reproducible(self):
        self.assertEqual(subprocess.run([sys.executable, str(ROOT / 'tools/dark_story/build_another_vale_backdrop.py'), '--check']).returncode, 0)


if __name__ == '__main__':
    unittest.main()

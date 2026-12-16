"""Both first-meeting routes must direct Heart's reply to her commander.
Host script-order and protected-catalogue checks; not native animation evidence.
"""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[2]

class EarlyPairStaging(unittest.TestCase):
    def test_both_routes(self):
        for file, suffix in [('fuchin_temple.c', 'EARLY'), ('altin.c', 'ALTIN')]:
            with self.subTest(file=file):
                src = (ROOT / 'games/tbs/src/scene' / file).read_text()
                start = src.index('  Event_SetMessageId(MsgWeyardCampaignHeartThreat);')
                end = src.index('  GameFlag_Set(FLAG_WEYARD_PAIR_EARLY);', start)
                scene = src[start:end]
                h = 'ACTOR_WEYARD_HEART_' + suffix
                m = 'ACTOR_WEYARD_MYSTERY_' + suffix
                events = [f'Actor_FaceActor({m}, {h}, 0)',
                          f'Actor_FaceActor({h}, {m}, 0)',
                          'MsgWeyardCampaignMysteryRestraint',
                          f'Actor_SetAnimationAndWait({h}, ANIM_NOD)',
                          f'Actor_FaceActor({m}, ACTOR_PARTY_LEADER, 0)',
                          f'Actor_FaceActor({h}, ACTOR_PARTY_LEADER, 0)',
                          'MsgWeyardCampaignMysteryInquiry',
                          'MsgWeyardCampaignIsaacRefusal',
                          'MsgWeyardCampaignMysteryDeparture']
                positions = [scene.index(event) for event in events]
                self.assertEqual(positions, sorted(positions))
                self.assertIn('GameFlag_Clear(FLAG_DARK_HEART_SPEAKING)', scene)
                self.assertNotIn('GameFlag_Set(', scene)

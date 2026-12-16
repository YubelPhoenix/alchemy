"""The earned report must flow through the existing gift-aware gate event."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
TABLE = 'games/tbs/src/scene/alderwatch_scene_tables.inc'
SERVICES = 'games/tbs/src/scene/alderwatch_services.inc'
BASE = '603ed4a95d2642902b9ce27146250c924fe8c946'


def test_only_shadowed_trigger_removed():
    previous = subprocess.check_output(['git', 'show', BASE + ':' + TABLE], cwd=ROOT)
    redundant = b'    { TRIGGER_TALK, 8, IF_FLAG_SET(FLAG_WEYARD_ALDERWATCH_AJA_REPORT), MSGNO(MsgWeyardAlderwatchGateAfterReport) },\n'
    assert previous.count(redundant) == 1
    assert (ROOT / TABLE).read_bytes() == previous.replace(redundant, b'')
    assert (ROOT / SERVICES).read_bytes() == subprocess.check_output(['git', 'show', BASE + ':' + SERVICES], cwd=ROOT)


def test_report_and_reward_still_in_reachable_handler():
    table = (ROOT / TABLE).read_text().split('static struct Trigger sAlderwatchTriggers[] = {', 1)[1]
    assert 'IF_FLAG_SET(FLAG_ALDERWATCH_AJA_INTRO_DONE), EVENT(Alderwatch_TalkGateWatch)' in table
    assert 'CONDITION_ALWAYS, MSGNO(MsgAlderwatchGateWatchTalk)' in table
    source = (ROOT / SERVICES).read_text()
    keeper = source.split('static void Alderwatch_TalkRecordKeeper(', 1)[1].split('static void Alderwatch_Account(', 1)[0]
    assert 'GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE) &&' in keeper
    assert 'GameFlag_Set(FLAG_WEYARD_ALDERWATCH_AJA_REPORT);' in keeper
    gate = source.split('static void Alderwatch_TalkGateWatch(', 1)[1].split('static void Alderwatch_TalkScout(', 1)[0]
    assert 'if (GameFlag_Get(FLAG_WEYARD_ALDERWATCH_AJA_REPORT))\n        Alderwatch_Say(actor, MsgWeyardAlderwatchGateAfterReport);' in gate
    assert 'PartyInventory_Add(ITEM_LEATHER_GLOVES)' in gate
    assert 'GameFlag_Set(FLAG_ALDERWATCH_AJA_GIFT)' in gate

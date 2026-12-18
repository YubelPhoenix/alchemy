"""Native compilation regressions found during Round 166's offline build."""
from pathlib import Path
import subprocess
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BASE = '78c8c281d41bfe821727440b2d4f14c1324f83de'


def test_active_map_palettes_have_lossless_gba_channels():
    # The GBA encoder checks every palette entry, not only visible pixels.
    maps = ('fab_forbidden_sanctum', 'fab_observatory_ascent',
            'fab_observatory_desert_hall', 'fab_observatory_desert_summit',
            'fab_observatory_exterior', 'fab_rift_fractured',
            'map_editor_kalaysurveyancientchamber',
            'map_editor_kalaysurveyentrancestudy',
            'map_editor_kalaysurveyfloodedoriginal',
            'map_editor_kalaysurveyriftgolemsanctuary')
    for name in maps:
        p = ROOT / 'games/tbs/src/map' / name / 'palette.png'
        with Image.open(p) as im:
            assert im.mode == 'P' and im.getpalette(), p
            assert all(c % 8 == 0 for c in im.getpalette()), p
            assert im.size[0] == 16 and im.size[1] <= 16, p


def test_aftermath_declarations_precede_statements_but_guard_is_evaluated_in_scene():
    p = ROOT / 'games/tbs/src/scene/umbral_rift.c'
    scene = p.read_text().split('static void UmbralRift_Aftermath(void) {', 1)[1].split('/// ??? remains a silhouette', 1)[0]
    assert scene.lstrip().startswith('s32 debt, advance;\n  Event_Start();')
    assert scene.index('UmbralRift_Say(MsgDarkRiftPost020') < scene.index('debt = GameFlag_Get') < scene.index('advance = debt &&') < scene.index('if (debt)')
    assert scene.count('debt = GameFlag_Get') == scene.count('advance = debt &&') == 1


def test_preserve_upstream_alignment_and_tracker_ci_gates():
    text = (ROOT / '.github/workflows/validate-ashfall-dev.yml').read_text()
    for needle in ('5508cb3c1c23a34a50cf2d2029034721611e309d',
                   '61ad41d0264b39342a70a809401c5b3ed5a06a949b3a75aa9a9e6e5eb7fd0697',
                   'bash tools/ci/fetch_gnu_sources.sh',
                   'check_resource_alignment.py', 'tracker_report.py --check',
                   'beat_validator.py --github', 'tracker_schema.py'):
        assert needle in text
    assert '0x080a16c0' in (ROOT / 'games/tbs/main.ld').read_text()
    assert (ROOT / 'tools/ci/fetch_gnu_sources.sh').is_file()

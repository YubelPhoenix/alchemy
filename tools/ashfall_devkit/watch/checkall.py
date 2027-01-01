#!/usr/bin/env python3
"""Every check on what a player sees and does, one after another, before a save. exit 1 when any of them finds something new.
The ones which play the game need ASHFALL_ROM, ASHFALL_SAVE and ASHFALL_MGBA_HOST, and say so when they were not run."""
import os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(HERE)); import play
RUN = [('what the author found', [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'tools/qa/test_author_found.py', 'tools/qa/test_story_people.py', 'tools/qa/test_scenewatch_visibility.py', 'tools/qa/test_weyard_map_art.py', 'tools/qa/test_moving_water.py', 'tools/qa/test_nereth_music.py']),
       ('places on the maps', [sys.executable, str(HERE/'places.py'), '--known']), ('doubles', [sys.executable, str(HERE/'copycats.py')]), ('cut pictures', [sys.executable, str(HERE/'cutpictures.py')]), ('battle pictures', [sys.executable, str(HERE/'battlepictures.py')]), ('walking everywhere', [sys.executable, str(HERE/'walktest.py')]),
       ('music', [sys.executable, str(HERE/'musiccheck.py')]), ('enemies everywhere', [sys.executable, str(HERE/'encounters.py')]), ('the Monsterpedia', [sys.executable, str(HERE/'monsterpedia.py')]), ('who knows whom', [sys.executable, str(HERE/'whoknows.py')]), ('balance', [sys.executable, str(HERE/'balance.py')])]
bad = 0
for name, cmd in RUN+([('scenes', [sys.executable, str(HERE/'scenewatch.py'), 'run']), ('a fallen foe', [sys.executable, str(HERE/'retarget.py')]), ('a grabbed hero', [sys.executable, str(HERE/'grabbed.py')]), ('playing our places', [sys.executable, str(HERE/'sweep.py'), '--all']), ('walking away early', [sys.executable, str(HERE/'leaveearly.py')])]+([('old saves', [sys.executable, str(HERE/'oldsaves.py')])] if os.environ.get('ASHFALL_SAVES') else []) if play.ready() else []):
    t = time.time(); r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True); bad |= r.returncode != 0; print(f'{"ok     " if r.returncode == 0 else "LOOK AT"} {name} ({time.time()-t:.0f} s)')
    if r.returncode: print('   '+(r.stdout+r.stderr).strip()[-2500:].replace('\n', '\n   '))
if not play.ready(): print('NOT RUN scenes, walking away early, old saves: no built game to play')
sys.exit(bad)

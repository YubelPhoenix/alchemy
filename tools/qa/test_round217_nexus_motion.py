"""Round217: only Nexus convergence presentation changes; original flags and statepack remain."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
SCENE='games/tbs/src/scene/umbral_rift.c'
BASE='171de2252c'
def test_scope():
    assert subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'],cwd=ROOT,text=True).splitlines()==[SCENE]
    old=subprocess.check_output(['git','show',BASE+':'+SCENE],cwd=ROOT,text=True)
    now=(ROOT/SCENE).read_text()
    a=now.index('// During the second Reveal cast'); b=now.index('// The Venus reliquary',a)
    assert (now[:a]+now[b:]).replace('    Sound_PlaySong(SE_WARP);\n    if (GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST))\n      UmbralRift_AnimateNexusConvergence();','    UmbralRift_ApplyNexusConvergence();\n    Sound_PlaySong(SE_WARP);').replace('PSYNERGY_PHASE_BEFORE_CAST), 0, CONDITION_ALWAYS, EVENT(UmbralRift_NexusReveal)','PSYNERGY_PHASE_ACTS), 0, CONDITION_ALWAYS, EVENT(UmbralRift_NexusReveal)')==old
    assert now.count('UmbralRift_ApplyNexusConvergence();')==1

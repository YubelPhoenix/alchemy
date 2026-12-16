"""Round 109 ownership invariant: only the eight archive message placement arguments change."""
from pathlib import Path
import subprocess, re
ROOT=Path(__file__).resolve().parents[2]
BASE='88aa673dfd9e54d2e4d4531859bea4e579bc4423'
SCENE='games/tbs/src/scene/gaol.c'
# Before commit, audit the live round; afterwards audit its exact historical commit
# so later approved development does not invalidate this round's ownership proof.
REL=str(Path(__file__).resolve().relative_to(ROOT))
ROUND=subprocess.check_output(['git','log','-1','--diff-filter=A','--format=%H','--',REL],cwd=ROOT,text=True).strip()

def test_exact_archive_only_change():
    old=subprocess.check_output(['git','show',BASE+':'+SCENE],cwd=ROOT,text=True)
    start=old.index('static void ArchiveVest(void) {')
    end=old.index('static const struct SceneEntrance archiveEntrances',start)
    expected,n=re.subn(r'(FieldMessage_Show\([^\n]*?),1\)',r'\1,0x41)',old[start:end])
    assert n==8
    actual=subprocess.check_output(['git','show',ROUND+':'+SCENE],cwd=ROOT,text=True) if ROUND else (ROOT/SCENE).read_text()
    assert actual==old[:start]+expected+old[end:]

def test_no_other_game_source_changes_in_round():
    # Compare working tree to exact pre-round checkpoint. All non-Archive game source is forbidden.
    files=subprocess.check_output(['git','diff','--name-only',BASE]+([ROUND] if ROUND else [])+['--','games/'],cwd=ROOT,text=True).splitlines()
    assert files==[SCENE]

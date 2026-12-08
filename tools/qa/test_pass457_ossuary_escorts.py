"""Formation 405 escorts are isolated native rows, preserving guardian count and art."""
from pathlib import Path
import re, subprocess
ROOT=Path(__file__).resolve().parents[2]
def read(path):return (ROOT/path).read_text()
def base(path):return subprocess.check_output(['git','show','f25f6ff2dd:'+path],cwd=ROOT,text=True)
def rows(text):return re.findall(r'    \{\n.*?\n    \},',text,re.S)
def test_enemy_rows_and_sprites_are_append_only():
    p='games/tbs/src/game/enemies.c'; old=rows(base(p)); new=rows(read(p)); assert len(new)==len(old)+2
    assert old[:-1]==new[:-3] and old[-1]==new[-1]
    for row,hp,abilities in [(181,112,'106, ABILITY_ATTACK, 110, ABILITY_ATTACK'),(182,128,'108, ABILITY_WHIRLWIND, 112, ABILITY_ATTACK')]:
        assert f'.hp = {hp},' in new[row] and abilities in new[row]
        assert '.actionStrategy = ACTION_STRATEGY_IN_ORDER,' in new[row]
    p='games/tbs/src/battle/battle_sprites.c';old=rows(base(p));new=rows(read(p));assert len(new)==191 and old==new[:189];assert new[189]==old[22] and new[190]==old[23]
def formation_rows(text):
    body=text.split('gFormations[] = {',1)[1].split('};',1)[0]
    body=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/','',body)
    result=[]; depth=0
    for i,c in enumerate(body):
        if c=='{':
            if depth==0: start=i
            depth+=1
        elif c=='}':
            depth-=1
            if depth==0:result.append(body[start:i+1])
    assert depth==0
    return result
def test_formation_exact_three_and_no_other_changes():
    p='games/tbs/src/battle/formations.c';old=formation_rows(base(p));new=formation_rows(read(p));assert len(old)==len(new);assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[405]
    assert '17, ENEMY_ROW_OSSUARY_GHOST_GUARD, ENEMY_ROW_OSSUARY_GHOST_MAGE' in new[405]
    assert '.minimumCounts = {1, 1, 1}' in new[405] and '.maximumCounts = {1, 1, 1}' in new[405]
def test_existing_names_and_enemy_bounds():
    p='games/tbs/src/game/game/party.c';s=read(p);assert 'ENEMY_ROW_OSSUARY_GHOST_GUARD ? 14 + MsgEnemyName' in s;assert 'ENEMY_ROW_OSSUARY_GHOST_MAGE ? 15 + MsgEnemyName' in s
    h=read('games/tbs/include/heart_campaign.h');assert '#define ENEMY_ROW_OSSUARY_GHOST_GUARD 181' in h and '#define ENEMY_ROW_LAST ENEMY_ROW_OSSUARY_GHOST_MAGE' in h
    assert 'recordIndex <= ENEMY_ROW_LAST' in read('games/tbs/src/game/game/units.c')
    assert read('games/tbs/text/en.po')==base('games/tbs/text/en.po')

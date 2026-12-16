"""Lighthouse formation reachability, native-stat envelopes and Xian stock. Static only."""
from round_anchor import anchored
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/battleforge'), str(ROOT/'tools')]
import battleforge as bf
from dark_story_rewrite import decode_msgstr, validate
BASE = 'f13b2c8bae90d76236ad04d7b054931a3fb3fd4e'

def old(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)

@anchored('d8022f6d1d')  # round guard: checked at its own round
def test_formation_members_and_reservations():
    d=bf.load(); fs=d['formations']; assert len(fs)>=416
    expected={412:[(54,1,1),(12,2,2)],413:[(60,1,1),(108,1,1),(119,1,1)],414:[(26,1,1),(89,1,1),(29,1,1)],415:[(95,1,1),(44,1,1),(100,1,1)]}
    for i, members in expected.items():
        f=fs[i]['fields']; assert list(zip(f['memberIds'],f['minimumCounts'],f['maximumCounts']))==members
        assert sum(f['maximumCounts'])==3
    src=bf.FORMATIONS.read_text(); prior=old('games/tbs/src/battle/formations.c'); marker='};\n\n/// The 20 enemies'
    assert src[:src.index('    // 412:')]==prior[:prior.index(marker)]
    assert bf.allocation(d)['problems']==[]
    assert bf.ENEMIES.read_text()==old('games/tbs/src/game/enemies.c')

@anchored('d8022f6d1d')  # round guard: checked at its own round
def test_placement_and_unchanged_encounter_rates(tmp_path):
    p=tmp_path/'zones.c'; p.write_text(old('games/tbs/src/overworld/encounter_zones.c'))
    base=bf.parse_array(p,'gEncounterZones'); d=bf.load(); zones=d['zones']; fs=d['formations']; es=d['enemies']
    expected={19:(106,416),20:(106,416),22:(106,416),41:(106,417),31:(56,412),32:(65,412),33:(104,413),34:(104,413),90:(329,414),94:(321,414),95:(323,414),96:(342,415),97:(340,415)}
    assert len(base)==len(zones)
    def hp(i):
        f=fs[i]['fields']; return sum(es[r]['fields']['hp']*n for r,n in zip(f['memberIds'],f['maximumCounts']))
    for i,(before,after) in enumerate(zip(base,zones)):
        a=before['fields']; b=after['fields']; assert before['comment']==after['comment']
        if i not in expected: assert a==b; continue
        x,y=expected[i]; assert {**a,'enemies':[y if v==x else v for v in a['enemies']]}==b
        assert a['weights']==b['weights'] and a['rate']==b['rate']
        assert hp(y)<=max(hp(v) for v in a['enemies'])
        assert all(es[r]['fields']['turns']==1 for r in fs[y]['fields']['memberIds'])

@anchored('dd5b93589c')  # preserve historical stock-table scope before later port addition
def test_xian_equipment_stock():
    path='games/tbs/src/shop/shop/artifacts.c'; current=(ROOT/path).read_text()
    def rows(t):
        body=t.split('sStockTable[SHOP_STOCK_ROWS][SHOP_STOCK_COLUMNS] = {',1)[1].split('};',1)[0]
        return [[int(n) for n in re.findall(r'\b\d+\b',x)] for x in re.findall(r'\{([^{}]*)\}',body)]
    before=rows(old(path)); after=rows(current); assert len(before)==len(after)
    assert [i for i,(a,b) in enumerate(zip(before,after)) if a!=b]==[17]
    assert after[17][:8]==[92,105,120,129,137,146,157,167]
    assert after[17][24:]==before[17][24:]
    assert len(after[17])==len(before[17])
    item=(ROOT/'games/tbs/src/game/item_table.c').read_text().split('// Gauntlets',1)[1].split('// Vambrace',1)[0]
    assert '.price = 1600' in item and '.secondaryBonus = 23' in item and '.equipMask = 0xff' in item
    assert 'ITEM_RARE' not in item

def test_registered_dialogue():
    path='games/tbs/text/en.po'; ctx='MsgXianMartialArtistsCantUseHeavy'; id='06169'
    def get(s): return decode_msgstr(re.search(r'msgctxt "'+ctx+r'"\nmsgid "'+id+r'"\n.*?(?=\n\n)',s,re.S)[0])
    now=get((ROOT/path).read_text()); stock=get(subprocess.check_output(['git','show','09c1b067e4:'+path],cwd=ROOT,text=True)); row=next(x for x in json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements'] if x['id']==id)
    assert row['original']==stock and row['revised'].replace('\n',r'\n')==now
    assert 'gauntlets' in now; validate(id,stock,now)

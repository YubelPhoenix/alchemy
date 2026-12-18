"""Pin reviewed restorations and corrected prompts without weakening story gates."""
import json,subprocess
from test_pass457_xian_aftercare import ROOT,entries,validate

def test_original_flavor_and_history():
    p='games/tbs/text/en.po'
    vanilla=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True))
    previous=entries(subprocess.check_output(['git','show','18b91703ff:'+p],cwd=ROOT,text=True))
    current=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    restored={r['id']:r for r in ledger['restored_vanilla']}
    for i in ['10652','10653','10654','10655','10656','03612','08092','08694']:
        assert current[i]==vanilla[i] and previous[i]!=current[i]
        assert restored[i]['restored']==vanilla[i][1]
        assert restored[i]['revised'].replace('\n',r'\n')==previous[i][1]
        assert not any(r['id']==i for r in ledger['replacements'])
        validate(i,vanilla[i][1],current[i][1])

def test_prompt_and_record():
    p=ROOT/'games/tbs/text/en.po'; now=entries(p.read_text()); assert 'Choose No' in now['12935'][1];assert 'road' in now['12956'][1] and 'relief stays' in now['12956'][1]
    assert 'Apollo' not in now['13023'][1] and 'great lens' in now['13023'][1]
    for i in ['12935','12956','13023']:validate(i,now[i][1],now[i][1])
    for ctx in ['MsgDarkRiftPre072','MsgDarkRiftPre074']:
        prev=entries(subprocess.check_output(['git','show','18b91703ff:games/tbs/text/en.po'],cwd=ROOT,text=True));assert next(v for v in now.values() if v[0]==ctx)==next(v for v in prev.values() if v[0]==ctx)

def test_altin_corroboration_canon():
    facts=json.loads((ROOT/'docs/ashfall-narrative-canon.json').read_text())['facts']; f=next(f for f in facts if f['id']=='aja-reserve-evidence')
    assert 'FLAG_WEYARD_ALTIN_SUPPLY_FILED' in f['learned']; s=(ROOT/'games/tbs/src/scene/kalay.c').read_text();assert s.count('GameFlag_Set(FLAG_WEYARD_ALTIN_SUPPLY_FILED)')==2 # legacy and shared choice; exact payout behavior tested in test_pass458_kalay_allowance.py
    b=s.split('static void Kalay_OfferReliefTravelAllowance(void) {')[1].split('static void Kalay_TalkAboutAjaRecords')[0]
    assert b.index('!GameFlag_Get(FLAG_WEYARD_ALTIN_SUPPLY_CLEARED)')<b.index('GameFlag_Set(FLAG_WEYARD_ALTIN_SUPPLY_FILED)')
    shared=b.index('GameFlag_Set(FLAG_WEYARD_ALTIN_SUPPLY_FILED)',b.index('Event_AskYesNoWithActorAnimation'))
    assert shared<b.index('if (answer == 0)')<b.index('Party_AdjustCoins(100)')


def test_distinct_voices_without_gate_changes():
    now=entries((ROOT/'games/tbs/text/en.po').read_text())
    assert 'say her name' in now['12916'][1] and 'in her voice' not in now['12916'][1]
    assert 'other traders' in now['13031'][1] and 'another route' in now['13032'][1]
    assert 'Oh, Mia.' in now['13033'][1]
    assert all('face is not proof' not in now[i][1].lower() and 'face proves nothing' not in now[i][1].lower() for i in ('12976','11601','13031','13032'))
    for i in ('12916','13031','13032','13033','12976','11601'):validate(i,now[i][1],now[i][1])

def test_tolbi_coercion_and_reward_voice():
    now=entries((ROOT/'games/tbs/text/en.po').read_text())
    for i in ('11372','11373','11376','11377','11378','11685','12926','13001'):
        validate(i,now[i][1],now[i][1])
    assert 'claims in Kalay' in now['11376'][1] and 'He chose to keep' in now['11376'][1]
    assert 'their children' in now['11377'][1] and 'still your debt' in now['11378'][1]
    assert '{page_break}{actor_name:1} received' in now['12926'][1]
    assert now['13001'][1].startswith('{actor_name:1} received')
    scene=(ROOT/'games/tbs/src/scene/kalay_tolbi_docks.c').read_text().split('static void KalayTolbiDocks_TalkToAja(void) {')[1].split('/// The rooms at the docks')[0]
    assert scene.index('ANIM_SHAKE_HEAD') < scene.index('ANIM_NOD') < scene.index('GameFlag_Set(FLAG_WEYARD_AJA_DOCKS_WITNESSED)')

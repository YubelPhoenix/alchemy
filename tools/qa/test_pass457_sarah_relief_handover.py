"""Exercise the actual courier event helpers, not a parallel flag model."""
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries, validate
import json, re, subprocess


def test_relief_handover_and_receipt_truth_table():
    handover=section('lalivero.c','static void Lalivero_SarahReliefHandover(void) {','static void Lalivero_WomanAfterVenus(void) {')
    receipt=section('kalay.c','static void Kalay_SarahReliefReceipt(void) {','/// In Kalay, across the counter')
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_SARAH_KALAY_NOTICE,FLAG_WEYARD_SARAH_LALIVERO_RELIEF,FLAG_WEYARD_SARAH_RELIEF_CARRIED,FLAG_WEYARD_SARAH_RELIEF_DELIVERED};
enum {MsgWeyardSarahReliefNamesAfterDeparture,MsgWeyardSarahLaliveroNamesAccept,MsgWeyardKalayLaliveroReport};
enum {ACTOR_WOMAN_TRUSTING_FARAN,ACTOR_ITEM_MERCHANT};
static int bits[4],seen[3],msg;
static int GameFlag_Get(int f){return bits[f];}
static void GameFlag_Set(int f){bits[f]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);assert(a==(msg==MsgWeyardKalayLaliveroReport?ACTOR_ITEM_MERCHANT:ACTOR_WOMAN_TRUSTING_FARAN));seen[msg]++;}
'''+handover+receipt+'''
static void reset(int mask){for(int i=0;i<4;i++)bits[i]=(mask>>i)&1;for(int i=0;i<3;i++)seen[i]=0;}
int main(void){
for(int mask=0;mask<16;mask++){
 reset(mask);Kalay_SarahReliefReceipt();int receipt=((mask&7)==7)&&!(mask&8);assert(seen[2]==receipt);assert(bits[3]==(!!(mask&8)||receipt));
 reset(mask);Lalivero_SarahReliefHandover();int handover=((mask&3)==3)&&!(mask&12);assert(seen[0]==handover&&seen[1]==handover);assert(bits[2]==(!!(mask&4)||handover));
}
for(int order=0;order<2;order++){
 reset(1<<order);Lalivero_SarahReliefHandover();Kalay_SarahReliefReceipt();assert(!bits[2]&&!bits[3]);bits[1-order]=1;
 Kalay_SarahReliefReceipt();assert(!bits[3]);Lalivero_SarahReliefHandover();assert(bits[2]&&!bits[3]);Lalivero_SarahReliefHandover();assert(seen[0]==1&&seen[1]==1);
 Kalay_SarahReliefReceipt();Kalay_SarahReliefReceipt();Lalivero_SarahReliefHandover();assert(bits[3]&&seen[2]==1&&seen[0]==1);
}return 0;}
''')


def test_hooks_and_private_text():
    lal=section('lalivero.c','static void Lalivero_WomanAfterVenus(void) {','// The brothers\' request in Kalay')
    assert lal.index('Lalivero_SarahReliefHandover();') > lal.rindex('GameFlag_Set(FLAG_WEYARD_SARAH_LALIVERO_RELIEF);')
    assert lal.count('Lalivero_SarahReliefHandover();')==1
    kal=section('kalay.c','static void Kalay_TalkToItemMerchant(void) {','/// Walking north into one of Kalay')
    assert 'Kalay_SarahReliefReceipt();' in kal and 'MsgWeyardKalayLaliveroReport' not in kal
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text());old=entries(subprocess.check_output(['git','show','40f953e5a5:'+p],cwd=ROOT,text=True));base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True))
    for id in ('11617','11618','11628','11641','03601'):
        assert now[id]!=old[id];validate(id,old[id][1],now[id][1]);assert all(len(page.replace('{end_wait}','').split(r'\n'))<=3 and max(map(len,page.replace('{end_wait}','').split(r'\n')))<=27 for page in now[id][1].split('{page_break}'))
    assert 'private' in now['11628'][1] and 'No names in the street' in now['11618'][1]
    assert old['03601'][1]==base['03601'][1]
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());assert any(x['id']=='03601' for x in ledger['replacements'])
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'#define\s+(\w+)\s+0xb8[23]\b',flags)==['FLAG_WEYARD_SARAH_RELIEF_CARRIED','FLAG_WEYARD_SARAH_RELIEF_DELIVERED']

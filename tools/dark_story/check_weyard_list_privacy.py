#!/usr/bin/env python3
"""Host test of actual availability predicate and static interaction ordering."""
import re,subprocess,tempfile
from pathlib import Path
from check_story_contract import function,scene,ROOT
from check_weyard_altin_supplies import ordered

def verify():
    k=scene('kalay.c');body=function(k,'Kalay_MerchantPrivacyAvailable');names=['FLAG_WEYARD_SARAH_KALAY_NOTICE','FLAG_WEYARD_MIA_DOUBLE_WITNESSED','FLAG_MIA_JOINED_PARTY','FLAG_WEYARD_KALAY_LIST_PRIVACY','MIA']
    code='#include <stdio.h>\nint state;\n#define GameFlag_Get(x) ((state>>(x))&1)\n#define FLAG_IN_PARTY(x) (x)\n'+''.join('#define '+n+' '+str(i)+'\n' for i,n in enumerate(names))+'int gate(void){'+body+'}\nint main(void){for(state=0;state<32;state++)if(!!gate()!=(state==23))return 1;puts("32 host predicate cases passed");return 0;}'
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'gate.c';src.write_text(code);exe=src.with_suffix('');subprocess.run(['cc',str(src),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
    f=function(k,'Kalay_TalkToItemMerchant');ordered(f,'Shop_Run(24, ACTOR_ITEM_MERCHANT)','} else {','MsgWeyardKalayMerchantNoticeRepeat','Kalay_MerchantPrivacyAvailable()','MsgWeyardKalayListMiaWarning','MsgWeyardKalayListMerchant','GameFlag_Set(FLAG_WEYARD_KALAY_LIST_PRIVACY)','MsgWeyardKalayListRepeat','Event_End();')
    assert re.findall(r'GameFlag_Set\((\w+)\)',f)==['FLAG_WEYARD_KALAY_LIST_PRIVACY']
    ordered(k,'ACTOR_ITEM_MERCHANT, IF_FLAG_SET(FLAG_WEYARD_KALAY_LIST_PRIVACY), MSGNO(MsgWeyardKalayListThought)','ACTOR_ITEM_MERCHANT, IF_FLAG_SET(FLAG_WEYARD_SARAH_KALAY_NOTICE), MSGNO(MsgWeyardKalayMerchantNoticeThought)','ACTOR_ITEM_MERCHANT, CONDITION_ALWAYS, MSGNO(MsgKalayPalaceWaterSupply)')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]2[fF]\b',flags,re.M)==['FLAG_WEYARD_KALAY_LIST_PRIVACY']
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('MiaWarning','Merchant','Repeat','Thought'),11601):
        assert len(re.findall(r'msgctxt "MsgWeyardKalayList'+n+r'"\s+msgid "'+str(i)+r'"',po))==1
        assert len(re.findall(r'^msgid "'+str(i)+r'"$',po,re.M))==1
    print('Shop branch, optional witness gate, persistent repeat/Mind Read order, unique IDs verified. No gameplay acceptance.')
if __name__=='__main__':verify()

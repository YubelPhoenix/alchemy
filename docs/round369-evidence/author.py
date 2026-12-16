import json,pathlib,copy
P=pathlib.Path('games/tbs'); D=pathlib.Path('tools/ashfall_devkit/scene/plans'); E=pathlib.Path('docs/round369-evidence'); F='FLAG_KEGARE_EMPYROR_XIAN_MET'; K='ACTOR_WEYARD_KEGARE_FORECAST'; M='ACTOR_WEYARD_EMPYROR_FORECAST'; I='ACTOR_PARTY_LEADER'
msgs={'MsgKegareEmpyrorXianForecast':'A miner in Altin will\ngive you his last medicine.', 'MsgKegareEmpyrorXianQuestion':'His last? Why would he\ngive it to me?', 'MsgKegareEmpyrorXianReply':'He will believe you\nsaved his life.', 'MsgKegareEmpyrorXianIsaac':'Mia saved him? How can\nyou know what he will do?', 'MsgKegareEmpyrorXianKegare':'He could thank me\nfor once.', 'MsgKegareEmpyrorXianIsaacEnd':'If he needs it, leave it.\nYou can choose.', 'MsgKegareEmpyrorXianEnd':'Remember those words\nwhen you reach Altin.', 'MsgKegareEmpyrorAltinRecall':'She knew he would offer\nyou his last medicine.', 'MsgKegareEmpyrorAltinReply':'He offered it to me.\nI did not force him.'}
# do not imply Mia already saved this particular miner: Isaac is asking.
for k,v in msgs.items(): assert max(map(len,v.splitlines()))<=27,(k,v)
p=P/'text/en.po';s=p.read_text();assert 'msgid "13642"' not in s
for i,(k,v) in enumerate(msgs.items(),13642):s+='\nmsgctxt "'+k+'"\nmsgid "'+str(i)+'"\nmsgstr '+json.dumps(v+'{end_wait}')+'\n'
p.write_text(s)
p=P/'include/flags.h';s=p.read_text();assert '0xbcb' not in s;p.write_text(s+'\n// Witnessed the High Empyror predict Kegare’s Altin deception.\n#define '+F+' 0xbcb\n')
for d in ['east','west','north','south']:
 p=json.loads((D/f'round366-ash-kegare-{d}.json').read_text()); p=json.loads(json.dumps(p).replace('ACTOR_WEYARD_ASH_XIAN',M).replace('ACTOR_WEYARD_KEGARE_XIAN',K));p['name']='Xian_KegareEmpyror'+d.capitalize();p['doc']='R369 optional post-relief inquiry; no overlapping orchard actors; prediction paid off in Altin.';p.pop('flag',None)
 mapping={'MsgAshKegareXianQuestion':'MsgKegareEmpyrorXianForecast','MsgAshKegareXianWork':'MsgKegareEmpyrorXianQuestion','MsgAshKegareXianBait':'MsgKegareEmpyrorXianReply','MsgAshKegareXianIsaac':'MsgKegareEmpyrorXianIsaac','MsgAshKegareXianRefusal':'MsgKegareEmpyrorXianKegare','MsgAshKegareXianAsh':'MsgKegareEmpyrorXianEnd','MsgAshKegareXianIsaacEnd':'MsgKegareEmpyrorXianIsaacEnd'}
 for b in p['beats']:
  if 'say' in b:b['msg']=mapping[b['msg']]
 # Keep established clear choreography; Empyror portrait uses existing silhouette.
 (D/f'round369-kegare-empyrror-{d}.json').write_text(json.dumps(p,indent=2)+'\n')

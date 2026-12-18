import json,pathlib
P=pathlib.Path('games/tbs'); D=pathlib.Path('tools/ashfall_devkit/scene/plans'); E=pathlib.Path('docs/round370-evidence')
S='ACTOR_WEYARD_SARAH_ALTIN'; K='ACTOR_WEYARD_KEGARE_ALTIN'; I='ACTOR_PARTY_LEADER'; F='FLAG_SARAH_KEGARE_ALTIN_MET'
msgs={'MsgSarahKegareAltinQuestion':'Wait. Who is injured?\nI can help carry them.', 'MsgSarahKegareAltinEvasion':'They are my friends.\nYou would not know them.', 'MsgSarahKegareAltinIsaac':'Sarah, that is not Mia.\nShe is using her face.', 'MsgSarahKegareAltinOffer':'Then tell me your name.\nWhere are your friends?', 'MsgSarahKegareAltinRefusal':'I did not ask for you.\nLeave me alone.', 'MsgSarahKegareAltinIsaacEnd':'Sarah, stay with him.\nWe will sort this out.', 'MsgSarahKegareAltinSarahEnd':'Sir, what medicine\nwill you need?', 'MsgSarahKegareAltinRecall':'Did he get his\nmedicine back?', 'MsgSarahKegareAltinNotYet':'Not yet. I will go\nback and see him.', 'MsgSarahKegareAltinReplaced':'Yes. We brought\nhim a Vial.', 'MsgSarahKegareAltinRelief':'Good. One less thing\nfor him to worry about.'}
for k,v in msgs.items(): assert max(map(len,v.splitlines()))<=27,(k,v)
p=P/'text/en.po';s=p.read_text();assert 'msgid "13651"' not in s
for i,(k,v) in enumerate(msgs.items(),13651):s+='\nmsgctxt "'+k+'"\nmsgid "'+str(i)+'"\nmsgstr '+json.dumps(v+'{end_wait}')+'\n'
p.write_text(s)
p=P/'include/flags.h';s=p.read_text();assert '0xbcc' not in s;p.write_text(s+'\n// Witnessed Sarah question the false healer during the Altin supplies incident.\n#define '+F+' 0xbcc\n')
# A bounded continuation, using existing Sarah and Kegare anchors. Sarah takes a short step, then returns to her original talk position.
for direction,pos in [('west',[136,296]),('north',[152,280]),('south',[152,312])]:
 beats=[{'camera':[168,328]},{'walk':S,'to':[200,280],'speed':1}]
 for speaker,target,msg,portrait in [(S,K,'Question','right'),(K,S,'Evasion','left'),(I,S,'Isaac','left'),(S,K,'Offer','right'),(K,S,'Refusal','left'),(I,S,'IsaacEnd','left'),(S,'ACTOR_MAN_WATERS_SUBSIDED','SarahEnd','right')]:
  beats.extend([{'face':speaker,'toward':target,'frames':8},{'say':speaker,'msg':'MsgSarahKegareAltin'+msg,'window':'bottom','portrait':portrait}])
 beats.extend([{'walk':S,'to':[200,272],'speed':1},{'face':S,'dir':'SOUTH','frames':0},{'camera':'leader'}])
 # Static shot model uses known world positions and camera-relative sprite envelopes; no claim about moving civilians.
 visible=[S,K,I]; allactors=visible+['ACTOR_MAN_WATERS_SUBSIDED']; bounds={a:[-8,-24,8,2] for a in visible}
 shots={str(i):{'window':'bottom','safe_rect':[-112,-72,112,40],'visible':visible,'occluders':[[-120,40,120,80],[-65,0,-25,40] if b.get('portrait')=='left' else [25,0,65,40]]} for i,b in enumerate(beats) if 'say' in b}
 for i in [1,len(beats)-3]: shots[str(i)]={'window':'none','safe_rect':[-112,-72,112,72],'visible':[S],'occluders':[],'swept':True}
 p={'name':'Altin_SarahKegare'+direction.capitalize(),'doc':'R370 witness-gated extension of the existing medicine incident; Sarah returns to her original anchor; modeled approach '+direction,'actors':allactors,'map':'Field_Map077','beats':beats,'staging':{'positions':{S:[200,272],K:[152,296],I:pos,'ACTOR_MAN_WATERS_SUBSIDED':[176,296]},'clearance_px':10,'speaker_safe_rects':{str(i):[48,240,288,368] for i,b in enumerate(beats) if 'say' in b}},'shots':{'initial_camera':'leader','require_motion':True,'actor_bounds':bounds,'beats':shots}}
 (D/f'round370-sarah-kegare-{direction}.json').write_text(json.dumps(p,indent=2)+'\n')

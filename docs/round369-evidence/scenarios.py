import json,pathlib
P=pathlib.Path('tools/ashfall_devkit/runner/scenarios')
def load(n):return json.loads((P/n).read_text())
def write(n,s):s['name']='R369 '+n;(P/('round369-'+n+'.json')).write_text(json.dumps(s,indent=2)+'\n')
def flag(s,f,v):
 a,b=('flags','clear') if v else ('clear','flags');s['start'][a]=list(dict.fromkeys(s['start'][a]+[f]));s['start'][b]=[i for i in s['start'][b] if i!=f]
for d in ['east','west','north','south']:
 s=load('round366-xian-'+d+'.json');s=json.loads(json.dumps(s).replace('"32"','"34"').replace('"33"','"35"').replace('"talk_actor": 32','"talk_actor": 34').replace('"0xbc8"','"0xbcb"'));flag(s,'0xbc8',1);flag(s,'0xa24',0)
 for st in s['steps']:
  if 'expect' in st and 'actor_xz' in st['expect']:st['expect']['actor_present'].update({'30':False,'31':False,'32':False,'33':False})
 write('xian-'+d,s)
for n,f,v in [('already','0xbcb',1),('no-relief','0xa3f',0),('no-pair','0xa22',0),('no-kegare','0xa21',0),('first-drain','0x8fd',1),('kalay','0x950',1),('ash-active','0xbc8',0),('empyrror-active','0xbc5',0)]:
 s=load('round369-xian-east.json');flag(s,f,v)
 if n=='empyrror-active':flag(s,'0xbc8',0)
 s['steps']=[{'wait':1},{'expect':{'actor_present':{'34':False,'35':False},'flags':{'0xbcb':int(n=='already')}}},{'shot':'absent'}]
 if n=='ash-active':s['steps'][1]['expect']['actor_present'].update({'32':True,'33':True})
 if n=='empyrror-active':s['steps'][1]['expect']['actor_present'].update({'30':True,'31':True})
 write(n,s)
for i in [0,1]:
 s=load('round366-callback-0.json');flag(s,'0xbcb',i)
 for st in s['steps']:
  if 'expect' in st and 'flags' in st['expect']:st['expect']['flags']['0xbcb']=i
  if 'native_save' in st:st['native_save']['flags']+=['0xbcb']
  if 'reload' in st:st['reload']['flags']['0xbcb']=i
 write('callback-'+str(i),s)

import json,pathlib,copy
P=pathlib.Path('tools/ashfall_devkit/runner/scenarios')
def load(n):return json.loads((P/n).read_text())
def write(n,s):s['name']='R370 '+n;(P/('round370-'+n+'.json')).write_text(json.dumps(s,indent=2)+'\n')
def flag(s,f,v):
 a,b=('flags','clear') if v else ('clear','flags');s['start'][a]=list(dict.fromkeys(s['start'][a]+[f]));s['start'][b]=[i for i in s['start'][b] if i!=f]
s=load('round369-callback-0.json');flag(s,'0xbcc',0);s['steps'][0]['expect']['actor_xz']['28']=[200,272];s['steps'][0]['expect']['flags']['0xbcc']=0
s['steps'][6]['max']=50;s['steps'][8]['expect']['flags']['0xbcc']=1;s['steps'][8]['expect']['actor_present']={'28':True};s['steps'] += [{'native_save':{'flags':['0xbcc','0xa24','0xbc1','0xa30']}},{'reload':{'scene':'SceneId_Altin','flags':{'0xbcc':1,'0xa24':1,'0xbc1':0,'0xa30':0}}},{'expect':{'actor_present':{'28':True,'27':False}}},{'shot':'continue'}];write('contact-west',s)
for n,f,v in [('no-vault','0xcf9',0),('sarah-met','0xbc1',1),('kalay-reached','0x87a',1),('already','0xbcc',1)]:
 s=load('round369-callback-0.json');flag(s,'0xbcc',0);flag(s,f,v)
 s['steps'][8]['expect']['flags']['0xbcc']=int(n=='already');write(n,s)
for n,seen,replaced in [('recall-no',0,0),('recall-unreplaced',1,0),('recall-replaced',1,1)]:
 s=load('round359-altin.json');flag(s,'0xbcc',seen);flag(s,'0xa30',replaced);flag(s,'0xa24',1);s['steps'][6]['max']=32;s['steps'][8]['expect']['flags']['0xbcc']=seen; s['steps'][8]['expect']['flags']['0xa30']=replaced;write(n,s)

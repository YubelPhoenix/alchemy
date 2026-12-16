import sys,struct,json
from pathlib import Path
ROOT=Path('/mnt/data/ashfall-r563');sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
out=Path('/mnt/data/r570-native'); route=json.load(open('/mnt/data/r569-native/report.json')); host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'; sb=0x02000240
report={}
for label,rom in [('before',Path('/mnt/data/r569-native/session/qa.gba')),('after',ROOT/'out/tbs-en/tbs-en.gba')]:
 with HeadlessSession(rom,out/label,host=host) as s:
  pos=0; samples={}
  for frame,name in [(6715,'battle'),(route['frames'],'bedroom')]:
   pos=s.replay_until(route['timeline'],frame,pos)
   def unit(u):
    addr=sb+0x2c0+0x14c*u
    return {'level':s.gdb().read(addr+15,1)[0], 'inventory':list(struct.unpack('<15H',s.gdb().read(addr+0xd8,30)))}
   samples[name]={'scene':list(struct.unpack('<Hh',s.gdb().read(sb+448,4))), 'jenna':unit(5),'isaac':unit(0)}
   s.shot(out/(label+'-'+name+'.png'))
   if label == 'after' and name == 'battle':
    for i in range(6720, 6880, 8):
     pos=s.replay_until(route['timeline'],i,pos)
     s.shot(out/f'attack-{i}.png')
  report[label]=samples
  print(label,samples,flush=True)
assert report['after']['battle']['jenna']['inventory'].count(0x211)==1,report
assert report['after']['bedroom']['scene'][0]==8,report
for u in ('jenna','isaac'): assert report['before']['bedroom'][u]==report['after']['bedroom'][u],report
(out/'report.json').write_text(json.dumps(report,indent=2))

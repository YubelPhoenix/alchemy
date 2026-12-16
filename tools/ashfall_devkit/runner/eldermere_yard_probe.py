"""R480 seeded local native diagnostic: observe existing farmer's actual wander.
Read-only actor coordinates and native mGBA frames. No live writes or save edits.
"""
import argparse,json,struct,math
from pathlib import Path
from ashfall_runner import Run
from PIL import Image

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc={'name':'R480 Eldermere native farmer wandering','start':{'mode':'diagnostic','scene':'SceneId_NorthroadEldermere','entrance':1,'xz':[568,264],'flags':['0x96f','0x89f'],'coins':200},'steps':[]}
 r=Run(sc,a.rom,a.elf,'.',a.out,a.base,'headless');r.s=None;rows=[];frames=[];rep=r.rep;rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def actor(id):
  address=ptr(ptr(r.sym['gFieldWork'])+0x14+4*id);assert 0x02000000<=address<0x02040000-0x70
  b=r.g.read(address,0x70);x,y,z=struct.unpack_from('<iii',b,8);sprite=struct.unpack_from('<I',b,0x50)[0];entry=ptr(sprite+0x28);data=r.g.read(entry,0x18)
  return dict(x=x/65536,z=z/65536,y=y/65536,facing=struct.unpack_from('<H',b,6)[0],collision=b[0x59],sprite=struct.unpack_from('<H',data)[0],frame=data[0x16],animation=r.g.read(sprite+0x24,1)[0])
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(30)
  for i in range(601):
   if i:r.s.run(1)
   st=r.snap();npc=actor(8);leader=actor(0);rows.append(dict(frame=r.s.frames,scene=st['scene'],npc=npc,leader=leader))
   if i%6==0:
    shot=r.shot('wander-%03d'%i);frames.append(Image.open(a.out/shot).convert('RGB'))
  npcs=[q['npc'] for q in rows];home=(536,248)
  rep.update(samples=len(rows),native_frames=rows[-1]['frame']-rows[0]['frame'],x_range=[min(b['x'] for b in npcs),max(b['x'] for b in npcs)],z_range=[min(b['z'] for b in npcs),max(b['z'] for b in npcs)],max_home_distance=max(math.hypot(b['x']-home[0],b['z']-home[1]) for b in npcs),sprite_ids=sorted({b['sprite'] for b in npcs}),animations=sorted({b['animation'] for b in npcs}),frame_ids=sorted({b['frame'] for b in npcs}),distinct_positions=len({(b['x'],b['z']) for b in npcs}))
  assert all(q['scene']==r.scene_id(sc['start']['scene']) for q in rows)
  assert all(526<=b['x']<=546 and 238<=b['z']<=258 for b in npcs),rep
  assert rep['distinct_positions']>4 and len(rep['frame_ids'])>1,rep
  rep['ok']=True
 except Exception as e:
  import traceback;traceback.print_exc();rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  (a.out/'trace.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
  if frames:frames[0].save(a.out/'wander.gif',save_all=True,append_images=frames[1:],duration=100,loop=0)
  rep['status']='passed' if rep['ok'] else 'failed';r.write_report()
 print(json.dumps({k:v for k,v in rep.items() if k not in ('evidence','start','steps','boot_inputs','diagnostic_build_stamp')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())

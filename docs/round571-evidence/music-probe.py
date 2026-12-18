"""Read-only sequencer probe on the previously recorded fresh-cartridge ordinary-input route."""
import sys,struct,json,hashlib,re
from pathlib import Path
ROOT=Path('/mnt/data/ashfall-r563');sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
out=Path('/mnt/data/r571-final-music'); route=json.load(open('/mnt/data/r569-native/report.json')); host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'; sb=0x02000240
rom=ROOT/'out/tbs-en/tbs-en.gba'; syms={m[2]:int(m[1],16) for m in re.finditer(r'^\s+(0x[0-9a-f]+)\s+(\w+)\s*$', (ROOT/'out/tbs-en/tbs-en.map').read_text(),re.M)}
keys=['gCurrentBgm','gMPlayInfo_BGM','gMPlayTrack_BGM','mus_another_vale_doom','AnotherVale_DoomVoices','sound_019','gSongTable','gSoundInfo']; syms={k:syms[k] for k in keys};print(syms,flush=True)
data=rom.read_bytes();u32=lambda b,o=0:struct.unpack_from('<I',b,o)[0];u16=lambda b,o=0:struct.unpack_from('<H',b,o)[0];hdr=syms['mus_another_vale_doom']; assert data[hdr-0x08000000]==8; assert u32(data,hdr-0x08000000+4)==syms['AnotherVale_DoomVoices'];assert u32(data,syms['gSongTable']-0x08000000+56*8)==hdr
result={'rom_sha256':hashlib.sha256(data).hexdigest(),'symbols':syms,'input_route':'R569 fresh-cartridge ordinary-input replay','samples':[]}
with HeadlessSession(rom,out/'session',host=host) as s:
 pos=0; last=None
 for f in sorted(set(range(0,route['frames']+1,60))|set(range(6400,9050,8))|{route['frames']}):
  pos=s.replay_until(route['timeline'],f,pos);g=s.gdb(); bgm=g.read(syms['gCurrentBgm'],1)[0];p=g.read(syms['gMPlayInfo_BGM'],64); header,status,ticks=u32(p),u32(p,4),u32(p,12); scene=list(struct.unpack('<Hh',g.read(sb+448,4)))
  row={'frame':f,'scene':scene,'bgm':bgm,'header':header,'active_mask':status&0xffff,'ticks':ticks}
  if header==hdr:
   t=g.read(syms['gMPlayTrack_BGM'],80*8);row['tracks']=[{'flags':t[i*80],'volume':t[i*80+18],'note_pointer':u32(t,i*80+32),'cursor':u32(t,i*80+64)} for i in range(8)]
   row['voice_bank']=u32(p,48)
   buf=g.read(syms['gSoundInfo']+0x350,0xc60); row['native_pcm_nonzero']=sum(v!=0 for v in buf)
  ptr=u32(g.read(0x03001e74,4));
  if 0x02000000<=ptr<=0x02040000-0x548:
   b=g.read(ptr,0x548)
   if u32(b)==428:row['round_flags']=b[0x47];row['spoils']=list(struct.unpack_from('<iii',b,0x530))
  state=(bgm,header,'round_flags' in row)
  if state!=last:
   print({k:v for k,v in row.items() if k!='tracks'},flush=True);last=state
   s.shot(out/f'change-{f}.png')
  result['samples'].append(row)
 for _ in range(30):
  if scene[0]==8:break
  s.press('A',.5,.12);scene=list(struct.unpack('<Hh',s.gdb().read(sb+448,4)))
 result['final_scene']=scene;result['final_frame']=s.frames;result['timeline']=s.timeline;s.shot(out/'bedroom.png');print('final',scene,s.frames,flush=True)
 (out/'report.json').write_text(json.dumps(result,indent=2))
 song=[r for r in result['samples'] if r['header']==hdr and r['active_mask']==255 and r['bgm']==56]; assert song and len(song)>30;assert len({r['ticks'] for r in song})>30; assert all(r['voice_bank']==syms['AnotherVale_DoomVoices'] for r in song); assert all(any(r['tracks'][i]['note_pointer'] for r in song) for i in range(8)); assert all(len({r['tracks'][i]['cursor'] for r in song})>10 for i in range(8)); silence=[r for r in result['samples'] if r.get('round_flags',0)&128 and r['bgm']==19 and r['header']==syms['sound_019'] and r['active_mask']==0]; assert silence, 'No immediate native stop after Meteor'; assert scene[0]==8;assert max(r['native_pcm_nonzero'] for r in song)>0; result['summary']={'active_eight_track_samples':len(song),'first_song_frame':song[0]['frame'],'last_song_frame':song[-1]['frame'],'first_post_meteor_silence_frame':silence[0]['frame'],'last_scene':scene,'all_eight_note_pointers_nonzero':True,'all_eight_cursors_advance':True,'native_mixed_pcm_nonzero_max':max(r['native_pcm_nonzero'] for r in song),'zero_spoils':all(r.get('spoils',[0,0,0])==[0,0,0] for r in result['samples'])}; print(result['summary'],flush=True)
(out/'report.json').write_text(json.dumps(result,indent=2))

#!/usr/bin/env python3
"""Seeded ordinary grassland timing/ownership probe. Default runs are read-only;
explicit formation-25 setup is a separate, one-write diagnostic control.
"""
import argparse,hashlib,json,struct
from collections import Counter
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader, fight, UNIT_SIZE, SAVE_UNITS
from lighting_clock_trace import phase,elapsed,TAG
from atmosphere.profile import phase_grade
import save_patch as sp

def digest(b):return hashlib.sha256(b).hexdigest()
def miss_diagnostics(rows, disabled=False):
 """Describe observed boundaries; never infer causal attribution from snapshots."""
 findings=[]
 for i,(before,after) in enumerate(zip(rows,rows[1:]),1):
  if after['engine']-before['engine']==1:continue
  eligible=(not disabled and before['resource']!=0 and not before['busy']
            and before['brightness']==65536 and after['phase']%8==0
            and after['clock_grade']!=before['grade'])
  findings.append(dict(offset=i,engine_delta=after['engine']-before['engine'],
      clock_delta=elapsed(before['phase'],after['phase']),
      vblank_delta=(after['vblank']-before['vblank']) if 'vblank' in before and 'vblank' in after else None,
      refresh_due_at_observed_boundary=eligible,grade_changed=before['grade']!=after['grade'],
      palette_changed=before['bg']!=after['bg'],before=before,after=after))
 return findings

def active_diagnostics(rows):
    """Summarize sampled ownership and frame counters without inferring causality."""
    if not rows:
        return {'samples': 0}
    first, last = rows[0], rows[-1]
    eligible = [row for row in rows if row['resource'] and not row['busy']
                and row['brightness'] == 65536 and row['source_matches_hardware']]
    return {
        'samples': len(rows),
        'emulated_frames': last['frame'] - first['frame'],
        'engine_frames': last['engine'] - first['engine'],
        'clock_ticks': elapsed(first['phase'], last['phase']),
        'max_sample_gap': max((b['frame'] - a['frame'] for a, b in zip(rows, rows[1:])), default=0),
        'hardware_mismatch_samples': sum(not row['source_matches_hardware'] for row in rows),
        'full_brightness_mismatch_samples': sum(row['brightness'] == 65536 and not row['source_matches_hardware'] for row in rows),
        'max_grade_delta': max(abs(row['grade'] - row['clock_grade']) for row in rows),
        'max_eligible_grade_delta': max((abs(row['grade'] - row['clock_grade']) for row in eligible), default=None),
        'final_grade_delta': abs(last['grade'] - last['clock_grade']),
        **({'ambient_result_samples': dict(Counter(row['ambient_result'] for row in rows if 'ambient_result' in row))} if any('ambient_result' in row for row in rows) else {}),
    }

def timing_diagnostics(rows):
    """Engine progress relative to native emulated frames and VBlanks."""
    if not rows:
        return {'samples': 0}
    first, last = rows[0], rows[-1]
    frames = last['frame'] - first['frame']
    engine = last['engine'] - first['engine']
    return {
        'samples': len(rows),
        'emulated_frames': frames,
        'engine_frames': engine,
        'missed_engine_frames': frames - engine,
        'vblank_delta': last['vblank'] - first['vblank'],
        'max_sample_gap': max((b['frame'] - a['frame']
                               for a, b in zip(rows, rows[1:])), default=0),
    }


# Native Task layout: 20 eight-byte entries, priority high byte selects pass.
TASK_COUNT = 20
TASK_ENTRY = struct.Struct('<IHBB')
UNIT_ID_OFFSET = 0x128


def task_roster(raw, names):
    """Decode the observed callback table, not a per-callback timing claim."""
    if len(raw) != TASK_COUNT * TASK_ENTRY.size:
        raise ValueError('incomplete native task table')
    return [dict(callback=hex(callback), name=names.get(callback & ~1, 'unknown'),
                 priority=hex(priority), flags=flags)
            for callback, priority, flags, _ in TASK_ENTRY.iter_unpack(raw) if callback]


def workload_fingerprint(reader):
    """Bind a comparison to actual live units, not only formation number."""
    snap = reader.snapshot()
    if not snap.get('active'):
        raise ValueError('no live battle')
    party_base = reader.sym['gSaveBlock'] + SAVE_UNITS
    enemy_base = reader._ptr('gEnemyUnits')
    for key, base in (('party', party_base), ('enemies', enemy_base)):
        for unit in snap[key]:
            raw = reader.g.read(base + unit['unit'] * UNIT_SIZE, UNIT_SIZE)
            unit.update(id=raw[UNIT_ID_OFFSET], level=raw[0xf],
                        stats=list(struct.unpack_from('<HHHBB', raw, 0x3c)),
                        battle_stats_sha256=digest(raw[0x34:0x120]))
    return snap


def main():
 p=argparse.ArgumentParser()
 for name in ('rom', 'elf', 'base', 'out'):
  p.add_argument('--'+name, required=True, type=Path)
 p.add_argument('--case', choices=['dusk', 'dawn', 'night'], required=True)
 p.add_argument('--active', action='store_true')
 p.add_argument('--expected-party', type=int, choices=range(1,5), default=4,
     help='Expected live party size for the supplied diagnostic save')
 p.add_argument('--disabled-control', action='store_true',
     help='Historical R419 default-off ROM, timing control only; never qualifies as lighting acceptance')
 p.add_argument('--settle', type=int, default=0, choices=(0,120),
     help='Separate post-introduction held interval; retain immediate-intro results')
 p.add_argument('--phase-offset', type=int, choices=range(-7,8), default=0,
     help='Shift only diagnostic seed clock within a phase; no live writes')
 p.add_argument('--prepared-trace', action='store_true',
     help='Read R510 battle-local palette preparation diagnostics')
 p.add_argument('--vanilla-control', action='store_true',
     help='Timing-only control: require exact original English ROM SHA-1')
 p.add_argument('--setup-formation', type=int, choices=(25,), metavar='ID',
     help='Explicit one-time pre-battle diagnostic injection; never natural or read-only evidence')
 p.add_argument('--task-trace', action='store_true', help='Read task roster at each sample; no per-task elapsed-time attribution')
 p.add_argument('--xz', type=int, nargs=2, metavar=('X', 'Z'),
     help='Optional shared world-map fixture position')
 a=p.parse_args()
 if a.vanilla_control:
  if hashlib.sha1(a.rom.read_bytes()).hexdigest() != '5c4695205413df7db52b9a184815a07783999971':
   p.error('vanilla control requires checksum-identical original English ROM')
  if a.disabled_control or a.prepared_trace:
   p.error('vanilla control cannot read Ashfall-specific lighting state')
 a.out.mkdir(parents=True,exist_ok=False)
 initial={'dusk':71200,'dawn':3000,'night':90000}[a.case]+a.phase_offset
 sav=sp.Sav(a.base.read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF;struct.pack_into('<I',b,sb+8,TAG|initial);b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,255,255,255,255]);sav.store(0,b);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc=json.loads((Path(__file__).resolve().parent/'scenarios/pass457/blackmere-first-visit-theft.json').read_text());sc['name']='r422-battle-'+a.case;sc['steps']=[];
 if a.xz is not None:
  sc['start']['xz']=a.xz
 sc['start']['flags'] += ['0x3','0x873'];sc['start']['clear'] += ['0x160','0x161','0x162','0x163','0x15f'];r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['seed_phase']=initial;rep['base_save_sha256']=digest(a.base.read_bytes());rep['probe_sha256']=digest(Path(__file__).read_bytes());rep['phase_offset']=a.phase_offset;rep['disabled_control']=a.disabled_control;rep['vanilla_control']=a.vanilla_control;assert not (a.disabled_control and a.active), 'control is timing-only'
 try:
  r.make_save();r.start_session(r.save);r.boot();reader=BattleReader(r.g,r.sym)
  for i in range(120):
   if reader.scene()==510:break
   assert reader.scene()==r.scene_id('SceneId_WorldMap'),r.snap()
   r.s.press('DOWN' if i%2==0 else 'UP',hold=.45,wait=.10)
  assert reader.scene()==510,'no ordinary encounter'
  if a.setup_formation is not None:
   # SceneManager has queued SEQUENCE_BATTLE and its field transition is
   # still running. Change the pending entrance before Battle_Run reads it.
   # No writes are made during the measured battle itself.
   if reader.snapshot().get('active'):
    raise ValueError('setup must precede live battle creation')
   addr=r.sym['gSaveBlock']+0x1c2  # SaveBlock.entrance, native static assert
   original=int.from_bytes(r.g.read(addr,2),'little')
   r.g.write(addr,struct.pack('<H',a.setup_formation),allow=True)
   rep['diagnostic_formation_setup']={'original':original,'requested':a.setup_formation,'frame':r.s.frames,'writes':1}
   rep['evidence']['reads']='One explicit pending-formation setup write before battle creation; subsequent read-only bus sampling and controller input. Not natural or unmodified progression.'
  names={addr & ~1:name for name,addr in r.sym.items() if 0x08000000<=addr<0x0a000000 or 0x02000000<=addr<0x02040000}
  def n(addr,size=4):return int.from_bytes(r.g.read(addr,size),'little')
  def sample():
   g=r.g
   sb=r.sym['gSaveBlock']
   w=n(r.sym['gBattleWork'])
   v=n(r.sym['gBattleBackgroundWork'])
   assert 0x02000000<=w<=0x02040000-0x82c and 0x02000000<=v<=0x02040000-32
   view=struct.unpack('<8i',g.read(v,32))
   raw=g.read(0x05000000,1024)
   source=g.read(w+0x544,256)
   row=dict(engine=n(r.sym['gPlayTimeFrames']), vblank=n(r.sym['gVBlankCount']),
       lag=n(r.sym['gLagFrameCount'],2), lag_shown=n(r.sym['gLagFramesShown'],2),
       render_pending=n(r.sym['gFrameRenderPending'],1), tasks_running=n(r.sym['gTasksRunning'],1),
       target_yaw=view[0], camera_frames=view[1], mode=view[2], frame=r.s.frames,
       formation=n(w), backdrop=n(w+0x648,2), brightness=n(w+0x644), busy=view[4],
       type=n(sb+0x22b,1), return_scene=n(sb+0x1c8,2),
       source_matches_hardware=source==raw[192:448], bg=digest(raw[192:448]),
       other_bg=digest(raw[:192]+raw[448:512]), obj=digest(raw[512:]))
   if a.task_trace:
    row['tasks'] = task_roster(g.read(r.sym['gTasks'], TASK_COUNT * TASK_ENTRY.size), names)
   if not a.vanilla_control:
    # Vanilla's corresponding words are unused, not lighting state.
    ph=phase(n(sb+8))
    row.update(phase=ph, resource=view[6], grade=view[7], clock_grade=phase_grade(ph))
   if a.prepared_trace and row['resource']:
    # Original 32-byte view followed by two 128-entry u16 palette buffers.
    slot, cursor, pending, result = struct.unpack('<4I',g.read(v+32+512,16))
    assert slot in (0,1) and cursor in (0,32,64,96,128) and pending<=256 and result<6
    row.update(ambient_slot=slot,ambient_cursor=cursor,ambient_pending_grade=pending,
        ambient_result=('committed','source_owned','hardware_owned','not_ready','busy','stale')[result])
   return row
  for i in range(360):
   r.s.run(1)
   try:
    row=sample()
    if row['backdrop']==r.scene_id('ResourceId_GrasslandBackdrop') and row['brightness']==65536 and not row['busy'] and row['source_matches_hardware'] and reader.snapshot().get('active') and (a.vanilla_control or a.disabled_control or (row['resource']==r.scene_id('ResourceId_GrasslandBackdrop') and abs(row['grade']-row['clock_grade'])<=1)):break
   except AssertionError:pass
  else:raise AssertionError('grassland did not settle')
  rep['settle_frames']=a.settle;rep['pre_settle']=sample();r.s.run(a.settle) if a.settle else None;r.shot('held-before');rep['party']=reader.snapshot();rep['workload']=workload_fingerprint(reader);assert a.setup_formation is None or rep['workload']['formation']==a.setup_formation, 'pre-battle setup missed entrance boundary';assert len(rep['party']['party'])==a.expected_party,rep['party']
  for i in range(601):
   row=sample();rows.append(row)
   if i<600:r.s.run(1)
  r.shot('held-after');a0,a1=rows[0],rows[-1]
  rep['workload_after_hold'] = workload_fingerprint(reader)
  if a.task_trace:
   rep['task_miss_boundaries'] = [{'offset':i,'before':before,'after':after} for i,(before,after) in enumerate(zip(rows,rows[1:]),1) if after['engine']-before['engine']!=1]
   rep['task_trace_scope']='Read-only frame-boundary roster; not callback duration or attribution'
  rep['held_timing']=timing_diagnostics(rows)
  if not a.vanilla_control:
   rep.update(engine_frames=a1['engine']-a0['engine'],clock_ticks=elapsed(a0['phase'],a1['phase']),misses=sum(y['engine']-x['engine']!=1 for x,y in zip(rows,rows[1:])),palette_matches=sum(x['source_matches_hardware'] for x in rows),grade_matches=sum(abs(x['grade']-x['clock_grade'])<=1 for x in rows),environment_hashes=len({x['bg'] for x in rows}),other_bg_hashes=len({x['other_bg'] for x in rows}),obj_hashes=len({x['obj'] for x in rows}))
   rep['miss_diagnostics']=miss_diagnostics(rows,a.disabled_control);rep['miss_offsets']=[x['offset'] for x in rep['miss_diagnostics']];rep['control_ok']=a.disabled_control and rep['clock_ticks']==0 and rep['palette_matches']==601 and rep['environment_hashes']==rep['other_bg_hashes']==rep['obj_hashes']==1 and all(x['type']==0 and x['return_scene']==r.scene_id('SceneId_WorldMap') and x['backdrop']==r.scene_id('ResourceId_GrasslandBackdrop') and x['brightness']==65536 and not x['busy'] for x in rows)
   rep['held_ok']=not a.disabled_control and rep['engine_frames']==rep['clock_ticks']==600 and rep['misses']==0 and rep['palette_matches']==rep['grade_matches']==601 and rep['other_bg_hashes']==rep['obj_hashes']==1 and (rep['environment_hashes']>1 if a.case!='night' else rep['environment_hashes']==1) and all(x['type']==0 and x['return_scene']==r.scene_id('SceneId_WorldMap') and x['resource']==r.scene_id('ResourceId_GrasslandBackdrop') and x['brightness']==65536 and not x['busy'] for x in rows)
  if a.active:
   # Ordinary controller commands; record actual chosen commands, not merely requested ones.
   active_rows = [sample()]
   rep['active_start_frame'] = active_rows[0]['frame']
   skipped_samples = []
   original_run = r.s.run
   def traced_run(frames):
    # Sample ordinary controller input at most eight frames apart. No live writes.
    while frames > 0:
     count = min(frames, 8)
     original_run(count)
     frames -= count
     if reader.scene() == 510:
      try:
       active_rows.append(sample())
      except AssertionError:
       skipped_samples.append(r.s.frames)  # Work blocks can disappear at teardown.
    return r.s.frames
   r.s.run = traced_run
   try:
    report = fight(r.s, reader, a.out, max_seconds=60, plan=['psy:0','attack','psy:0','psy:0'])
   finally:
    r.s.run = original_run
    (a.out/'active-samples.json').write_text(json.dumps(active_rows,indent=2))
   rep['active_timing'] = timing_diagnostics(active_rows)
   rep['active_diagnostics'] = (timing_diagnostics(active_rows) if a.vanilla_control
                                else active_diagnostics(active_rows))
   rep['active_diagnostics']['skipped_samples'] = skipped_samples
   rep['combat']=report
   rep['active_ok']=report['ending']=='victory' and report.get('return_scene')==r.scene_id('SceneId_WorldMap') and any(c.get('actual','').startswith('psy:') for c in report.get('commands',[]) if isinstance(c.get('actual'),str));r.shot('active-final')
  if a.vanilla_control:
   # Completion of a measurement, not passing a gameplay or timing gate.
   rep['control_measurement_complete'] = (len(rows)==601 and (not a.active or len(active_rows)>1))
   rep['ok'] = rep['control_measurement_complete']
  else:
   rep['ok'] = a.setup_formation is None and (rep['control_ok'] if a.disabled_control else rep['held_ok']) and (not a.active or rep.get('active_ok',False))
 except Exception as e:
  import traceback
  rep['error']=repr(e);rep['traceback']=traceback.format_exc()
 finally:
  if r.s:
   rep['controller_timeline']=r.s.timeline
   r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';r.write_report();(a.out/'samples.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps({k:rep.get(k) for k in ('status','error','held_ok','engine_frames','clock_ticks','misses','palette_matches','grade_matches','environment_hashes','other_bg_hashes','obj_hashes','active_ok','control_ok','miss_offsets')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())

import sys,json,collections,traceback
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
ROOT=Path('/mnt/data/ashfall-recovery/ashfall'); OUT=ROOT.parent/'round484/town-audit'
sys.path.insert(0,str(ROOT/'tools/qa/collision'))
import ashcol,core
GROUPS={'Alderwatch':(196,list(range(196,204))), 'Northern Waystation':(210,list(range(210,214))), 'Blackmere':(216,[216,217,218,222,223,224]), 'Mournhollow':(225,[225,226,227,228,229,247]), 'Forsaken Parish':(230,[230,231,234,235,238,239]), 'Veilrest':(232,[232,233,240,241,242,243]), 'Port Veylan':(244,[244,245,246,248,249,250]), 'Nythera':(265,list(range(260,270))), 'Eldermere':(273,list(range(273,280))), 'Caer Vareth':(280,list(range(280,290)))}
def audit_one(arg):
 name,ext,row,folder,scenes=arg
 try:
  sys.path.insert(0,str(ROOT/'tools/qa/map_graphics')); import viewer
  P=viewer.Project(str(ROOT));m=core.Map(ROOT,P.rows[row][0]); assert m.row==row
  edges={(x,z) for z in range(m.gz0,m.gz1) for x in range(m.gx0,m.gx1) if x in (m.gx0,m.gx1-1) or z in (m.gz0,m.gz1-1)}
  kinds=collections.Counter(m.kind(m.cell(x,z)) for x,z in edges)
  nonblocked=[{'cell':[x,z],'kind':m.kind(m.cell(x,z)),'behavior':m.cell(x,z)['behavior']} for x,z in sorted(edges) if m.kind(m.cell(x,z))!='blocked']
  findings,miss=ashcol.audit(m)
  result=dict(town=name,row=row,map=folder,label=m.label,scenes=scenes,exterior=ext==row,bounds=[m.gx0,m.gz0,m.gx1,m.gz1],edge_count=len(edges),edge_kinds=dict(kinds),edge_nonblocked=nonblocked,findings=findings,missed_known=miss,classes=dict(collections.Counter(f['cls'] for f in findings)),status='static-only')
  if ext==row:
   m.artwork().save(OUT/f'{row}-source.png');core.overlay(m,.35,1,True,None,{(f['gx'],f['gz']):(255,140,0) if f['cls']=='probable' else (255,255,0) for f in findings}).save(OUT/f'{row}-collision.png')
  (OUT/f'{row}.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k not in ('findings','missed_known','edge_nonblocked')}
 except BaseException as e:
  return dict(town=name,row=row,map=folder,status='error',error=str(e),traceback=traceback.format_exc())
if __name__=='__main__':
 source={m['row']:m for m in json.load(open(OUT.parent/'sources.json'))['maps']}
 mode=sys.argv[1]; args=[(name,ext,r,source[r]['map'],source[r].get('scenes',[])) for name,(ext,rows) in GROUPS.items() for r in rows if (r==ext)==(mode=='exteriors')]
 with ProcessPoolExecutor(max_workers=4) as p:
  results=[]
  for result in p.map(audit_one,args):
   results.append(result);print(result,flush=True)
 (OUT/f'{mode}.json').write_text(json.dumps(results,indent=2)+'\n')

import json,sys,hashlib
from pathlib import Path
root=Path('/tmp/ashfall');shadow=Path('/tmp/r324-native/shadow');out=Path('/mnt/data/round324');
sys.path.insert(0,str(root/'tools/ashfall_devkit/scene'));import eventforge as ef
A='ACTOR_PARTY_LEADER';B='SDK_PROBE_WATCH';C='SDK_PROBE_CLERK';D='SDK_PROBE_RELIEF'
def walk(a,x,z,s=1):return {'walk':a,'to':[x,z],'speed':s}
def parallel(x,z):return {'together':[walk(B,x,z,1),walk(C,x+48,z,2)]}
def say(a,msg):return {'say':a,'msg':msg,'window':'bottom'}
def shot(window='none',swept=False):return dict(window=window,visible=[A,B,C],safe_rect=[-112,-88,112,64],occluders=([[ -120,42,120,80]] if window=='bottom' else []),**({'swept':True} if swept else {}))
# Fixed camera target is authored; the native footage must establish real screen projection.
ev=dict(name='SdkProbe_ClerkScene',doc='Detached R324 advanced Eventforge choreography; no production scene.',map='Field_FabDfFurnishedReviewF1',actors=[A,B,C,D],staging=dict(positions={A:[232,520],B:[168,520],C:[216,520],D:[168,568]},clearance_px=12,speaker_safe_rects={k:[136,464,248,536] for k in ['4','4.yes.1','4.no.0']}),shots=dict(require_motion=True,initial_camera='leader',actor_bounds={a:[-8,-24,8,0] for a in [A,B,C,D]},beats={'1':shot(swept=True),'3':shot(swept=True),'4':shot('bottom'),'4.yes.0':shot(swept=True),'4.yes.1':shot('bottom'),'4.yes.2':shot(swept=True),'4.no.0':shot('bottom'),'5':shot(swept=True)}),beats=[{'wait':8},walk(A,232,504),{'camera':[192,544]},parallel(152,520),{'ask':C,'msg':'MsgSdkProbePatrolOffer','window':'bottom','portrait':'right','yes':[parallel(152,488),say(B,'MsgSdkProbePatrolAccepted'),parallel(152,520)],'no':[say(B,'MsgSdkProbePatrolDeclined')]},parallel(168,520),{'camera':'leader'},{'wait':12}])
ev['shots']['beats']['4']['occluders']=[[-120,5,120,60],[24,-35,64,5],[-40,-100,56,-69]]
# check with actual shadow vocabulary/messages/collision. All production files untouched.
ef.ROOT=shadow;ef.TBS=shadow/'games/tbs';sys.path.insert(0,str(root/'tools/qa/collision'));w=ef.map_walkable(ev['map']);p=ef.check(ev,walkable=w)
(out/'Event.json').write_text(json.dumps(ev,indent=2)+'\n');(out/'Shot-Review.json').write_text(json.dumps(ef.review_shots(ev),indent=2)+'\n');(out/'Staging-Review.json').write_text(json.dumps(ef.review_staging(ev,w),indent=2)+'\n')
print('problems',p);assert not p
import copy
bad=copy.deepcopy(ev);bad['shots']['beats']['4.yes.0']['occluders']=[[-50,-29,-30,-24]]
p=ef.check(bad,walkable=w);assert any('occluder' in a for a in p),p
(out/'Negative-Shot-Review.json').write_text(json.dumps(dict(problems=p,review=ef.review_shots(bad)),indent=2)+'\n')
c=ef.to_c(ev);(out/'Generated-Event.c').write_text(c+'\n');print(c)
# exact one detached handler replacement and necessary overlay imports only.
g=shadow/'games/tbs/src/scene/gaol.c';s=g.read_text();start=s.index('/// Detached diagnostic choreography only, using an existing message.');end=s.index('static const struct ActorTemplate sdkProbeActors[]=',start)
assert s[start:end].count('static void SdkProbe_ClerkScene(void)')==1
v=s[:start]+'#define SDK_PROBE_WATCH 9\n#define SDK_PROBE_RELIEF 8\n'+c+'\n'+s[end:];g.write_text(v)
imp=shadow/'games/tbs/src/scene/import/gaol.s';old=imp.read_text();names=['Event_WaitFrames','Actor_ResetAndSetPositionInMode2','Actor_WaitForMoveById','FieldMessage_ShowAtActor'];marker='\t.include "games/tbs/src/system/overlay.inc"';assert old.count(marker)==1
assert not any(f'.set import.{n},' in old for n in names)
for n in names:assert f'import {n},' in (shadow/'games/tbs/src/system/overlay.inc').read_text()
imp.write_text(old.replace(marker,''.join(f'\t.set import.{n}, 1\n' for n in names)+marker))

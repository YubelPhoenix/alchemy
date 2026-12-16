"""Round 312 diagnostic gameplay staging, never production installation.
Requires the exact R311 external shadow. Uses real Quest Factory and Eventforge.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from detached_scene_benchmark import one, ROOT

GAOL='games/tbs/src/scene/gaol.c'
BOOT='games/tbs/src/overworld/overworld/sequence_manager.c'
IMP='games/tbs/src/scene/import/gaol.s'
LINK='games/tbs/main.ld'
BASE={LINK:'16c8506bc78c6d17f3f9f2d57be026ee39c8dfc116dbb3ff3f16d301c16c3e6b',GAOL:'8892529e98978807f680fc950c4d9ab444551229574665c2b9cfbd282dcba353',
      BOOT:'67e105fb7c2181e5c5c0c851e8318c54678b10affd46162f452e379f036e34e2',
      IMP:'7f5fe2a37f7f71b8db52f88020bc24dd01f3cdb8b73014914e58727564d55b3f',
      'games/tbs/include/flags.h':'b5a4e78626502782f4a4920ab0355236e8585abe5e8f23e6caa275669a0ac5f1',
      'games/tbs/text/en.po':'bf674432c1d8b556d599911647838b084f6921586bdfced2afa4d6ac9602ac12',
      'games/tbs/src/field/scenes.s':'84f46ace55a67640f3fc25d6e6433776227a4eaac2f55c9d521b2d8868e729a7',
      'games/tbs/src/map/fab_df_furnished_review_f1/map.txt':'a037fd9a284b4bc409216b1c77222ca1d0ffb7ee1fbd58928efd4bce18ea29ca'}

def sha(b): return hashlib.sha256(b).hexdigest()

def stage(shadow, production=ROOT):
    shadow=Path(shadow).resolve(); production=Path(production).resolve()
    if shadow==production or shadow.is_relative_to(production) or production.is_relative_to(shadow):
        raise ValueError('external diagnostic shadow required')
    for rel,h in BASE.items():
        p=shadow/rel
        if not p.resolve().is_relative_to(shadow) or sha(p.read_bytes())!=h:
            raise ValueError('R311 source mismatch: '+rel)
    sys.path[:0]=[str(ROOT/'tools/ashfall_devkit'/p) for p in ('quest','scene')]
    import quest_factory as qf, quest_gen as qg, eventforge as ef
    evidence=ROOT/'docs/round312-evidence'
    cfg=json.loads((evidence/'Diagnostic-Quest.json').read_text()); ev=json.loads((evidence/'Diagnostic-Event.json').read_text())
    problems=ef.check(ev)
    if problems: raise ValueError(str(problems))
    event=ef.to_c(ev)
    v=(shadow/GAOL).read_text()
    v=one(v,'static const struct Trigger sdkFloor1Tr[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_EXIT,2,CONDITION_ALWAYS,2},{TRIGGERS_END}};', '''/* SDK gameplay diagnostic actors; no campaign registration. */
#define SDK_PROBE_CLERK 10
'''+event+'''
static const struct ActorTemplate sdkProbeActors[]={
 {SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(168),0,PIXELS(568),FACING_WEST,TALK_FACING_KEEP,0},
 {SPRITE_WOMAN_IN_BLUE_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(168),0,PIXELS(520),FACING_WEST,TALK_FACING_KEEP,0},
 {SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(216),0,PIXELS(520),FACING_WEST,TALK_FACING_KEEP,0},
 {SCENE_TABLE_END}};
static struct Trigger sdkFloor1Tr[] = {
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(SdkProbe_ClerkScene) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};''')
    v=one(v,'const struct ActorTemplate *Scene_GetActorTemplates(void){','const struct ActorTemplate *Scene_GetActorTemplates(void){if(GAOL_IS(SdkTestFloor1))return sdkProbeActors;')
    boot=one((shadow/BOOT).read_text(),'    gSaveBlock.sceneId = (s32)&SceneId_SdkTestFloor1;', '''    /* Explicit overleveled diagnostic party: not a balance fixture. */
    Unit_LevelUpToFar(0, 35);
    Unit_GetFar(0)->hp = Unit_GetFar(0)->hpMax;
    Unit_GetFar(0)->pp = Unit_GetFar(0)->ppMax;
    gSaveBlock.sceneId = (s32)&SceneId_SdkTestFloor1;''')
    # R310's minimal shadow excludes docs; import only the authoritative owner
    # policy snapshot, never invent a fallback allocation range.
    tracker='docs/ashfall-master-tracker.json'
    policy=(production/tracker).read_bytes(); target=shadow/tracker
    if not target.resolve().is_relative_to(shadow): raise ValueError('unsafe tracker path')
    if target.exists() and target.read_bytes()!=policy: raise ValueError('shadow ownership policy mismatch')
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(policy)
    # The generator must see the prepared scene table in the external checkout.
    orig=(shadow/GAOL).read_bytes(); (shadow/GAOL).write_text(v)
    try:
        g=qg.build(cfg,shadow,'gpt')
        errors,warnings=qf.lint(cfg,g)
        from progression_review import review
        progression=review(cfg)
        if errors or progression['status']!='static_pass': raise ValueError(str(errors or progression))
        report=dict(ok=True,flags={k:hex(v) for k,(n,v) in g.flags.items()},messages=g.msgs, battle_bindings=g.battle_bindings,progression_review=progression,warnings=warnings,paths={k:len(v['visits']) for k,v in qf.simulate_paths(cfg).items()})
        # Eventforge's inline facing helper calls Actor_SetAngleToward.
        g.add_imports(event+'\nActor_SetAngleToward(0,0,0);')
        changes={r:v for r,v in g.files.items() if r==GAOL or v!=g.orig.get(r)}; changes[BOOT]=boot
        # Diagnostic bank 04 overflowed by 0x14 with the extra messages.
        changes[LINK]=one((shadow/LINK).read_text(),'? 0x080a1780 :','? 0x080a17c0 :')
    finally:
        (shadow/GAOL).write_bytes(orig)
    allowed={GAOL,BOOT,IMP,LINK,'games/tbs/include/flags.h','games/tbs/text/en.po','games/tbs/src/scene/quest_sdk_probe_patrol.inc'}
    if set(changes)-allowed: raise ValueError('unexpected generated files '+str(set(changes)-allowed))
    for rel in changes:
        p=shadow/rel
        if not p.resolve().is_relative_to(shadow): raise ValueError('unsafe output')
    for rel,value in changes.items(): (shadow/rel).write_text(value)
    return dict(scope='R312 isolated source-staged diagnostic; level 35 Isaac, no user save',quest=report,ownership_policy_sha256=sha(policy),changes={r:sha(v.encode()) for r,v in changes.items()},event_c=event)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('shadow',type=Path);a=p.parse_args()
    print(json.dumps(stage(a.shadow),indent=2))

"""Pinned R310 diagnostic entry harness; never stage into production."""
import argparse
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
BASE = {
 'games/tbs/src/field/scenes.s':'9f680a95d5e4877844a87c1d880afec48d37efc42730f6b6165a0a8212b2b30f',
 'games/tbs/include/scene_ids.h':'2dc1bf2410b9746a9bab13ab1e88f58795cbf92d5b5da4e7eca9a08c978ff493',
 'games/tbs/src/scene/gaol.c':'6c3cb617e300619c9894da40996463dc47adcc86bd68055489a16a99d9d9d425',
 'games/tbs/src/overworld/overworld/sequence_manager.c':'2eddca774489e2e4811d592cf0d244bed2877f305b39d9ce7fb9d67f4a7fd78c',
 'games/tbs/src/map/fab_df_furnished_review_f1/map.txt':'a037fd9a284b4bc409216b1c77222ca1d0ffb7ee1fbd58928efd4bce18ea29ca',
 'games/tbs/src/map/fab_df_furnished_review_f2/map.txt':'597f6373e2eb57e259dc18ea8e0b45b40920cd8aab39ecddda95af0a318e0a11',
 'games/tbs/src/map/fab_sdk_settlement_benchmark/map.txt':'10bdac656c50c897388824b863f3e23e4c6da460018af1922ecc81cb12ececac',
}
NAMES = ('SdkTestFloor1','SdkTestFloor2','SdkTestTown')
def sha(data): return hashlib.sha256(data).hexdigest()
def one(text, old, new):
    if text.count(old)!=1: raise ValueError('ambiguous source anchor: '+old[:60])
    return text.replace(old,new,1)
def prepare(shadow, production=ROOT):
    shadow=Path(shadow).resolve(); production=Path(production).resolve()
    if shadow==production or shadow.is_relative_to(production) or production.is_relative_to(shadow):
        raise ValueError('diagnostic shadow must be external to production')
    report=json.loads((shadow.parent/'report.json').read_text())
    if report.get('scene_registration') is not False or report.get('gameplay_installed') is not False or [(m['id'],m['row']) for m in report['maps']]!=[('df_furnished_review_f1',297),('df_furnished_review_f2',298),('sdk_settlement_benchmark',299)]:
        raise ValueError('wrong detached registration')
    data={}
    for rel,h in BASE.items():
        p=shadow/rel
        if not p.resolve().is_relative_to(shadow) or sha(p.read_bytes())!=h: raise ValueError('source mismatch: '+rel)
        data[rel]=p.read_text()
    changes={}; a,b,c,d=list(BASE)[:4]
    changes[a]=one(data[a],'@ Ashfall: one past the last row.', ''.join(f'\tscene {n}, 0x468, 0x2e, {2 if i==2 else 1}, {297+i}\n' for i,n in enumerate(NAMES))+'@ Ashfall: one past the last row.')
    changes[b]=one(data[b],'extern char SceneId_GaolServiceLower;', ''.join(f'extern char SceneId_{n};\n' for n in NAMES)+'extern char SceneId_GaolServiceLower;')
    tables='''
/* Detached SDK benchmark only; never integrate into production. */
static const struct SceneEntrance sdkFloor1Ent[]={{1,CONDITION_ALWAYS,152,0,600,FACING_NORTH,0,0,0,672,640,0},{2,CONDITION_ALWAYS,520,0,40,FACING_SOUTH,0,0,0,672,640,0},{SCENE_TABLE_END}};
static const struct SceneEntrance sdkFloor2Ent[]={{1,CONDITION_ALWAYS,152,0,600,FACING_NORTH,0,0,0,672,640,0},{SCENE_TABLE_END}};
static const struct SceneEntrance sdkTownEnt[]={{1,CONDITION_ALWAYS,24,0,296,FACING_EAST,0,0,0,576,576,0},{SCENE_TABLE_END}};
static const u32 sdkFloor1Ex[]={SCENE_EXITS(SdkTestFloor1),SCENE_EXIT(1,SdkTestTown,1),SCENE_EXIT(2,SdkTestFloor2,1),SCENE_EXITS_END};
static const u32 sdkFloor2Ex[]={SCENE_EXITS(SdkTestFloor2),SCENE_EXIT(1,SdkTestFloor1,2),SCENE_EXITS_END};
static const u32 sdkTownEx[]={SCENE_EXITS(SdkTestTown),SCENE_EXIT(1,SdkTestFloor1,1),SCENE_EXITS_END};
static const struct Trigger sdkFloor1Tr[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_EXIT,2,CONDITION_ALWAYS,2},{TRIGGERS_END}};
static const struct Trigger sdkSingleTr[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGERS_END}};
'''
    v=data[c]
    cases={
      'const struct SceneEntrance *Scene_GetEntrances(void){':'if(GAOL_IS(SdkTestFloor1))return sdkFloor1Ent;if(GAOL_IS(SdkTestFloor2))return sdkFloor2Ent;if(GAOL_IS(SdkTestTown))return sdkTownEnt;',
      'const u32 *Scene_GetExits(void){':'if(GAOL_IS(SdkTestFloor1))return sdkFloor1Ex;if(GAOL_IS(SdkTestFloor2))return sdkFloor2Ex;if(GAOL_IS(SdkTestTown))return sdkTownEx;',
      'const struct Trigger *Scene_GetTriggers(void){':'if(GAOL_IS(SdkTestFloor1))return sdkFloor1Tr;if(GAOL_IS(SdkTestFloor2)||GAOL_IS(SdkTestTown))return sdkSingleTr;',
    }
    for i,(anchor,body) in enumerate(cases.items()): v=one(v,anchor,(tables if i==0 else '')+anchor+body)
    changes[c]=v
    changes[d]=one(data[d], 'gSaveBlock.sceneId = (s32)&SceneId_Title;\n    gSaveBlock.entrance = TITLE_AFTER_RUN;', '/* SDK diagnostic boot: fresh initialized state, no campaign or player save. */\n    gSaveBlock.sceneId = (s32)&SceneId_SdkTestFloor1;\n    gSaveBlock.entrance = 1;')
    return changes
def stage(shadow, production=ROOT):
    shadow=Path(shadow).resolve(); changes=prepare(shadow, production)
    for rel,v in changes.items(): (shadow/rel).write_text(v)
    return {rel:dict(before=BASE[rel],after=sha(v.encode())) for rel,v in changes.items()}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('shadow',type=Path);a=p.parse_args()
    print(json.dumps(stage(a.shadow),indent=2))

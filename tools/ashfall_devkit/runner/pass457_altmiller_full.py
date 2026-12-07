#!/usr/bin/env python3
"""Diagnostic native Altmiller solution; reads the native wheel's selected light index (read-only RAM).
No writes to live game state. All movements and rock interactions use controller inputs.
"""
import argparse, json, time
from pathlib import Path
from ashfall_runner import Run, Fail

class RockRun(Run):
    def step(self, i, st):
        if 'rock' not in st:
            return super().step(i, st)
        state = self.altmiller_rock_state()
        index = st['rock']
        if index in ('response', 'wrong-response'):
            if state['phase'] != 2:
                raise Fail('response requires active light ring')
            expected = 4-state['chosen'] if state['rounds'] == 1 else state['chosen']
            index = expected if index == 'response' else (expected + 1) % 5
        x = 440+32*index
        z = 206 if index in (0, 4) else 190
        steps = [{'walk_to':[self.snap()['x'],216], 'tol':5,'budget':12},
                 {'walk_to':[x,216],'tol':4,'budget':30},
                 {'walk_to':[x,z],'tol':4,'budget':20},
                 {'press':'UP','hold':0.13,'wait':0.25},
                 {'press':'A','hold':0.16,'wait':0.8},
                 {'free':True,'max':60,'wait':0.8},
                 {'wait':2.5}]
        self.rep.setdefault('rock_attempts',[]).append({'index':index,'before':state,'target':[x,z]})
        self.write_report()
        for j, action in enumerate(steps):
            self.rep['rock_attempts'][-1]['substep'] = j
            self.write_report()
            super().step(f'{i}-{j}',action)
        # A cue can appear after the wheel spins; close only while event/window open.
        super().step(f'{i}-cue',{'free':True,'max':60,'wait':0.8})
        self.rep['rock_attempts'][-1]['after'] = self.altmiller_rock_state()
        self.write_report()
        super().step(f'{i}-check',{'expect':{'altmiller_rock_state':st['expect_rock']}})
        super().step(f'{i}-shot',{'shot':f'rock-{i}'})

def main():
    ap=argparse.ArgumentParser();
    for key in ('rom','elf','appimage','base-save','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--backend', choices=('qt', 'headless'), default='qt')
    a=ap.parse_args()
    sc={'name':'Altmiller activation, match-reflection-match and wall opening','start':{'mode':'diagnostic','scene':'SceneId_AltmillerCaveDraught','entrance':52,'xz':[504,232],'flags':['0x8e2','0x89f'],'clear':['0xaee','0xf30','0x962']},'steps':[
        {'expect':{'altmiller_rock_state':{'rounds':0,'phase':0},'flags':{'0xaee':0}}},
        {'rock':4,'expect_rock':{'rounds':0,'phase':0}},
        {'rock':0,'expect_rock':{'rounds':0,'phase':1}},
        {'rock':2,'expect_rock':{'rounds':0,'phase':0}},
        {'rock':0,'expect_rock':{'rounds':0,'phase':1}},
        {'rock':4,'expect_rock':{'rounds':0,'phase':2}},
        {'rock':'response','expect_rock':{'rounds':1,'phase':2}},
        {'rock':'wrong-response','expect_rock':{'rounds':0,'phase':0}},
        {'rock':0,'expect_rock':{'rounds':0,'phase':1}},
        {'rock':4,'expect_rock':{'rounds':0,'phase':2}},
        {'rock':'response','expect_rock':{'rounds':1,'phase':2}},
        {'rock':'response','expect_rock':{'rounds':2,'phase':2}},
        {'rock':'response','expect_rock':{'rounds':3,'phase':99}},
        {'expect':{'flags':{'0xaee':1}}},{'shot':'opened'},
        {'rock':0,'expect_rock':{'rounds':3,'phase':99}},
        {'native_save':{'flags':['0xaee']}},{'reload':{'scene':'SceneId_AltmillerCaveDraught','flags':{'0xaee':1},'altmiller_rock_state':{'rounds':3,'phase':99}}},{'shot':'reloaded'}]}
    run=RockRun(sc,a.rom,a.elf,a.appimage,a.out,a.base_save,a.backend)
    ok=run.go(); print(json.dumps({k:run.rep.get(k) for k in ('ok','error')}));return 0 if ok else 1
if __name__=='__main__':raise SystemExit(main())

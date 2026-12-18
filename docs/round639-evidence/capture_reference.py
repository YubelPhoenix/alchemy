#!/usr/bin/env python3
"""Seeded reference diagnostic. Original TLA ROM remains unchanged."""
import argparse,struct,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('state');p.add_argument('host');p.add_argument('driver_dir');p.add_argument('out');a=p.parse_args()
sys.path.insert(0,a.driver_dir)
from headless_driver import HeadlessSession
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
with HeadlessSession(a.rom,out/'work',host=a.host) as s:
    s.load_state_from(a.state)
    # 35% sword plus 15+20+15+15 equipment = 100% unleash.
    s.gdb().write(0x02000c74,struct.pack('<15H',0x200|293,0x200|339,0x200|365,0x200|393,0x200|407,*([0]*10)),allow=True)
    for _ in range(2):s.press('A',wait=.2,hold=.05)
    s._cmd('keys 1')
    with (out/'reference.rgb').open('wb') as f:
        for i in range(300):
            s.run(1)
            if i==3:s._cmd('keys 0')
            f.write(s.frame().tobytes())

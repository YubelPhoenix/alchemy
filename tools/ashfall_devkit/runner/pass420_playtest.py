#!/usr/bin/env python3
"""Pass420 diagnostic terrain playtest. Requires Python 3; no external packages."""
import argparse,hashlib,struct,zlib
from pathlib import Path
import save_patch as sp
BASE='6c74537ed59f8090f12675ed6d9ddf26b3d0eb06818b2ad3d53b08558d97de86'
CANDIDATE='98e8eb487dfe585b3954b058df6b79e1154e0a086d3d305b91cf72b128b1265e'
REGIONS={'varethia':(9202,4634),'namaris':(10686,10246),'seam':(8164,3820)}
PATCH=Path(__file__).with_name('Ashfall-Pass420-Expanded-World.bps')

def sha(data):return hashlib.sha256(data).hexdigest()

def apply_bps(src,patch):
    if patch[:4]!=b'BPS1' or len(patch)<19:raise ValueError('invalid BPS header')
    a,b,c=struct.unpack_from('<III',patch,len(patch)-12)
    if zlib.crc32(src)!=a or zlib.crc32(patch[:-4])!=c:raise ValueError('BPS source or patch checksum mismatch')
    idx=4;end=len(patch)-12
    def number():
        nonlocal idx
        val=0;shift=1
        while idx<end:
            x=patch[idx];idx+=1;val+=(x&127)*shift
            if x&128:return val
            shift<<=7;val+=shift
        raise ValueError('truncated BPS integer')
    def delta():
        x=number();return -(x>>1) if x&1 else x>>1
    old,new,meta=number(),number(),number();idx+=meta
    if old!=len(src):raise ValueError('incorrect source size')
    out=bytearray();sr=tr=0
    while len(out)<new:
        command=number();n=(command>>2)+1;action=command&3
        if len(out)+n>new:raise ValueError('BPS output overflow')
        if action==0:
            start=len(out);out.extend(src[start:start+n])
        elif action==1:
            if idx+n>end:raise ValueError('truncated BPS literal')
            out.extend(patch[idx:idx+n]);idx+=n
        elif action==2:
            sr+=delta()
            if not 0<=sr<=len(src)-n:raise ValueError('BPS source copy out of range')
            out.extend(src[sr:sr+n]);sr+=n
        else:
            tr+=delta()
            for _ in range(n):
                if not 0<=tr<len(out):raise ValueError('BPS target copy out of range')
                out.append(out[tr]);tr+=1
    if idx!=end or len(out)!=new or zlib.crc32(out)!=b:raise ValueError('BPS output checksum mismatch')
    return bytes(out)

def fixture(src,rom,region,slot):
    if len(src)!=65536:raise ValueError('Expected a 64 KiB battery .sav (not an emulator save state).')
    if sha(rom)!=CANDIDATE:raise ValueError('Unexpected candidate ROM.')
    sav=sp.Sav(src);buf=sav.buffer(slot);x,z=REGIONS[region]
    for key,value in [('sceneId',2),('entrance',22),('x',x<<16),('y',0),('z',z<<16),('layer',0)]:sp.sb_put(buf,key,value)
    for flag in (0x90a,0x93e):sp.flag_put(buf,flag,1)
    snap=sp.bidx(0x1104);buf[snap:snap+32]=b'\xff'*32
    buf[sp.SAVEBLOCK_OFF+0x1f2]=0
    stamp=sp.rom_build_stamp(rom,0x083452cc);sp.stamp_diagnostic_buffer(buf,stamp);sav.store(slot,buf)
    return bytes(sav.d)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('rom',type=Path);p.add_argument('save',type=Path);p.add_argument('--region',choices=REGIONS,required=True);p.add_argument('--slot',type=int,choices=(1,2,3),default=1);p.add_argument('--out',type=Path,default=Path('Ashfall-Pass420-Test'));a=p.parse_args()
    src=a.rom.read_bytes();actual=sha(src)
    if actual!=BASE:p.error('Wrong Ashfall ROM. Required SHA-256: '+BASE+'; yours: '+actual)
    rom=apply_bps(src,PATCH.read_bytes());assert sha(rom)==CANDIDATE
    sav=fixture(a.save.read_bytes(),rom,a.region,a.slot-1);name='Ashfall-Pass420-'+a.region
    a.out.mkdir(parents=True,exist_ok=True);rp=a.out/(name+'.gba');ss=a.out/(name+'.sav')
    if rp.exists() or ss.exists():p.error('Output already exists; choose a fresh --out folder.')
    with rp.open('xb') as f:f.write(rom)
    with ss.open('xb') as f:f.write(sav)
    print('DIAGNOSTIC COPY ONLY. Original ROM/save untouched. Open',rp,'in mGBA and Continue slot',a.slot)
if __name__=='__main__':main()

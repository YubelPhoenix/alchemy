#!/usr/bin/env python3
"""Read the authored TBS world-map collision resources without a ROM.

Default world graphics / no story tile substitutions. Coordinates in world
pixels. This is a planning aid, not proof of safe landing in the live game.
"""
from pathlib import Path
import argparse
import json

WORLD_SIZE = 8192
ROOT = Path(__file__).resolve().parents[3]


def water(value):
    return value in (1, 2, 3, 4, 6)


def land(value):
    return 5 <= value <= 12


class Terrain:
    def __init__(self, root=ROOT, overrides=None, *, block_rows=320):
        base = root / 'games/tbs/src/map'
        self.blocks = [line.split() for line in (base/'world/blocks.tsv').read_text().splitlines()]
        if len(self.blocks) != block_rows or any(len(row) != 512 for row in self.blocks):
            raise ValueError('unexpected block table dimensions')
        self.metatiles = [tuple(int(v, 0) for v in row.split()) for row in
                          (base/'default/metatiles.tsv').read_text().splitlines()[1:]]
        if any(len(row) != 4 for row in self.metatiles):
            raise ValueError('invalid metatile row')
        rows = [line.split() for line in (base/'default/collision.txt').read_text().splitlines() if line.strip()]
        self.tiles = [tuple(tuple(int(v,16) for v in rows[y+i][x]) for i in range(4))
                      for y in range(0,len(rows),4) for x in range(len(rows[0]))]
        if len(self.tiles) != 512:
            raise ValueError('expected two banks of 256 collision tiles')
        self.overrides = dict(overrides or {})
        if any(not 0<=k<256 or not 0<=v<320 for k,v in self.overrides.items()):
            raise ValueError('invalid quarter override')

    def cell(self, x, z, layer):
        if not (0 <= x < WORLD_SIZE and 0 <= z < WORLD_SIZE and layer in (0,1)):
            raise ValueError('outside authored world')
        quarter = z//512*16+x//512
        block = self.overrides.get(quarter,quarter)+layer*320
        word = self.blocks[block//32*16+(z%512)//32][block%32*16+(x%512)//32]
        if word == '-':
            raise ValueError('omitted world block')
        return int(word,16)

    def layer_collision(self,x,z,layer):
        index = self.cell(x,z,layer)&0xffff
        tile = self.metatiles[index][(z%32//16)*2+x%32//16]
        return self.tiles[layer*256+tile][z%16//4][x%16//4]

    def collision(self,x,z):
        return self.layer_collision(x,z,1) or self.layer_collision(x,z,0) or 7

    def clearance(self,x,z,predicate,radius=8):
        # Conservative square sampled at the engine's four-pixel resolution.
        # Do not silently wrap across the world's edge.
        if not (radius<=x<WORLD_SIZE-radius and radius<=z<WORLD_SIZE-radius):
            return False
        return all(predicate(self.collision(a,b)) for a in range((x-radius)//4*4,x+radius+1,4)
                   for b in range((z-radius)//4*4,z+radius+1,4))

    def dock(self,x,z,dx,dz):
        # Pilot policy, NOT the original TLA landing algorithm. Fixed paired
        # endpoints, clear hull and land, no jumps through impassable terrain.
        if (dx,dz) not in ((1,0),(-1,0),(0,1),(0,-1)):
            return False
        if not self.clearance(x,z,water) or not self.clearance(x+24*dx,z+24*dz,land,4):
            return False
        if not self.clearance(x+32*dx,z+32*dz,land,4):
            return False
        return all((water(v) or land(v)) for i in range(0,25,4)
                   for v in (self.collision(x+i*dx,z+i*dz),))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bounds',nargs=4,type=int,required=True,metavar=('X0','Z0','X1','Z1'))
    p.add_argument('--step',type=int,default=8)
    p.add_argument('--limit',type=int,default=20)
    a=p.parse_args(); x0,z0,x1,z1=a.bounds
    if not (32<=x0<x1<=WORLD_SIZE-32 and 32<=z0<z1<=WORLD_SIZE-32 and a.step>=4 and a.limit>=1):
        p.error('invalid bounds/step/limit')
    t=Terrain(); candidates=[]
    for z in range(z0,z1,a.step):
        for x in range(x0,x1,a.step):
            if not water(t.collision(x,z)): continue
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                if t.dock(x,z,dx,dz):
                    candidates.append({'water':[x,z],'land':[x+24*dx,z+24*dz],'egress':[x+32*dx,z+32*dz]})
                    if len(candidates)>=a.limit:
                        print(json.dumps(candidates,indent=2)); return
    print(json.dumps(candidates,indent=2))

if __name__=='__main__': main()

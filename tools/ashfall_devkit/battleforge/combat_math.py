"""Bounded source-backed arithmetic, not a simulator or a prediction of actions.

Match battle_calc.c's integer rounding. The normal-attack roll model is limited
 to one ordinary noncritical landed hit without special target/actor hooks.
"""
from pathlib import Path
import hashlib
import re

ROOT = Path(__file__).resolve().parents[3]
CALC = ROOT/'games/tbs/src/game/game/battle_calc.c'
CURVE = ROOT/'games/tbs/src/game/element_table.c'
TARGET = ROOT/'games/tbs/src/battle/battle/target_exec.c'


def integer(v, lo, hi, name):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError(f'{name} outside {lo}..{hi}')
    return v


def trunc(n,d):
    if d <= 0: raise ValueError('positive divisor required')
    return (abs(n)//d) * (-1 if n < 0 else 1)


def curve(text=None):
    if text is None: text=CURVE.read_text()
    m=re.search(r'\bgElement_PowerResistCurve\[5\]\[2\]\s*=\s*\{(.*?)\};',text,re.S)
    if m is None: raise ValueError('missing element curve')
    body=m[1]; pattern=r'\{\s*(-?\d+)\s*,\s*(-?\d+)\s*\}'
    points=tuple((int(a),int(b)) for a,b in re.findall(pattern,body))
    if len(points)!=5 or re.sub(r'[\s,]','',re.sub(pattern,'',body)) or any(not (-32768<=x<=32767 and -256<=y<=256) for x,y in points) or any(a[0]<=b[0] or a[1]<b[1] for a,b in zip(points,points[1:])):
        raise ValueError('unsupported element curve')
    return points


def multiplier(diff, halve=False, points=None):
    integer(diff,-65535,65535,'element difference')
    if type(halve) is not bool: raise ValueError('halve must be boolean')
    points=curve() if points is None else points
    x=min(points[0][0],max(points[-1][0],diff))
    for i,(px,py) in enumerate(points):
        if x>px:
            ax,ay=points[i-1]
            value=trunc((x-px)*(ay-py),ax-px)+py
            break
    else: value=points[-1][1]
    return (trunc(value,2) if halve else value)+256


def attack_base(atk, defense, power=0, diff=0, points=None):
    integer(atk,0,65535,'attack'); integer(defense,0,65535,'defense'); integer(power,0,65535,'added power')
    return (max(atk-defense,0)+2*power)*multiplier(diff,True,points)//512


def scaled_base(power,diff,rate=256,points=None):
    integer(power,0,65535,'power'); integer(rate,0,65535,'rate')
    value=power*multiplier(diff,False,points)*rate
    # Do not silently model a signed C overflow as arbitrary precision.
    if value>0x7fffffff: raise ValueError('scaled power outside signed 32-bit domain')
    return value//65536


def recovery_base(power,element_power,rate=256,points=None):
    integer(element_power,0,32767,'healing elemental power')
    return scaled_base(power,element_power*2-200,rate,points)


def normal_rolls(atk,defense,diff=0,guard=1,points=None):
    if type(guard) is not int or guard not in (1,2,10): raise ValueError('unsupported guard divisor')
    base=attack_base(atk,defense,diff=diff,points=points)
    return [max(1,(base+r)//guard) for r in range(4)]


def source_hashes():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (CALC,CURVE,TARGET)}

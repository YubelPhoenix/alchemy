"""Vaelen's guard as the game takes them: one 18-frame strip each into graphics/monster (Leda, Azuki, Rhea). Order: 0/1 standing front/back, 2-5 breathing, 6/7 wind-up, 8/9 strike, 10/11 and 12-15 cast, 16/17 hurt.
"make sure they arent back words" (the author, 25 December 2026): in Golden Sun an enemy looks right from the front and left from behind, and strikes that way. MIRROR has the poses that were drawn the other way.
guard_sheets.py [SHEET.png]      with a name: only a picture beside Vaelen, nothing written to the game"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import leda as L, azuki as A, last_guard as R
def leda():
    p=dict(L.POSES); f,b=p['front'](),p['back'](); cf,cb=p['cast, front'](),p['cast, back']()
    return [f,b,L.breath(f,1),L.breath(b,1),L.breath(f,2),L.breath(b,2),p['wind-up, front'](),p['wind-up, back']()[:,::-1],p['attack, front'](),p['attack, back']()[:,::-1],cf,cb,L.breath(cf,1),L.breath(cb,1),L.breath(cf,2),L.breath(cb,2),p['hurt, front'](),p['hurt, back']()]
def azuki():
    p=dict(A.POSES); m=lambda a:a[:,::-1]; f,b=p['standing'](),p['standing, back'](); cf,cb=p['cast'](),p['cast, back']()
    return [m(f),m(b),m(A.breath(f,1)),m(A.breath(b,1)),m(A.breath(f,2)),m(A.breath(b,2)),m(p['leap']()),m(p['leap, back']()),m(p['attack']()),m(p['attack, back']()),m(cf),m(cb),m(A.breath(cf,1)),m(A.breath(cb,1)),m(A.breath(cf,2)),m(A.breath(cb,2)),p['hurt'](),p['hurt, back']()]
def rhea(): return [R.pose(k) for k in range(18)]
ALL=dict(leda=leda,azuki=azuki,rhea=rhea)
def write():
    for n,f in ALL.items():
        im=Image.fromarray(np.vstack(f()).astype('uint8'),'P'); im.putpalette(P); im.save('games/tbs/src/graphics/monster/'+n+'.png')
def picture(name):
    z=3; ks=(0,1,6,7,8,9,12,13,16,17); o=Image.new('RGB',(len(ks)*196,4*210),(70,62,96)); d=ImageDraw.Draw(o)
    for r,(n,f) in enumerate([('vaelen',lambda:[sp('vaelen',k) for k in range(18)])]+list(ALL.items())):
        q=f()
        for i,k in enumerate(ks): show(o,q[k],i*196,r*210+14,z); d.text((i*196+4,r*210),f'{n} {k}',fill='yellow')
    o.save(name)
if __name__=='__main__': picture(sys.argv[1]) if len(sys.argv)>1 else write()

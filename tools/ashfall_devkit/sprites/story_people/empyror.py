"""??? on the map, drawn after her portrait: the cap with its red piping and peak, white hair to her hips, red eyes under the peak, the high red collar,
the long buttoned coat, and a black cape with a red lining that hangs behind her. The figure before it was put together from two others' sprites: a flat
face with two red dots, the cape's lining down her front, and a third bulkier than anybody (the author, 24 December 2026)."""
import numpy as np
from hm import near, FRAMES
CAP = ['.....rrrrrr.....', '...rDDGGGGDDr...', '..DDGGPPPPGGDD..']
HEAD = {0: CAP+['..DGGPPWRPPGGD..', '..KDDDDRDDDDDK..', '..KhWhhhhhhWhK..', '..hKKKKKKKKKKh..', '..WhKKDDDDKKhW..', '..WhTeFFFFeThW..', '..WhFRFFFFRFhW..', '..WhTFFFFFFThW..', '..hWsTFFFFTsWh..'],
        1: CAP+['..DGGGPPPPPWRD..', '..KDDDDDDDDDRK..', '..KhhhhhhhhhWK..', '..shWWhhWKKKKKK.', '..shWWhhWhDKK...', '..shWWhhWhTeF...', '..shWWhhWhFRF...', '..shWWhhWTFFF...', '..shWWhhWsTFT...'],
        2: CAP+['..DGGGPPPPGGGD..', '..KDDDDDDDDDDK..', '..KhWhhhhhhWhK..', '..shWhhWWhhWhs..', '..shWhhWWhhWhs..', '..shWhhWWhhWhs..', '..shWhhWWhhWhs..', '..shWhhWWhhWhs..', '..shWhhWWhhWhs..']}
BODY = {0: ['..hRrsTFFTsrRh..', '..WhRRrTTrRRhW..', '.DWhRRRrrRRRhWD.', 'DGWhDRRRRRRDhWGD', 'DGWsDDRRRRDDsWGD', 'DGhWGDDrrDDGWhGD', 'DGhWGPGDDGPGWhGD', 'KDshGGPYDPGGhsDK',
            'KDGsGGPDDPGGsGDK', 'KrGDKKKYYKKKDGrK', 'KrTKDGPDDPGDKTrK', 'KrDDGGPDDPGGDDrK', '.KrDGPGDDGPGDrK.', '.KrDGPGDDGPGDrK.'],
        1: ['..shWWhhWrRrR...', '..shWWhhWrRRR...', '.DshWWhhWDRRr...', '.DshWWhhDGDRD...', 'KDshWWhhDGPGD...', 'KDshWWhsDGPGD...', 'KDsshWhDGPGYD...', 'KDDshhsDGPGGD...',
            'KDDDshDDGPGGD...', 'KDDDDrDDKKKYK...', 'KDDDDrDGTKPGD...', 'KDDDrrDGPGGGD...', 'KDDDrDDGPPGGD...', 'KDDDrDGGPPGGD...'],
        2: ['..shWhhWWhhWhs..', '..shWhhWWhhWhs..', '.DshWhhWWhhWhsD.', 'DDshWhhWWhhWhsDD', 'DGshWhhWWhhWhsGD', 'DGshWhhWWhhWhsGD', 'DGDshWhWWhWhsDGD', 'KGDshWhWWhWhsDGK',
            'KGDDshWhhWhsDDGK', 'KDGDsshWWhssDGDK', 'KDGDDDssssDDDGDK', 'KDGDGDDGGDDGDGDK', 'KDGDGDDGGDDGDGDK', 'KKDGGDGGGGDGGDKK']}
FEET = {0: {0: ['.KKDDDDDDDDDDKK.', '...KKK....KKK...'], 1: ['.KKDDDDDDDDDDK..', '...KKK..........'], 2: ['..KDDDDDDDDDDKK.', '..........KKK...']},
        1: {0: ['KKDDDDDDGGGGD...', '......KKKKK.....'], 1: ['KKDDDDDGGGGGGD..', '....KKK...KKK...'], 2: ['.KKDDDDDGGGD....', '......KKKK......']},
        2: {0: ['KKDDGDDGGDDGDDKK', '...KKK....KKK...'], 1: ['KKDDGDDGGDDGDDK.', '...KKK..........'], 2: ['.KDDGDDGGDDGDDKK', '..........KKK...']}}
C = dict(K=(8, 8, 14), D=(28, 28, 34), G=(56, 56, 64), P=(96, 96, 112), W=(252, 252, 252), h=(208, 208, 228), s=(136, 136, 160), R=(224, 16, 40), r=(136, 0, 32),
         F=(252, 236, 208), T=(224, 168, 128), e=(16, 16, 40), Y=(200, 160, 72))
def view(d, shut=False, step=0, sink=0, turn=0):
    head = list(HEAD[d])
    if shut and d == 0: head[8], head[9] = '..WhTFFFFFFThW..', '..WhKKFFFFKKhW..'
    if shut and d == 1: head[8], head[9] = '..shWWhhWhTFF...', '..shWWhhWhFKK...'
    if turn: head = head[:5]+[r[:4]+(r[5:12]+r[11] if turn < 0 else r[4]+r[4:11])+r[12:] if 7 < i+5 < 11 else r for i, r in enumerate(head[5:])]        # a shake of the head: the face goes to one side in its hair
    b = BODY[d]; b = b[:len(b)-3-sink]+b[len(b)-3:]; g = head+b+FEET[d][step]; o = np.zeros((32, 32), int)
    for y, r in enumerate(g):
        assert len(r) == 16, r
        for x, c in enumerate(r):
            if c != '.': o[32-len(g)+y, 8+x] = near(C[c])
    return o
def empyror():
    """frames of three views: standing, blink, nod, two shakes, six steps"""
    out = np.zeros((FRAMES, 32, 32), int)
    for f in range(FRAMES):
        k, d = divmod(f, 3); w = k-5
        out[f] = view(d, k in (1, 2), (1, 1, 0, 2, 2, 0)[w] if w >= 0 else 0, (1, 0, 0, 1, 0, 0)[w] if w >= 0 else 1 if k == 2 else 0, {3: -1, 4: 1}.get(k, 0) if d == 0 else 0)
    return out

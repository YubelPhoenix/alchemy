"""Zealandia's overworld from start to finish: square shores become beaches, one road joins the three places, and the ground between is drawn from
whole pieces of Angara with woods, hills and open country in Angara's own measure. Usage: zealandia_ways.py --base BEFORE.npy [--install]"""
import argparse, os, pickle, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]; OUT = Path('/tmp/nereth_ways')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--base', required=True); ap.add_argument('--install', action='store_true'); ap.add_argument('--drawn', action='store_true', help='use the ground drawn last time'); a = ap.parse_args(); OUT.mkdir(exist_ok=True)
    import beaches as B, nereth_ways as Y, nereth_inland as I
    if not a.drawn:
        subprocess.run([sys.executable, HERE/'zealandia_shore.py', a.base, OUT/'zs.npy'], check=True)
        subprocess.run([sys.executable, HERE/'nereth_ways_draw.py'], check=True, env={**os.environ, 'BASE': str(OUT/'zs.npy'), 'LAND': 'Zealandia'})
        w = np.load(OUT/'w_Zealandia.npy'); B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); d = pickle.load(open(OUT/'Zealandia.pkl', 'rb')); fr = d['need'].copy(); fr[48:61, 39:55] = True      # the lake country, whole as Angara has it
        np.save(OUT/'m_Zealandia.npy', I.mend('Zealandia', w, fr))
    d = pickle.load(open(OUT/'Zealandia.pkl', 'rb'))
    if a.install: Y.install('Zealandia', np.load(OUT/'m_Zealandia.npy'), d)
if __name__ == '__main__': main()

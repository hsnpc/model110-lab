"""gs.py <cache folder> <out folder> <name of the clip> : one GuitarSet recording -> <out>/<name>.npz with the sound of the clip and its truth (see docs/poly-strums.md)"""
import sys, os, json, time, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strings as st, room as rm
from strings import R12, stiff
from scipy.signal import resample_poly, firwin
def main(cache, out, name):
    t00 = time.time(); d = np.load(f'{cache}/{name}.npz'); H = d['hex'].astype(float); mic = d['mic'].astype(float); mic48 = d['mic48'].astype(float); seed = zlib.crc32(name.encode())
    tones, info, S, L = st.read(H, [d[f'note{s}'] for s in range(6)], [d[f'cont{s}'] for s in range(6)]); del S, L; D, peak = rm.delay(H, mic); t1 = time.time()
    first = min([z.on for s in range(6) for z in tones[s]], default=0); lead = 1.0 if first < 1.0 else 0.0; y48 = rm.front(mic48, 48000, seed, lead)
    # the same clip at 12 kHz for the looks; the pickups on the clock of the clip
    m12 = resample_poly(y48, 1, 4, window=firwin(2 * 24 * 4 + 1, .94 / 4, window=('kaiser', 9.0))); base = lead + D; sh = int(round(base * R12)); HH = np.zeros((len(m12), 6)); k = min(len(H), len(m12) - sh); HH[sh:sh + k] = H[:k]
    for s in range(6):
        for z in tones[s]: z.on += base; z.off += base; z.t = z.t + base; z.stop = None if z.stop is None else z.stop + base; z.ann = None if z.ann is None else (z.ann[0] + base, z.ann[1] + base, z.ann[2])
    G = np.arange(int(np.ceil(len(y48) / 960))) * rm.HOP; hz, now, may = rm.columns(tones, G); J, C, pts = rm.judge(m12, HH, tones, hz, G, lead, stiff); V, TT, tr = rm.listing(tones); ex = J['ex']
    np.savez(f'{out}/{name}.npz', pcm=y48.astype('<f4'), hz=hz, now=now, may=may, curve=np.array([[C.db(s, x) for x in 2 ** C.g] for s in range(6)]), curvef=2 ** C.g, curven=C.n, curveerr=C.err, pts=np.array(pts), delay=D, peak=peak, lead=lead, onset=np.array(info['onset']), tr=tr, js=json.dumps(dict(voices=V, tones=TT, why=info['why'])), **J)
    m = ex[:, 0] > lead + .3; print(f"{name} lead {lead} delay {D*1000:.1f} ms (r {peak:.2f}) sure {len(V)} of which found {sum(v['src']=='found' for v in V)} | explained {10*np.log10(ex[m,1].sum()/ex[m,2].sum()):.1f} dB, median look {np.median(10*np.log10(ex[m,1]/ex[m,2])):.1f} | curve error median abs {np.median(np.abs(C.err)):.1f} dB of {len(pts)} | left-over lines per look {len(J['left'])/len(ex):.2f} | {time.time()-t00:.0f} s (strings {t1-t00:.0f})", flush=True)
if __name__ == '__main__':
    cache, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    if sys.argv[3] == '-p':        # -p <player digits> [part of parts]: every prepared clip of these players that is not done yet
        part, parts = [int(x) for x in sys.argv[5].split('/')] if len(sys.argv) > 5 else (0, 1); todo = [f[:-4] for f in sorted(os.listdir(cache)) if f.endswith('.npz') and f[0] == '0' and f[1] in sys.argv[4]][part::parts]
        for n in todo:
            if not os.path.exists(f'{out}/{n}.npz'): main(cache, out, n)
    else:
        for n in sys.argv[3:]: main(cache, out, n)

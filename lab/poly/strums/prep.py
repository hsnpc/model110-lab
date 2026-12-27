"""prep.py <guitarset folder> <cache folder> [player digits] : for every wanted recording whose three files are there: the six string channels and the microphone at 12 kHz (first 32 s), and the microphone at 48 kHz.
The jams file is parsed here into plain arrays (notes and contour per string), so that later steps read no foreign files."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import soundfile as sf
from scipy.signal import resample_poly, firwin
root, out = sys.argv[1], sys.argv[2]; who = sys.argv[3] if len(sys.argv) > 3 else '012345'; os.makedirs(out, exist_ok=True); MAX = 32.0
def rs(x, u, d, cut=.94): m = max(u, d); return resample_poly(x, u, d, axis=0, window=firwin(2 * 24 * m + 1, cut / m, window=('kaiser', 9.0)))
for b in [l.strip()[:-5] for l in open(root + '/jams.want') if l.strip()]:
    if str(int(b[:2])) not in who or os.path.exists(f'{out}/{b}.npz'): continue
    h = f'{root}/hex/{b}_hex_cln.wav'
    if not os.path.exists(h): continue
    try: x, r = sf.read(h, dtype='float64', always_2d=True)
    except Exception as e: print(b, 'not readable yet', e); continue
    m, r2 = sf.read(f'{root}/mic/{b}_mic.wav', dtype='float64'); assert r == r2 == 44100 and x.shape[1] == 6 and m.ndim == 1 and abs(len(m) - len(x)) < 100, (b, x.shape, m.shape)
    n = min(len(m), len(x), int((MAX + 1) * r)); x, m = x[:n], m[:n]; K = int(min(MAX, n / r) * 12000)
    X12, M12, M48 = rs(x, 40, 147)[:K], rs(m, 40, 147)[:K], rs(m, 160, 147)[:4 * K]
    A = json.load(open(f'{root}/jams/{b}.jams'))['annotations']; D = {}
    for a in A:
        if a['namespace'] == 'note_midi': D['note%d' % int(a['annotation_metadata']['data_source'])] = np.array([[e['time'], e['time'] + e['duration'], 440 * 2 ** ((e['value'] - 69) / 12)] for e in a['data']], float).reshape(-1, 3)
        if a['namespace'] == 'pitch_contour': d = a['data']; D['cont%d' % int(a['annotation_metadata']['data_source'])] = np.array([[t, v['frequency'] if v['voiced'] else 0] for t, v in zip(d['time'], d['value'])], float).reshape(-1, 2)
    np.savez(f'{out}/{b}.npz', hex=X12.astype('<f4'), mic=M12.astype('<f4'), mic48=M48.astype('<f4'), **D); print(b, round(K / 12000, 2), 's', [len(D['note%d' % s]) for s in range(6)], flush=True)

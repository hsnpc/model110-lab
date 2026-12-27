"""pack.py <folder with clip npz> <out folder> <set name> <prefix> [player digits] : collects finished clips into <set>.f32 .jobs .json .npz (what they hold: docstring of ../passages.py)
On the way: the sound is scaled (loudest 0.34 s at -25 dB), lines that nothing in the truth explains are sorted into 'body' (the guitar body's own resonances) and 'may' (anything else that lasts)."""
import sys, os, re, json, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def cents(a, b): return 1200 * np.log2(np.maximum(a, 1e-9) / np.maximum(b, 1e-9))
def explained(f, k, hz, may, back=18):
    """is a line at f (Hz) in the look that ends at column k + 1 a harmonic of anything the truth lists within the look?"""
    c = np.concatenate([hz[:, max(0, k - back):k + 2].ravel(), may[:, max(0, k - back):k + 2].ravel()]); c = np.unique(np.round(c[c > 0], 1))
    if not len(c): return False
    h = np.maximum(1, np.round(f / c)); return bool((np.abs(f - h * c) < np.maximum(5.0, .009 * f) + .00012 * h * h * f * (h > 4)).any())
def leftovers(d, bands):
    """lines above -26 dB that no harmonic of the truth explains: (look, Hz, dB, width, band or -1)"""
    L = d['left']; hz, may = d['hz'], d['may']; out = []; hum = d['hum'][:, 0] if 'hum' in d else np.zeros(0)
    for t, f, a, n, w in L:
        if len(hum) and np.abs(f - hum).min() < 2: continue
        k = int(round(t / .02))
        if a < -26 or explained(f, k, hz, may): continue
        out.append((int(round(t / .1)), f, a, w, next((i for i, (x, y) in enumerate(bands) if x <= f <= y), -1)))
    return out
def finish(d, bands):
    hz, may = d['hz'].astype(np.float32), d['may'].astype(np.float32).copy(); T = hz.shape[1]; body = np.zeros((max(1, len(bands)), T), np.float32); left = leftovers(d, bands); rest = [x for x in left if x[4] < 0]; added = 0
    for j, f, a, w, b in left:
        if b >= 0: body[b, 5 * j:5 * j + 5] = f
    # what lasts: the same narrow line in at least three of four looks in a row, not a mere onset
    N = sorted((j, f, a) for j, f, a, w, b in rest if w < .5 and 70 < f < 1400); used = set()
    for i, (j, f, a) in enumerate(N):
        if i in used: continue
        run = [(i, j, f)]
        for q in range(i + 1, len(N)):
            if N[q][0] - run[-1][1] > 2: break
            if q not in used and N[q][0] > run[-1][1] and abs(N[q][1] - run[-1][2]) < max(2.5, .006 * f): run.append((q, N[q][0], N[q][1]))
        if len(run) >= 4:
            used |= {r[0] for r in run}; a_, b_ = 5 * run[0][1], min(T, 5 * run[-1][1] + 5); v = float(np.median([r[2] for r in run]))
            for s in range(6):
                if not (may[s, a_:b_] > 0).any(): may[s, a_:b_] = v; added += 1; break
    return hz, may, body, left, added
def unlisted(d, H, hz, may, level=-26.0):
    """string tones that the rows do not have: strong lines of the microphone that no harmonic of the truth explains although a pickup shows them, loud enough for the way from this pickup to the microphone (the clean-up of the pickups sometimes gives a ringing string to its neighbour; an open string rings for a moment when a finger is lifted). They go into 'may'. The pickup's line has to be as narrow as a ringing string makes it and has to last: two looks, near the resonances of the body four (a thump is over by then), one if it is very narrow. Lines without such a pickup line behind them are the body or the stroke itself."""
    import room as rm; from scipy.signal import resample_poly, firwin
    y = resample_poly(d['pcm'].astype(float), 1, 4, window=firwin(2 * 24 * 4 + 1, .94 / 4, window=('kaiser', 9.0))); base = float(d['lead']) + float(d['delay']); T = hz.shape[1]; n = 0; lf = np.log2(d['curvef']); ev = []
    for k in range(int(float(d['lead']) * 50) + 5, T, 5):
        e = int((k * .02 + .02) * rm.R12); eh = int(round((k * .02 + .02 - base) * rm.R12))
        if e > len(y): break
        M = np.abs(rm.look(y, e)); big = M.max(); pk = np.nonzero((M[1:-1] > M[:-2]) & (M[1:-1] >= M[2:]) & (M[1:-1] > 10 ** (level / 20) * big))[0] + 1; pk = [q for q in pk if 60 < q * rm.BN < 1400 and M[q] >= .3 * M[max(0, q - 12):q + 13].max() and M[q] > 2.8 * np.median(np.concatenate([M[max(0, q - 26):max(0, q - 7)], M[q + 8:q + 27]])) and not explained(q * rm.BN, k, hz, may)]
        if not pk: continue
        X = np.array([np.abs(rm.look(H[:, s], eh)) for s in range(6)])
        for q in pk:
            f = q * rm.BN; best = None
            for s in range(6):
                w = X[s, max(1, q - 3):q + 4]; i = max(1, q - 3) + int(np.argmax(w)); v = X[s, i]; wide = max(X[s, i - 5], X[s, i + 5]) / (v + 1e-15)
                if v < X[s, i - 1] or v < X[s, i + 1] or wide > .45: continue
                g = v * 10 ** (np.interp(np.log2(f), lf, d['curve'][s]) / 20) / M[q]
                if g > .35 and (best is None or g > best[0]): best = (g, s, i, wide)
            if best is None: continue
            i = best[2]; l, c_, r = np.log(X[best[1], i - 1:i + 2] + 1e-12); ev.append((k, (i + .5 * (l - r) / (l - 2 * c_ + r)) * rm.BN, best[1], best[3]))
    out = []; left = list(ev)
    while left:         # one tone after the other, the lowest first
        k0, f0, s0, w0 = min(left, key=lambda q: (round(q[1] / 3), q[0])); run = [(k0, f0, s0, w0)]
        for q in sorted(left):
            if q[0] > run[-1][0] and q[0] - run[-1][0] <= 10 and abs(q[1] - run[-1][1]) < max(1.5, .008 * f0): run.append(q)
        left = [q for q in left if q not in run]; body = 98 < f0 < 108.5 or 184 < f0 < 207
        if len(run) < (4 if body else 2) and not (min(q[3] for q in run) < .2 and not body): continue
        f = float(np.median([q[1] for q in run])); c = np.arange(max(0, run[0][0] - 10), min(T, run[-1][0] + 5))
        if any(abs(f - round(f / o) * o) < max(4, .008 * f) and a < c[-1] and e_ > c[0] for a, e_, o in out): continue
        for s in [s0] + list(range(6)):
            if not (may[s, c] > 0).any(): may[s, c] = f; n += len(c); out.append((c[0], c[-1], f)); break
    return n, out
def lasting(d, hz, may, level=-26.0):
    """for sound without pickups: narrow lines of the microphone that no harmonic of the truth explains, that are no steady tone of the room and that last at least four looks (more than a stroke does): somebody or something sounds there, into 'may'"""
    import room as rm; from scipy.signal import resample_poly, firwin
    y = resample_poly(d['pcm'].astype(float), 1, 4, window=firwin(2 * 24 * 4 + 1, .94 / 4, window=('kaiser', 9.0))); T = hz.shape[1]; hum = d['hum'][:, 0] if 'hum' in d and len(d['hum']) else np.array([-99.]); ev = []; n = 0; KK = [k for k in range(int(float(d['lead']) * 50) + 5, T, 5) if int((k * .02 + .02) * rm.R12) <= len(y)]; MM = [np.abs(rm.look(y, int((k * .02 + .02) * rm.R12))) for k in KK]; top = np.percentile([m[40:].max() for m in MM], 90)
    for k, M in zip(KK, MM):
        big = max(M[40:].max(), .05 * top)
        for q in np.nonzero((M[1:-1] > M[:-2]) & (M[1:-1] >= M[2:]) & (M[1:-1] > 10 ** (level / 20) * big))[0] + 1:
            f = q * rm.BN
            if 60 < f < 1400 and M[q] >= .3 * M[max(0, q - 12):q + 13].max() and max(M[q - 5], M[q + 5]) < .45 * M[q] and M[q] > 2.8 * np.median(np.concatenate([M[max(0, q - 26):max(0, q - 7)], M[q + 8:q + 27]])) and np.abs(hum - f).min() > 2 and not explained(f, k, hz, may): ev.append((k, f))
    left = sorted(ev)
    while left:
        run = [left[0]]
        for z in left[1:]:
            if 0 < z[0] - run[-1][0] <= 10 and abs(z[1] - run[-1][1]) < 2.5: run.append(z)
        left = [z for z in left if z not in run]
        if len(run) < 4: continue
        c = np.arange(max(0, run[0][0] - 10), min(T, run[-1][0] + 5))
        for s in range(6):
            if not (may[s, c] > 0).any(): may[s, c] = float(np.median([z[1] for z in run])); n += 1; break
    return n
EDGE = 31.25 * 2.0 ** np.arange(0, 10); W48 = np.hanning(16384)
def power(x, e): return np.abs(np.fft.rfft(x[e - 16384:e] * W48)) ** 2
def octaves(R): return np.array([np.median(R[..., int(u / 2.9297) + 1:int(min(v, 23500) / 2.9297) + 1], -1) for u, v in zip(EDGE[:-1], EDGE[1:])])
def quiet(y, lead):
    """level of the recording's quietest twentieth, octave by octave (as mean power of a steady noise)"""
    n = int(lead * 48000); return np.percentile(octaves(np.array([power(y, e) for e in range(n + 16384 + 2400, len(y), 4800)])), 5, axis=1) / .69 * 1.17
def relevel(y, lead, hum, seed, want):
    """brings the quiet in front, octave by octave, to the wanted level (the first estimate, per frequency, is too high where strings ring most of the time). Hum in it stays as it is"""
    n = int(lead * 48000)
    if not n: return y
    g = np.random.default_rng(seed + 1); t = np.arange(n) / 48000; h = np.zeros(n)
    for f, a in hum: h += a * np.cos(2 * np.pi * f * t + g.uniform(0, 6.28))
    q = y[:n] - h; A = octaves(np.mean([power(q, e) for e in range(16384, n + 1, 4000)], 0)) / .93; f = np.fft.rfftfreq(n, 1 / 48000); y = y.copy(); y[:n] = np.fft.irfft(np.fft.rfft(q) * 10 ** (np.interp(np.log2(np.maximum(f, 1)), np.log2(np.sqrt(EDGE[:-1] * EDGE[1:])), np.clip(10 * np.log10(want / A), -45, 12)) / 20), n) + h; return y
def main(src, out, name, prefix, who='012345', cache=None):
    F = sorted(f for f in os.listdir(src) if f.endswith('.npz') and (prefix != 'gs' or f[1] in who)); gs = prefix == 'gs'; os.makedirs(out, exist_ok=True); pcm = open(f'{out}/{name}.f32', 'wb'); jobs = open(f'{out}/{name}.jobs', 'w', newline='\n'); J = []; D = {}; off = 0; bands = [(86, 118), (176, 218)] if gs else []; tot = dict(strokes=0, added=0, clips=0); Q = {}
    for f in F: d = np.load(f'{src}/{f}'); Q[f] = quiet(d['pcm'].astype(np.float64), float(d['lead']))
    # a clip in which the guitar never rests has no quiet moment of its own: what is more than 3 dB above the quietest clip of the same player (same room, same microphone) is guitar, not room
    if gs: low = {p: np.min([Q[f] for f in F if f[:2] == p], 0) for p in {f[:2] for f in F}}; Q = {f: np.minimum(Q[f], 2 * low[f[:2]]) for f in F}
    for f in F:
        d = np.load(f'{src}/{f}'); b = f[:-4]; j = json.loads(str(d['js'])); y = relevel(d['pcm'].astype(np.float64), float(d['lead']), d['hum'] if 'hum' in d else [], zlib.crc32((b if gs else b.replace('_', '/', 1)).encode()), Q[f]); c = np.cumsum(np.concatenate([[0], y ** 2])); n = len(y); loud = np.sqrt((c[16384:] - c[:-16384]).max() / 16384); g = 10 ** (-25 / 20) / loud; pk = np.abs(y).max() * g
        if pk > .98: g *= .98 / pk
        G = np.arange(d['hz'].shape[1]) * .02; d = dict(d); hz, may = d['hz'], d['may']
        for z in j['tones'] if gs else []:       # annotated, but not (or not all the time) vouched for: may be there. Where I read another note than the annotation, its note may be there too
            if z['ann'] is None: continue
            a, e, p = z['ann']; c = (G >= a) & (G <= e + .1); s = z['s']; may[s, c & (hz[s] == 0) & (may[s] == 0)] = z['med'] if z['sure'] else p
            if abs(cents(z['med'], p)) > 60:
                for q in [x for x in range(6) if x != s]:
                    if not (may[q, c] > 0).any(): may[q, c] = p; break
        if gs: tot['unlisted'] = tot.get('unlisted', 0) + unlisted(d, np.load(f'{cache or os.path.dirname(os.path.abspath(src))}/{f}')['hex'].astype(float), hz, may)[0] * .02
        if not gs: tot['lasting'] = tot.get('lasting', 0) + lasting(d, hz, may)
        hz, may, body, left, added = finish(d, bands)
        T = hz.shape[1]; assert T == int(np.ceil(n / 960)) and np.isfinite(hz).all() and np.isfinite(may).all()
        if gs: p, r = b.split('_')[:2]; id_ = f'gs{p}_' + r.replace('#', 's'); fam = re.match('[A-Za-z]+', r).group(); inst = f'gs{p}'
        else: p, r = b.split('_', 1); id_ = f'tech{p}_{r}'; fam = r.split('_')[-1]; inst = f'tech{p}'
        V = [dict(q=v['q'], at=v['at'], stop=v['stop'], src=v['src']) for v in j['voices']]; pcm.write((y * g).astype('<f4').tobytes()); jobs.write(f'{id_} 0 1 48000 {off} {n} 1 1 440.0000\n'); off += n; J.append(dict(id=id_, kind='real', family=fam, inst=inst, noise='', note='', lead=float(d['lead']), hum=[round(float(h), 2) for h in d['hum'][:, 0]] if 'hum' in d else [], gain=round(float(20 * np.log10(g)), 2), voices=V)); tot['strokes'] += len(V); tot['added'] += added; tot['clips'] += 1
        for k, v in dict(hz=hz, level=(d['level'] + 20 * np.log10(g)).astype(np.float32), seen=np.where(hz > 0, d['seen'], 0).astype(np.int16), own=np.where(hz > 0, d['own'], 0).astype(np.int16), may=np.where((may > 0) & (np.abs(cents(may, hz)) > 1), may, 0).astype(np.float32), now=np.where(hz > 0, d['now'], 0).astype(np.float32), body=body).items(): D[f'{id_}/{k}'] = v
    pcm.close(); jobs.close(); json.dump(J, open(f'{out}/{name}.json', 'w')); np.savez_compressed(f'{out}/{name}.npz', **D); print(name, tot, round(off / 48000, 1), 's')
if __name__ == '__main__': main(*sys.argv[1:])

"""Independent pitch-over-time measurement of original recordings (no engine output is used).
Each partial is followed by its own phase; the common movement of the partials is the string's movement."""
import json, numpy as np, soundfile as sf
from scipy.signal import oaconvolve
from concurrent.futures import ProcessPoolExecutor
from ..recordings import file_of, of

HOP = 0.01
POOL = {'plucks': ('ClassicalGuitar', 'ElectricGuitar', 'ElectricBass', 'Ukulele'), 'kw': None, 'iowa': ('Piano', 'CelloArco', 'DoubleBassArco', 'DoubleBassPizz', 'CelloPizz'),
        'meta': None, 'vcsl': ('DanTranh', 'Harpsichord', 'Strumstick', 'PsalteryPluck', 'PsalteryArco'), 'vsco2': ('Harp', 'CelloPizz', 'DoubleBassPizz')}
def wmed(v, w):
    o = np.argsort(v); c = np.cumsum(w[o]); return v[o][np.searchsorted(c, c[-1] / 2)]
def head(path, seconds=7.0):
    with sf.SoundFile(path) as f: x = f.read(int(seconds * f.samplerate), dtype='float64', always_2d=True)[:, 0]; sr = f.samplerate
    e = np.sqrt(oaconvolve(x * x, np.ones(sr // 200) / (sr // 200), 'same').clip(0)); on = int(np.argmax(e > .1 * e.max())); return x, sr, on
def measure(path, midi):
    x, sr, on = head(path); y = x[on:]; nom = 440 * 2 ** ((midi - 69) / 12)
    if len(y) < .8 * sr: return None
    seg = y[int(.08 * sr):int(1.6 * sr)]; N = 1 << int(np.ceil(np.log2(8 * len(seg)))); P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); hz = sr / N
    offs, parts = [], []; guess = None
    for k in range(1, 13):
        fk = k * nom
        if fk > min(6500, .42 * sr): break
        wide = 90 if guess is None else 22 + 2 * k; c = 0 if guess is None else guess
        lo, hi = int(fk * 2 ** ((c - wide) / 1200) / hz), int(fk * 2 ** ((c + wide) / 1200) / hz) + 2; j = lo + int(P[lo:hi].argmax())
        if j in (lo, hi - 1): continue
        o = 1200 * np.log2(j * hz / fk); parts.append((k, j * hz, P[j])); offs.append(o)
        good = [q for q in range(len(parts)) if parts[q][2] > .02 * max(p[2] for p in parts)]
        if good: guess = float(np.median([offs[q] for q in good][-3:]))
    if len(parts) < 2: return None
    top = max(p[2] for p in parts); parts = [p for p in parts if p[2] > .006 * top]
    T = max(.10, 6.0 / nom); L = int(T * sr) | 1; w = np.hanning(L); w /= w.sum(); h = int(HOP * sr); n = np.arange(len(y)); O, M = [], []
    for k, f, _ in parts:
        z = oaconvolve(y * np.exp(-2j * np.pi * f / sr * n), w, 'same')[::h]; d = np.angle(z[2:] * np.conj(z[:-2])) / (2 * np.pi * 2 * h / sr)
        O.append(1200 * np.log2(np.maximum(1e-3, (f + d) / (k * nom)))); M.append(2 * np.abs(z[1:-1]))
    O, M = np.array(O), np.array(M); t = (np.arange(O.shape[1]) + 1) * h / sr; mx = M.max(0); V = (M > .03 * mx) & (np.abs(O - np.median(O, 1, keepdims=True)) < 60); V[:, t <= max(.12, T / 2)] = False
    level = 20 * np.log10(np.sqrt((M ** 2).sum(0)) / np.sqrt((M ** 2).sum(0)).max() + 1e-9); G = M ** .5
    # o_k(t) = b_k + a(t): each partial has its own fixed offset, the string's movement is common to all. Solved together,
    # so a partial that dies early cannot shift the reference.
    b = np.array([np.median(O[k][V[k]]) if V[k].sum() > 10 else np.nan for k in range(len(parts))]); V &= ~np.isnan(b)[:, None]; b = np.nan_to_num(b); a = np.zeros(len(t))
    if not V.any(): return None
    for it in range(60):
        r = O - a - b[:, None]; w = G * V / (1 + (r / 1.0) ** 2); sk = w.sum(1); nb = np.where(sk > 0, (w * (O - a)).sum(1) / np.maximum(sk, 1e-12), b); step = np.abs(nb - b).max(); b = nb
        r = O - a - b[:, None]; w = G * V / (1 + (r / 1.0) ** 2); st = w.sum(0); na = np.where(st > 0, (w * (O - b[:, None])).sum(0) / np.maximum(st, 1e-12), a); a = na; c = np.median(a[st > 0]); a = a - c; b = b + c
        if it > 8 and step < .003: break
    ref = np.where(V.sum(1) > 10, b, np.nan); a = np.where((V.sum(0) >= 2), a, np.nan); q = np.full(len(t), np.nan)
    for i in np.flatnonzero(~np.isnan(a)): g = V[:, i]; q[i] = wmed(np.abs(O[g, i] - b[g] - a[i]), G[g, i])
    ok = ~np.isnan(a) & (level > -36); end = len(t)
    bad = np.flatnonzero(~ok & (t > .15))
    for i in bad:
        if (~ok[i:i + 12]).sum() > 6: end = i; break
    return dict(sr=sr, onset=on, t=t, a=a, q=q, usable=float(t[end - 1]) if end > 1 else 0.0, partials=[(k, round(float(r), 2), round(float(20 * np.log10(p / top)), 1)) for (k, _, p), r in zip(parts, ref)])
def one(j):
    try: return j, measure(j['file'], j['midi'])
    except Exception as e: return j, str(e)
def make(out, processes):
    """measures every string recording that may be used; writes truth.json and truth.npz"""
    jobs = []
    for b, want in POOL.items():
        for r in of(b):
            if b in ('meta', 'iowa') and r['instrument'] in ('FeltUpright', 'Piano') and (int(r['midi']) * 7 + len(r['id']) + int(r['sha256'][:2], 16)) % 3: continue
            if (want is None or r['instrument'] in want) and 28 <= int(r['midi']) <= 88: jobs.append(dict(id=r['id'], inst=r['instrument'], midi=int(r['midi']), dyn=r['dynamic'], file=str(file_of(r))))
    with ProcessPoolExecutor(processes) as p: res = list(p.map(one, jobs, chunksize=8))
    keep, arr = [], {}
    for j, m in res:
        if not isinstance(m, dict): continue
        u = (m['t'] > .25) & (m['t'] < m['usable'])
        if u.sum() < 20: continue
        j.update(sr=m['sr'], onset=m['onset'], usable=round(m['usable'], 2), spread=round(float(np.nanmedian(m['q'][u])), 3), move=round(float(np.nanpercentile(m['a'][u], 95) - np.nanpercentile(m['a'][u], 5)), 2), partials=m['partials']); keep.append(j); arr[j['id']] = np.stack([m['t'], m['a'], m['q']])
    json.dump(keep, open(out / 'drift.json', 'w')); np.savez(out / 'drift.npz', **arr)
    print('measured', len(keep), 'of', len(jobs), 'recordings')

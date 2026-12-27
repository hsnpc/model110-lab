"""Tuning tests made from real recordings. The recording is replayed at a changing speed, so the added pitch movement is known exactly;
the recording's own small drift was measured beforehand from its partials (drift.py).
T1 one pluck, one turn | T2 replucked while turning (other takes of the same note) | T3 rough: stick-slip turns, replucks, other strings ringing | T4 two takes beating, nothing turned"""
import collections, functools, json, numpy as np, soundfile as sf
from fractions import Fraction
from scipy.signal import resample_poly
from scipy.ndimage import map_coordinates, spline_filter1d
from concurrent.futures import ProcessPoolExecutor
from .. import paths
from . import drift
from .drift import wmed

W = paths.DATA / 'mono/sets'
SR, UP = 48000, 4
@functools.cache
def Z(): return dict(np.load(W / 'drift.npz'))
def smooth(i):
    t, a, q = Z()[i]; g = ~np.isnan(a); a = np.interp(t, t[g], a[g]); k = np.hanning(9); k /= k.sum(); m = np.array([np.median(a[max(0, n - 2):n + 3]) for n in range(len(a))]); return t, np.convolve(np.pad(m, 4, 'edge'), k, 'valid')
GROUP = {'ClassicalGuitar': 'guitar', 'ElectricGuitar': 'e-guitar', 'ElectricBass': 'bass', 'Ukulele': 'ukulele', 'Harp': 'harp', 'Piano': 'piano', 'FeltUpright': 'piano', 'KawaiUpright': 'piano', 'Harpsichord': 'harpsichord', 'Strumstick': 'folk', 'DanTranh': 'folk', 'PsalteryPluck': 'folk', 'PsalteryArco': 'bowed', 'CelloArco': 'bowed', 'DoubleBassArco': 'bowed', 'CelloPizz': 'pizz', 'DoubleBassPizz': 'pizz'}
@functools.cache
def recordings():
    """those whose pitch can be trusted, by kind of instrument, instrument and note"""
    notes, good = collections.defaultdict(list), 0
    for j in json.load(open(W / 'drift.json')):
        t, a = smooth(j['id']); r = Z()[j['id']][1]; u = (t > .25) & (t < j['usable']); j['jit'] = float(np.nanstd((r - a)[u])); j['partials'] = [p for p in j['partials'] if not np.isnan(p[1])]; j['base'] = 99 if not j['partials'] else wmed(np.array([p[1] for p in j['partials']]), np.array([10 ** (p[2] / 40) for p in j['partials']]))
        if j['spread'] < .8 and j['jit'] < .4 and abs(j['base']) < 60 and len(j['partials']) >= 3: notes[GROUP[j['inst']], j['inst'], j['midi']].append(j)
    return notes
def takeoff(a, b):
    """Constant pitch difference of take b against take a, from the partials both have."""
    x, y = {p[0]: p for p in a['partials']}, {p[0]: p for p in b['partials']}; k = [n for n in x if n in y]
    return wmed(np.array([y[n][1] - x[n][1] for n in k]), np.array([10 ** (min(x[n][2], y[n][2]) / 40) for n in k])) if k else None
_c = {}
def source(j):
    if j['id'] not in _c:
        if len(_c) > 10: _c.clear()
        with sf.SoundFile(j['file']) as f: x = f.read(int(7 * f.samplerate), dtype='float64', always_2d=True)[:, 0]
        x = x[max(0, j['onset'] - int(.02 * j['sr'])):]; pre = min(j['onset'], int(.02 * j['sr'])) / j['sr']; q = Fraction(SR * UP, j['sr']); y = resample_poly(x, q.numerator, q.denominator)
        _c[j['id']] = (spline_filter1d(y, order=3), pre)
    return _c[j['id']]
def play(out, truth, j, at, stop, curve, gain, const, fade=.03, skip=0.0):
    """Replay recording j from output second `at` to `stop` with pitch curve(t) cents added."""
    y, pre = source(j); i0 = int(round((at - (pre if not skip else 0)) * SR)); n = min(len(out), int(stop * SR)) - i0; t = (i0 + np.arange(n)) / SR; speed = 2 ** (curve(t) / 1200)
    s = np.concatenate([[0], np.cumsum(speed[:-1])]) / SR + skip + (pre if skip else 0); v = map_coordinates(y, [s * SR * UP], order=3, prefilter=False, mode='constant'); e = np.ones(n)
    f = int(fade * SR); e[-f:] *= np.linspace(1, 0, f) if stop * SR < len(out) else 1
    if skip: h = int(.05 * SR); e[:h] *= np.linspace(0, 1, h)
    out[i0:i0 + n] += gain * v * e
    if truth is not None:
        ts, a = smooth(j['id']); g = np.arange(len(truth)) * .01; m = (g >= at) & (g < stop); truth[m] = curve(g[m]) + const + np.interp(np.interp(g[m], t, s) - pre, ts, a)
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-30)
def make(job):
    notes = recordings(); kind, idx = job; g = np.random.default_rng([int(kind[1]), idx]); u = g.uniform; size = {'T1': (2, 4, 8, 15, 30), 'T2': (2, 4, 8, 15, 30), 'T3': (1, 3, 6, 12, 25), 'T4': (0,)}[kind][idx % 5 if kind != 'T4' else 0]; on = .6
    move = size * u(.85, 1.15) * (1 if u() < .5 else -1); d0 = float(np.clip(-move * u(.3, 1) + u(-4, 4), -42, 42)); starts = [on]; steps = []; t0 = on + 1.1
    if kind in ('T1', 'T2'): t1 = t0 + u(.25, 1.2); total = t1 + 1.5; curve = lambda t: d0 + move * ((v := np.clip((t - t0) / (t1 - t0), 0, 1)) - np.sin(2 * np.pi * v) / (2 * np.pi) * .8)
    elif kind == 'T3':
        k = int(g.integers(1, 5)); at = t0
        for n in range(k): d = u(.06, .45); steps.append((at, d, u(.4, 1))); at += d + (u(.12, .55) if n < k - 1 else 0)
        t1 = at; total = t1 + 1.6; S = sum(s[2] for s in steps)
        def curve(t):
            y = np.full(np.shape(t), d0)
            for a, d, w in steps: v = np.clip((t - a) / d, 0, 1); y = y + move * w / S * v * v * (3 - 2 * v)
            return y
    else: t1 = t0 = on + .7; total = 4.6; curve = lambda t: np.zeros(np.shape(t))
    if kind == 'T2' or (kind == 'T3' and u() < .75):
        p = on
        while (p := p + (u(.7, 1.1) if kind == 'T2' else u(.6, 1.6))) < total - (.4 if kind == 'T2' else .5): starts.append(p)
    need = max(b - a for a, b in zip(starts, starts[1:] + [total])) * 1.03 + .05; pool = collections.defaultdict(list)
    for key, js in notes.items():
        good = [j for j in js if j['usable'] >= need]
        if good and 28 <= key[2] <= 84 and (kind != 'T4' or len(good) > 1 or True): pool[key[0]].append((key, good))
    grp = sorted(pool)[int(g.integers(len(pool)))]; key, good = pool[grp][int(g.integers(len(pool[grp])))]; first = good[int(g.integers(len(good)))]; nom = 440 * 2 ** ((key[2] - 69) / 12)
    N = int(total * SR); x = np.zeros(N); truth = np.full(int(total * 100) + 1, np.nan); shift = -first['base']; det = ratio = 0.0
    if kind != 'T4':
        for n, a in enumerate(starts):
            j = first if n == 0 else good[int(g.integers(len(good)))]; c = 0.0 if j is first else takeoff(first, j)
            if c is None or abs(c) > 8: j, c = first, 0.0
            stop = starts[n + 1] if n + 1 < len(starts) else total; z = np.zeros(N); tr = np.full(len(truth), np.nan); play(z, tr, j, a, stop, lambda t: curve(t) + shift, 1.0, c); m = ~np.isnan(tr); truth[m] = tr[m] + 0
            w = z[int((a + .05) * SR):int((a + .4) * SR)]; x += z / rms(w) * 10 ** (u(-3, 3) / 20)
        if kind == 'T3':
            for _ in range(int(g.integers(2, 6))):
                iv = int(g.choice([-12, -9, -7, -5, -4, 3, 4, 5, 7, 9, 12, 16, 19])); o = [j for (gr, ins, m), js in notes.items() if gr == grp and ins == key[1] and m == key[2] + iv for j in js if j['usable'] > 1]
                if not o: continue
                j = o[int(g.integers(len(o)))]; z = np.zeros(N); play(z, None, j, .02, total, lambda t, c=u(-12, 12): np.full(np.shape(t), c), 1.0, 0, skip=.3); x += z / rms(z[int(on * SR):int((on + .4) * SR)]) * 10 ** (u(-40, -24) / 20)
    else:
        det, ratio = u(.6, 5) * (1 if u() < .5 else -1), u(.35, .97); j2 = good[int(g.integers(len(good)))]; c = takeoff(first, j2) if j2 is not first else 0.0
        if c is None: j2, c = first, 0.0
        for j, extra, w in ((first, 0.0, 1.0), (j2, det - c, ratio)):
            z = np.zeros(N); tr = np.full(len(truth), np.nan); play(z, tr, j, on, total, lambda t, e=extra: np.full(np.shape(t), shift + e), 1.0, c if j is j2 else 0.0); x += w * z / rms(z[int((on + .05) * SR):int((on + .4) * SR)]); truth = tr if w == 1.0 else truth
    x = x * 10 ** (u(-34, -18) / 20) + g.standard_normal(N) * 10 ** (u(-84, -70) / 20); x = np.clip(np.round(x * 32768) / 32768, -1, 1)
    return dict(id=f'{kind}_{idx}', kind=kind, group=grp, inst=key[1], midi=key[2], nom=nom, size=size, t0=t0, t1=t1, total=total, starts=starts, det=det, ratio=ratio, src=first['id']), x.astype('<f4'), truth.astype('f4')
def make_set(name='tune', spec=(('T1', 100, 400), ('T2', 100, 250), ('T3', 100, 260), ('T4', 100, 200))):
    W.mkdir(parents=True, exist_ok=True)
    if not (W / 'drift.npz').exists(): drift.make(W, paths.JOBS)
    jobs, off, meta, T = [(k, i) for k, a, b in spec for i in range(a, b)], 0, [], {}
    with ProcessPoolExecutor(paths.JOBS) as p, open(W / f'{name}.f32', 'wb') as pcm, open(W / f'{name}.jobs', 'w', newline='\n') as jf:
        for m, x, tr in p.map(make, jobs, chunksize=4):
            x.tofile(pcm); jf.write(f"{m['id']} {(int(m['id'].split('_')[1]) // 5) % 2} 0 {SR} {off} {len(x)}\n"); off += len(x); meta.append(m); T[m['id']] = tr
    json.dump(meta, open(W / f'{name}.json', 'w')); np.savez(W / f'{name}.truth.npz', **T); print(f'{name}: {len(meta)} clips')

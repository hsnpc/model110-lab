"""The test sets for Mono, made of the public recordings (docs/mono-tests.md says what each is for).

    python -m lab.mono make [set ...]

A set <name> lies in DATA/mono/sets: <name>.f32 (all clips one after another, float32), <name>.jobs (a line for each clip:
id strong mic rate offset count; strong: noise setting, mic 1: through the app's microphone path) and <name>.json (what really
sounds, and when). The same seeds give the same bytes everywhere. True pitches come from the sound or from how it was made,
never from an engine."""
import collections, json, re
from fractions import Fraction
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.ndimage import map_coordinates
from scipy.signal import resample_poly
from .. import paths
from ..recordings import CATALOG, clip, file_of, of

SR = 48000
OUT = paths.DATA / 'mono/sets'
HERE = Path(__file__).resolve().parent
OPEN = [40, 45, 50, 55, 59, 64]
hertz = lambda midi: 440 * 2 ** ((midi - 69) / 12)
strength = lambda s: np.sqrt(np.mean(s ** 2) + 1e-20)


class Set:
    """Collects clips and writes the three files."""

    def __init__(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        self.name, self.offset, self.count, self.truth, self.jobs = name, 0, 0, {}, []
        self.pcm = open(OUT / f'{name}.f32', 'wb')

    def add(self, id, x, truth, strong=0, mic=0, rate=SR, cut=True):
        (x.clip(-1, 1) if cut else x).astype('<f4').tofile(self.pcm)
        self.jobs.append(f'{id} {strong} {mic} {rate} {self.offset} {len(x)}')
        self.offset += len(x)
        self.count += 1
        self.truth[id] = truth

    def close(self):
        self.pcm.close()
        (OUT / f'{self.name}.jobs').write_text('\n'.join(self.jobs) + '\n', newline='\n')
        (OUT / f'{self.name}.json').write_text(json.dumps(self.truth))
        print(f'{self.name}: {self.count} clips')


# ---- the 3,247 single notes ----

# What sounds in each: hertz, and a factor where a second answer is right too (0: none). Measured, see docs/mono-tests.md.
SOUNDS = {a: (float(b), float(c)) for a, b, c in (l.split() for l in open(HERE / 'truth.txt'))}


def native(out=None):
    """every note at its own sample rate and level; truth: hertz, second answer, when it begins, how long it can be heard"""
    s = Set('native')
    for i, c in CATALOG.items():
        x, sr = sf.read(clip(i))
        s.add(i, x, [*SOUNDS[i], int(c['onset_clip_sample']) / int(c['sr']), float(c['available_ms']) / 1000], rate=sr, cut=False)
    s.close()


def dawn():
    """notes that sound already when listening begins: held ones, from 0.85 s into the clip"""
    s = Set('dawn')
    for l in open(HERE / 'dawn.txt'):
        id, seconds = l.split()
        x, sr = sf.read(clip(id))
        a = int(.85 * sr)
        s.add(id, x[a:a + int(round(float(seconds) * sr))], SOUNDS[id][0], rate=sr, cut=False)
    s.close()


# ---- strings plucked while others ring ----

def pitch(x, near):
    """pitch of a recorded string from its first six harmonics"""
    n = min(len(x), int(1.2 * SR))
    w = x[int(.08 * SR):n]
    N = 1 << 19
    p = np.abs(np.fft.rfft(w * np.hanning(len(w)), N))
    v, a = [], []
    for k in range(1, 7):
        c = near * k
        lo, hi = int(c * 2 ** (-60 / 1200) * N / SR), int(c * 2 ** (60 / 1200) * N / SR) + 1
        j = lo + int(p[lo:hi].argmax())
        v.append(1200 * np.log2(j * SR / N / c))
        a.append(p[j])
    v, a = np.array(v), np.array(a)
    o = np.argsort(v)
    c = np.cumsum(a[o])
    return near * 2 ** (v[o][np.searchsorted(c, c[-1] / 2)] / 1200)


class Strings:
    """Recorded strings in three fixed detunings each, and how high they really are."""

    def __init__(self, whole):
        self.whole, self.sound, self.high = whole, {}, {}

    def get(self, r, cents):
        k = (r['id'], int(np.clip((cents + 12) // 8, 0, 2)))
        if k not in self.sound:
            self.sound[k] = self._read(r, (-9, 1, 10)[k[1]] if cents else 0)
        return self.sound[k]

    def pitch(self, x, midi):
        if id(x) not in self.high:
            self.high[id(x)] = pitch(x, hertz(midi))
        return self.high[id(x)]

    def _read(self, r, cents):
        if self.whole:
            x, sr = sf.read(file_of(r), always_2d=True)
            x = x[:, 0][:int(4 * sr)]
        else:
            with sf.SoundFile(file_of(r)) as h:
                sr = h.samplerate
                h.seek(int(float(r['start_s'] or 0) * sr))
                x = h.read(int((float(r['end_s']) - float(r['start_s'])) * sr) if r['end_s'] else int(4 * sr), dtype='float64', always_2d=True)[:, 0]
        q = Fraction(SR / sr / 2 ** (cents / 1200)).limit_denominator(400)
        x = resample_poly(x, q.numerator, q.denominator)
        e = np.sqrt(np.convolve(x * x, np.ones(240) / 240, 'same'))
        return x[max(0, int(np.argmax(e > .1 * e.max())) - 120):]


def _guitars():
    G = {}
    for r in of('plucks'):
        if int(r['midi']) in OPEN and r['instrument'] in ('ClassicalGuitar', 'ElectricGuitar'):
            G.setdefault((r['instrument'], r['dynamic']), {}).setdefault(int(r['midi']), []).append(r)
    return G


def _ringing(name, G, seed, strings):
    """One string plucked at 1.3 s while all others ring, 12 to 36 dB softer or not at all; truth: its hertz, the others', how loud they are."""
    s, rng, pluck, n = Set(name), np.random.default_rng(seed), 1.3, int(3.1 * SR)
    a = int(pluck * SR)
    for g in G:
        notes = sorted(G[g]) if name == 'fresh' else OPEN
        for y in notes:
            for lev in (None, -36, -30, -24, -18, -12):
                for rep in range(8):
                    pick = {m: G[g][m][rng.integers(len(G[g][m]))] for m in notes}
                    x, f = np.zeros(n), {}
                    q = strings.get(pick[y], rng.uniform(-12, 12) or 1)
                    f[y] = strings.pitch(q, y)
                    q = q[:n - a]
                    x[a:a + len(q)] = q
                    x /= np.sqrt(np.mean(x[a + 960:a + 5760] ** 2))
                    for m in notes:
                        if m == y or lev is None:
                            continue
                        q = strings.get(pick[m], rng.uniform(-12, 12) or 1)
                        f[m] = strings.pitch(q, m)
                        b = int(rng.uniform(.15, .9) * SR)
                        z = np.zeros(n)
                        q = q[:n - b]
                        z[b:b + len(q)] = q
                        x += z / np.sqrt(np.mean(z[a - 4800:a] ** 2) + 1e-20) * 10 ** ((lev + rng.uniform(-4, 4)) / 20)
                    x = x * 10 ** (rng.uniform(-34, -20) / 20) + rng.standard_normal(n) * 10 ** (rng.uniform(-80, -70) / 20)
                    s.add(f'{g[0][:1]}{g[1][:1]}_{y}_{lev}_{rep}', x, [pluck, f[y], [f[m] for m in f if m != y], lev], strong=rep % 2)
    s.close()


def strings():
    G, S = _guitars(), Strings(True)
    for g in G.values():
        for takes in g.values():
            S.get(takes[0], 0)          # as when the set was first made: the middle detuning of the first takes is 0 cents instead of 1
    _ringing('strings', {g: G[g] for g in G if all(m in G[g] for m in OPEN)}, 7, S)


def fresh():
    """the same with a guitar and a ukulele that nothing was ever chosen with"""
    opens, G = {'Guitar': OPEN, 'Ukulele': [60, 64, 67, 69]}, {}
    for r in of('iowaplus', 'plucks'):
        if r['instrument'] in opens and int(r['midi']) in opens[r['instrument']]:
            G.setdefault((r['instrument'], 'all'), {}).setdefault(int(r['midi']), []).append(r)
    _ringing('fresh', G, 77, Strings(False))


def seq():
    """one string after another, about equally loud"""
    s, G, S, rng, n, a = Set('seq'), _guitars(), Strings(True), np.random.default_rng(21), int(2.8 * SR), int(1.3 * SR)
    for g in [g for g in G if all(m in G[g] for m in OPEN)]:
        for first in OPEN:
            for y in OPEN:
                if y == first:
                    continue
                for rep in range(2):
                    x, f = np.zeros(n), {}
                    for m, at in ((y, a), (first, int(rng.uniform(.25, .6) * SR))):
                        q = S.get(G[g][m][rng.integers(len(G[g][m]))], (-9, 1, 10)[rng.integers(3)])
                        f[m] = S.pitch(q, m)
                        q = q[:n - at]
                        x[at:at + len(q)] += q / np.sqrt(np.mean(q[960:5760] ** 2)) * 10 ** (rng.uniform(-3, 3) / 20)
                    x = x * 10 ** (rng.uniform(-40, -26) / 20) + rng.standard_normal(n) * 10 ** (rng.uniform(-84, -76) / 20)
                    s.add(f'{g[0][:1]}{g[1][:1]}_{first}_{y}_{rep}', x, [1.3, f[y], [f[first]], 'mic' if rep % 2 else 'direct'], strong=rep % 2, mic=rep % 2)
    s.close()


# ---- another note without a pluck ----

def slide():
    """one ringing string: slides of one to three semitones, and a finger laid on its middle (touch12)"""
    s, rng, n = Set('slide'), np.random.default_rng(8), 0
    R = [r for r in of('plucks') if r['instrument'] in ('ElectricGuitar', 'ClassicalGuitar') and 40 <= int(r['midi']) <= 64]

    def finish(x):
        z = np.concatenate([np.zeros(int(.5 * SR)), x]) * 10 ** (rng.uniform(-36, -26) / 20)
        return z + rng.standard_normal(len(z)) * 10 ** (rng.uniform(-80, -66) / 20)

    for r in rng.permutation(R)[:60]:
        x, sr = sf.read(file_of(r), always_2d=True)
        q = Fraction(SR, sr).limit_denominator(400)
        x = resample_poly(x[:, 0], q.numerator, q.denominator)
        e = np.sqrt(np.convolve(x * x, np.ones(240) / 240, 'same'))
        x = x[max(0, int(np.argmax(e > .1 * e.max())) - 120):]
        x = x / np.sqrt(np.mean(x[960:9600] ** 2))
        if len(x) < 3.6 * SR:
            continue
        N = 1 << 19
        w = x[4000:52000]
        p, c, v = np.abs(np.fft.rfft(w * np.hanning(len(w)), N)), hertz(int(r['midi'])), []
        for k in (1, 2, 3):
            a, b = int(k * c * .97 * N / SR), int(k * c * 1.03 * N / SR)
            j = a + int(p[a:b].argmax())
            v.append((p[j], j * SR / N / k))
        f, t1, L = max(v)[1], rng.uniform(.8, 1.5), int(2.6 * SR)
        t = np.arange(L) / SR
        if n < 36:
            st, d = int(rng.choice([-3, -2, -1, 1, 2, 3])), float(rng.choice([.03, .06, .1]))
            pos = np.cumsum(2 ** (st * np.clip((t - t1) / d, 0, 1) / 12))
            if pos[-1] > len(x) - 4:
                continue
            s.add(f'slide_{n}', finish(map_coordinates(x, [pos], order=3)), [[.5, f], [.5 + t1 + d, f * 2 ** (st / 12)]], strong=n % 2, mic=1)
        elif n < 56:
            T, idx, g = SR / f / 2, np.arange(L, dtype=float), np.clip((t - t1) / .03, 0, 1)
            y = x[:L] * (1 - g / 2) + map_coordinates(x, [idx + T], order=3) * g / 2
            s.add(f'touch12_{n}', finish(y), [[.5, f], [.5 + t1 + .03, 2 * f]], strong=n % 2, mic=1)
        else:
            continue
        n += 1
    s.close()


def legato():
    """one held note slurred into the next by the same instrument"""
    s, rng, G, C, n = Set('legato'), np.random.default_rng(3), {}, {}, 0
    for i, r in CATALOG.items():
        if re.search(r'flute|sax|clar|oboe|bassoon|horn|trump|tromb|tuba|arco|sus|organ|violin|viola|cello', i) and not re.search(r'trem|spic|pizz|stac', i) \
                and float(r['available_ms']) >= 1200 and 40 <= int(r['midi']) <= 88:
            G.setdefault(re.sub(r'_[a-g][sb]?\d+$|_\d{2,3}(_.*)?$', '', i), []).append((int(r['midi']), i))

    def load(i):
        if i not in C:
            x, sr = sf.read(clip(i))
            x = x if x.ndim == 1 else x[:, 0]
            q = Fraction(SR, sr).limit_denominator(400)
            C[i] = resample_poly(x, q.numerator, q.denominator)[int(int(CATALOG[i]['onset_clip_sample']) / int(CATALOG[i]['sr']) * SR):]
        return C[i]

    e = lambda q: np.sqrt(np.mean(q ** 2))
    keys = sorted(k for k, v in G.items() if len(v) >= 3)
    for _ in range(400):
        v = G[keys[rng.integers(len(keys))]]
        a, b = v[rng.integers(len(v))], v[rng.integers(len(v))]
        if not 1 <= abs(a[0] - b[0]) <= 7:
            continue
        x, y, L = load(a[1]), load(b[1]), int(1.05 * SR)
        if len(x) < L or len(y) < L + int(.15 * SR):
            continue
        y, h = y[int(.15 * SR):], int(rng.choice([.03, .06, .1]) * SR)
        p, q, w = x[:L] / e(x[int(.3 * SR):L]), y[:L] / e(y[:L]), np.linspace(0, 1, h)
        z = np.concatenate([p[:-h], p[-h:] * np.sqrt(1 - w) + q[:h] * np.sqrt(w), q[h:]])
        room = int(.5 * SR)
        z = np.concatenate([np.zeros(room), z]) * 10 ** (rng.uniform(-38, -26) / 20)
        z += rng.standard_normal(len(z)) * 10 ** (rng.uniform(-78, -62) / 20)
        s.add(f'leg_{n}', z, [[.5, hertz(a[0])], [(room + L - h / 2) / SR, hertz(b[0])]], strong=n % 2, mic=1)
        n += 1
        if n >= 72:
            break
    s.close()


# ---- struck again after tuning, tuned quickly, a soft high note over a low one ----

def _note(i):
    """a single note at 48 kHz from 20 ms before it begins, and where it begins"""
    x, sr = sf.read(clip(i))
    x = x if x.ndim == 1 else x[:, 0]
    q = Fraction(SR, sr).limit_denominator(400)
    x = resample_poly(x, q.numerator, q.denominator)
    on = int(int(CATALOG[i]['onset_clip_sample']) / int(CATALOG[i]['sr']) * SR)
    return x[max(0, on - 960):], on - max(0, on - 960)


def _speed(x, ratio):
    """x played at this speed, one ratio for every sample that comes out"""
    p = np.concatenate([[0], np.cumsum(ratio)[:-1]])
    k = p.astype(int)
    ok = k + 2 < len(x)
    k = k[ok]
    f = p[ok] - k
    a, b, c, d = x[np.maximum(k - 1, 0)], x[k], x[k + 1], x[np.minimum(k + 2, len(x) - 1)]
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))


def jump_glide():
    """jump: struck again after its string was turned while it still rang; glide: turned quickly while it sounds"""
    rng = np.random.default_rng(11)
    P = [i for i, r in CATALOG.items() if i in SOUNDS and SOUNDS[i][1] == 0 and 200 <= SOUNDS[i][0] <= 4300 and float(r['available_ms']) >= 1150]
    struck = [i for i in P if CATALOG[i]['family'] in ('Plucked', 'Piano', 'Pitched percussion') and 'ens' not in i]
    held = [i for i in P if CATALOG[i]['family'] in ('Woodwind', 'Bowed', 'Brass', 'Free reed', 'Plucked', 'Piano') and not re.search('trem|spic|ens|stac|vib_|sus', i)]
    e = lambda q: np.sqrt(np.mean(q ** 2))
    for name in ('jump', 'glide'):
        s, n = Set(name), 0
        for _ in range(3):
            for b, (lo, hi) in enumerate([(200, 330), (330, 540), (540, 760), (760, 1100), (1100, 1600), (1600, 2300), (2300, 4300)]):
                for c in ((-45, -30, -20, -12, 12, 20, 30, 45) if name == 'jump' else (-300, -160, -80, -40, 40, 80, 160, 300)):
                    C = [i for i in (struck if name == 'jump' else held) if lo <= SOUNDS[i][0] < hi]
                    if not C:
                        continue
                    i = C[rng.integers(len(C))]
                    (x, on), f, lead = _note(i), SOUNDS[i][0], int(.5 * SR)
                    if name == 'jump':
                        d = int(rng.uniform(.45, .8) * SR)
                        y = _speed(x, np.full(int((len(x) - 4) / 2 ** (c / 1200)), 2 ** (c / 1200)))
                        L = lead + on + d + int(1.1 * SR)
                        z = np.zeros(L)
                        a = x[:on + d + int(.004 * SR)].copy()
                        h = int(.012 * SR)
                        a[-h:] *= np.linspace(1, 0, h)
                        z[lead:lead + len(a)] += a
                        q = y[:L - lead - d]
                        z[lead + d:lead + d + len(q)] += q
                        ev = [[(lead + on) / SR, f], [(lead + d + on / 2 ** (c / 1200)) / SR, f * 2 ** (c / 1200)]]
                    else:       # c: cents a second, for 0.25 s, from 0.35 s after the start
                        a, g, w = int(.35 * SR) + on, int(.25 * SR), np.zeros(int(1.25 * SR))
                        w[a:a + g] = np.linspace(0, c * .25 * 2, g)
                        w[a + g:] = c * .25 * 2
                        z = np.concatenate([np.zeros(lead), _speed(x, 2 ** (w / 1200))])
                        ev = [[(lead + on) / SR, f], [(lead + a + g) / SR, f * 2 ** (c * .5 / 1200)]]
                    z = z / e(z[lead:lead + int(.6 * SR)]) * 10 ** (rng.uniform(-40, -24) / 20)
                    z += rng.standard_normal(len(z)) * 10 ** (rng.uniform(-82, -70) / 20)
                    k = f'{name}{b}_{c}_{n}'
                    n += 1
                    s.add(k, z, ev, strong=n % 2, mic=1)
        s.close()


def over():
    """a soft high note over a loud low one that rings on: 5 to 45 times as high, 4 to 28 dB softer"""
    s, rng, n = Set('over'), np.random.default_rng(77), 0
    Q = [i for i, r in CATALOG.items() if i in SOUNDS and SOUNDS[i][1] == 0 and float(r['available_ms']) >= 1150 and 'ens' not in i]
    low = [i for i in Q if 27 <= SOUNDS[i][0] <= 110 and CATALOG[i]['family'] in ('Plucked', 'Piano', 'Bowed', 'Brass') and not re.search('trem|spic|stac|pizz', i)]
    high = [i for i in Q if 300 <= SOUNDS[i][0] <= 3500 and CATALOG[i]['family'] in ('Plucked', 'Piano', 'Pitched percussion', 'Woodwind', 'Bowed') and not re.search('trem|spic', i)]
    for _ in range(12):
        for b, (lo, hi) in enumerate([(5, 8), (8, 14), (14, 20), (20, 30), (30, 45)]):
            for db in (4, 12, 20, 28):
                for _ in range(200):
                    i, k = low[rng.integers(len(low))], high[rng.integers(len(high))]
                    if lo <= SOUNDS[k][0] / SOUNDS[i][0] < hi:
                        break
                else:
                    continue
                (x, on), (y, oy), lead, d = _note(i), _note(k), int(.5 * SR), int(rng.uniform(.6, 1.1) * SR)
                L = lead + on + d + int(1.2 * SR)
                z = np.zeros(L)
                m = min(len(x), L - lead)
                z[lead:lead + m] += x[:m]
                at = lead + on + d
                y = y / strength(y[oy:oy + int(.2 * SR)]) * strength(z[at:at + int(.2 * SR)]) * 10 ** (-db / 20)
                m = min(len(y), L - at)
                z[at:at + m] += y[:m]
                z = z / strength(z[lead:lead + int(.6 * SR)]) * 10 ** (rng.uniform(-36, -22) / 20)
                z += rng.standard_normal(len(z)) * 10 ** (rng.uniform(-85, -74) / 20)
                s.add(f'over{b}_{db}_{n}', z, [[(lead + on) / SR, SOUNDS[i][0]], [(at + oy) / SR, SOUNDS[k][0]]], strong=(n + 1) % 2, mic=1)
                n += 1
    s.close()


def tune():
    """strings being tuned, held still and beating, see turns.py"""
    from . import turns
    turns.make_set()


SETS = {'native': native, 'dawn': dawn, 'strings': strings, 'fresh': fresh, 'seq': seq, 'slide': slide, 'legato': legato, 'jump': jump_glide, 'glide': jump_glide, 'over': over, 'tune': tune}

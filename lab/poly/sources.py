"""Single notes to make passages of.

    python -m lab.poly sources [open] [teach]       open: for the test sets; teach: only to teach with

DATA/poly/sources/open and .../teach: raw.f32 (48 kHz, every note equally loud), src.json (what they are), tracks.npz (their true pitch
over time). The pitch of a recorded note wanders, so it was measured hop by hop: by the Mono engine of app 0.2.1, each note alone and in
quiet. Those readings are kept in pitches.npz, so the passages stay the same whatever becomes of the engine. Notes whose reading makes no
sense are not used. `sources read` measures all of them anew with today's engine; that changes every passage and needs a new baseline.

Instruments of the three kinds never overlap: dev: for scoring while building | test: scored at the end | teach: the only ones that may teach."""
import collections, json
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from .. import engine, paths
from ..recordings import file_of, of

SR = 48000
OUT = paths.DATA / 'poly/sources'
PITCHES = Path(__file__).with_name('pitches.npz')
# (collection, instrument): (short name, kind)
OPEN = {
    ('plucks', 'ElectricGuitar'): ('eg', 'dev'), ('iowaplus', 'Guitar'): ('ig', 'dev'), ('kw', 'KawaiUpright'): ('kw', 'dev'), ('vsco2', 'Harp'): ('ha', 'dev'),
    ('vcsl', 'Kalimba'): ('ka', 'dev'), ('iowaplus', 'MarimbaYarn'): ('ma', 'dev'), ('vsco2', 'Marimba'): ('ma', 'dev'), ('plucks', 'Hang'): ('hg', 'dev'),
    ('vsco2', 'PipeOrgan'): ('po', 'dev'), ('vsco2', 'CelloPizz'): ('cz', 'dev'), ('plucks', 'ClassicalGuitar'): ('cg', 'test'), ('plucks', 'Ukulele'): ('uk', 'test'),
    ('plucks', 'ElectricBass'): ('ba', 'test'), ('meta', 'FeltUpright'): ('fp', 'test'), ('vcsl', 'Harpsichord'): ('hc', 'test'), ('vcsl', 'Mbira'): ('mb', 'test'),
    ('iowaplus', 'VibraphoneSustain'): ('vi', 'test'), ('plucks', 'WaterGlass'): ('gl', 'test'), ('vcsl', 'HandChimes'): ('ch', 'test'),
    ('vcsl', 'RenaissanceOrgan'): ('ro', 'test'), ('plucks', 'ButtonAccordion'): ('ac', 'test'), ('vcsl', 'DanTranh'): ('dt', 'test'),
    ('vcsl', 'Strumstick'): ('ss', 'test'),
}
# (collection, instrument): short name
TEACH = {
    ('iowa', 'Piano'): 'ip', ('vsco2', 'ViolaPizz'): 'az', ('vsco2', 'ViolinPizz'): 'vz', ('vsco2', 'DoubleBassPizz'): 'bz', ('iowaplus', 'ViolaPizz'): 'az',
    ('iowaplus', 'ViolinPizz'): 'vz', ('iowaplus', 'DoubleBassPizz'): 'bz', ('iowaplus', 'CelloPizz'): 'bz', ('iowa', 'DoubleBassPizz'): 'bz',
    ('vcsl', 'PsalteryPluck'): 'ps', ('vsco2', 'Xylophone'): 'xy', ('iowaplus', 'XylophoneRosewood'): 'xy', ('vsco2', 'Glockenspiel'): 'gk',
    ('iowaplus', 'BellsPlastic'): 'gk', ('vsco2', 'TubularBells'): 'tb', ('vcsl', 'TubularBells'): 'tb', ('vcsl', 'Balafon'): 'bf', ('vsco2', 'Timpani'): 'ti',
    ('vsco2', 'Flute'): 'wi', ('vsco2', 'Clarinet'): 'wi', ('vsco2', 'Oboe'): 'wi', ('vsco2', 'Bassoon'): 'wi', ('vcsl', 'DiatonicHarmonica'): 'hm',
    ('vcsl', 'ChromaticHarmonica'): 'hm', ('vsco2', 'CelloArco'): 'bo', ('vsco2', 'ViolaArco'): 'bo', ('vsco2', 'ViolinArco'): 'bo',
}

MOST = {'fp': 2, 'gl': 2, 'hg': 3, 'ip': 2, 'wi': 1, 'bo': 1, 'hm': 1}       # takes of one note, else nine


def _load(r, starts):
    """one note at 48 kHz, equally loud, cut where it has died away or where the next one in the same file begins"""
    p = file_of(r)
    about = sf.info(p)
    sr, s = about.samplerate, float(r['start_s'] or 0)
    later = sorted(t for t in starts if t > s + .5)
    e = min(s + 6.0, later[0] - .15) if later else s + 6.0
    x, _ = sf.read(p, start=int(max(0, s - .05) * sr), stop=min(about.frames, int(e * sr) + int(.5 * sr)), always_2d=True)
    x = x[:, min(int(r['channel'] or 0), x.shape[1] - 1)]
    q = Fraction(SR, sr).limit_denominator(1000)
    x = resample_poly(x, q.numerator, q.denominator)
    if len(x) < .8 * SR:
        return None
    v = np.sqrt(np.convolve(x * x, np.ones(240) / 240, 'same'))
    on = max(0, int(np.argmax(v > .12 * v[:3 * SR].max())) - 96)
    x = x[max(0, on - 480):]
    lead = min(on, 480)
    k = np.sqrt(np.mean(x[lead + 960:lead + 9600] ** 2))
    if len(x) < .9 * SR or k < 1e-5:
        return None
    x = x / k
    v = np.sqrt(np.convolve(x * x, np.ones(2400) / 2400, 'same'))
    dead = np.nonzero(v[SR // 2:] < 1.2e-3)[0]
    x = x[:SR // 2 + dead[0]] if len(dead) else x[:int(5.5 * SR)]
    f = np.linspace(1, 0, min(2400, len(x) // 4))
    x[-len(f):] *= f
    return lead, x


def _reading(z, j):
    """what the engine says of a note that sounds alone: where (samples at 24 kHz) and how high (hertz) it is, cents beside its name, whether that makes sense"""
    z = z.reshape(-1, 8)
    t, y, ref = z[:, 1] / (SR // 2) - .6, np.where(z[:, 4] == 1, z[:, 5], 0), 440 * 2 ** ((j['midi'] - 69) / 12)
    c, on = np.full(len(y), np.nan), (y > 0) & (t > .03)
    c[on] = 1200 * np.log2(y[on] / ref)
    ok = np.abs(c) < 90
    if ok.sum() < 8:
        return np.zeros(0, np.int32), np.zeros(0), np.nan, False
    w = (t > .1) & (t < min(min(j['n'] / SR, 6) - .2, 2.0))
    cc = c[ok]
    m = np.array([np.median(cc[max(0, q - 2):q + 3]) for q in range(len(cc))])
    return z[ok, 1].astype(np.int32), ref * 2 ** (m / 1200), float(np.median(m)), bool(w.any() and ok[w].mean() > .85)


def _measure(d, J):
    """every note alone, behind 0.6 s of quiet, at 24 kHz"""
    raw, at, jobs = np.memmap(d / 'raw.f32', '<f4', 'r'), 0, []
    with open(d / 'alone.f32', 'wb') as f:
        for i, j in enumerate(J):
            y = np.zeros(int(.6 * SR) + j['n'] + int(.2 * SR))
            y[int(.6 * SR) - j['lead']:][:j['n']] = raw[j['off']:j['off'] + j['n']]
            y = resample_poly(y, 1, 2) * 10 ** (-28 / 20)
            y += np.random.default_rng(i).standard_normal(len(y)) * 10 ** (-92 / 20)
            y.clip(-1, 1).astype('<f4').tofile(f)
            jobs.append((str(d / 'alone.f32'), at, len(y), SR // 2, dict(mode='mono', gain=engine.GAIN)))
            at += len(y)
    P = {j['id']: _reading(z, j) for j, (z, _) in zip(J, engine.play_all(jobs))}
    (d / 'alone.f32').unlink()
    return P


def keep(P):
    where, hz, cents, sense = zip(*P.values())
    np.savez_compressed(PITCHES, id=np.array(list(P)), end=np.cumsum([len(x) for x in hz]), where=np.concatenate(where), hz=np.concatenate(hz), cents=np.array(cents), sense=np.array(sense))


def kept():
    Z = {k: v for k, v in np.load(PITCHES).items()}
    begin = np.concatenate([[0], Z['end'][:-1]])
    return {i: (Z['where'][a:b], Z['hz'][a:b], float(c), bool(s)) for i, a, b, c, s in zip(Z['id'].tolist(), begin, Z['end'], Z['cents'], Z['sense'])}


def make(kind, anew=False):
    """the notes of one kind; anew: measured with today's engine, and what that gave is returned"""
    bank = OPEN if kind == 'open' else {k: (v, 'teach') for k, v in TEACH.items()}
    d = OUT / kind
    d.mkdir(parents=True, exist_ok=True)
    R = of('plucks', 'iowaplus', 'iowa', 'vsco2', 'vcsl', 'kw', 'meta')
    starts, take, seen = collections.defaultdict(list), [], collections.Counter()
    for r in R:
        starts[file_of(r)].append(float(r['start_s'] or 0))
    for r in R:
        b = bank.get((r['folder'], r['instrument']))
        if not b or 'ens' in r['id'] or seen[b[0], int(r['midi'])] >= MOST.get(b[0], 9):
            continue
        seen[b[0], int(r['midi'])] += 1
        take.append((r, b))
    J, off = [], 0
    with ThreadPoolExecutor(3) as ex, open(d / 'raw.f32', 'wb') as raw:
        for (r, b), got in zip(take, ex.map(lambda t: _load(t[0], starts[file_of(t[0])]), take)):
            if got:
                lead, x = got
                x.astype('<f4').tofile(raw)
                J.append(dict(id=r['id'], inst=b[0], split=b[1], midi=int(r['midi']), dyn=r['dynamic'], lead=lead, off=off, n=len(x)))
                off += len(x)
    P, tracks = _measure(d, J) if anew else kept(), {}
    for i, j in enumerate(J):
        where, hz, cents, j['ok'] = P[j['id']]
        if len(hz):
            tracks[f'src{i}'] = np.array([where / (SR // 2) - .6, hz])
            j['cents'] = cents
    (d / 'src.json').write_text(json.dumps(J))
    np.savez(d / 'tracks.npz', **tracks)
    print(f'{kind}: {len(J)} notes, {sum(j["ok"] for j in J)} usable')
    return P


def read():
    keep({**make('open', True), **make('teach', True)})
    print('kept in', PITCHES)

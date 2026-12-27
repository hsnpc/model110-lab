"""Single notes to make passages of.

    python -m lab.poly sources

DATA/poly/sources/open and .../teach: raw.f32 (48 kHz, every note equally loud), src.json (what they are), tracks.npz (their true pitch
over time, as the Mono engine reads each of them alone). Instruments of the three kinds never overlap:
dev: for scoring while building | test: scored at the end | teach: the only ones that may teach."""
import collections, json
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from .. import engine, paths
from ..recordings import file_of, of

SR = 48000
OUT = paths.DATA / 'poly/sources'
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


def make(kind):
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
    J, off, o24, jobs = [], 0, 0, []
    with ThreadPoolExecutor(3) as ex, open(d / 'raw.f32', 'wb') as raw, open(d / 'alone.f32', 'wb') as alone:
        for (r, b), got in zip(take, ex.map(lambda t: _load(t[0], starts[file_of(t[0])]), take)):
            if not got:
                continue
            lead, x = got
            x.astype('<f4').tofile(raw)
            # alone, behind 0.6 s of quiet, at 24 kHz: for the engine to read its pitch
            y = np.zeros(int(.6 * SR) + len(x) + int(.2 * SR))
            y[int(.6 * SR) - lead:][:len(x)] = x
            y = resample_poly(y, 1, 2) * 10 ** (-28 / 20)
            y += np.random.default_rng(len(J)).standard_normal(len(y)) * 10 ** (-92 / 20)
            y.clip(-1, 1).astype('<f4').tofile(alone)
            jobs.append((str(d / 'alone.f32'), o24, len(y), SR // 2, dict(mode='mono', gain=engine.GAIN)))
            J.append(dict(id=r['id'], inst=b[0], split=b[1], midi=int(r['midi']), dyn=r['dynamic'], lead=lead, off=off, n=len(x)))
            off, o24 = off + len(x), o24 + len(y)
    tracks = {}
    for i, (z, _) in enumerate(engine.play_all(jobs)):
        z, j = z.reshape(-1, 8), J[i]
        t, y, ref = z[:, 1] / (SR // 2) - .6, np.where(z[:, 4] == 1, z[:, 5], 0), 440 * 2 ** ((j['midi'] - 69) / 12)
        c, on = np.full(len(y), np.nan), (y > 0) & (t > .03)
        c[on] = 1200 * np.log2(y[on] / ref)
        ok = np.abs(c) < 90
        w = (t > .1) & (t < min(min(j['n'] / SR, 6) - .2, 2.0))
        j['ok'] = bool((ok[w].mean() if w.any() else 0) > .85)      # sources whose reading makes no sense are not used
        if ok.sum() < 8:
            j['ok'] = False
            continue
        cc = c[ok]
        m = np.array([np.median(cc[max(0, q - 2):q + 3]) for q in range(len(cc))])
        tracks[f'src{i}'] = np.array([t[ok], ref * 2 ** (m / 1200)])
        j['cents'] = float(np.median(m))
    (d / 'src.json').write_text(json.dumps(J))
    np.savez(d / 'tracks.npz', **tracks)
    (d / 'alone.f32').unlink()
    print(f'{kind}: {len(J)} notes, {sum(j["ok"] for j in J)} usable')

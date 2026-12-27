"""The public recordings everything here is made of: 2,620 files, 4.8 GB, all free to use (CREDITS.md).

    python -m lab.recordings fetch [folder ...]     downloads what is missing into SRC; every file is checked by its SHA-256
    python -m lab.recordings check [folder ...]     checks what is there, downloads nothing
    python -m lab.recordings clips                  the 3,247 single notes, DERIVED/clips: from 0.5 s before to 1.2 s after the start of each

originals.csv lists the files, and where in them each note lies. Folders: iowa, iowaplus (University of Iowa), kw, plucks (FreePats), meta (Meta Open
Sound; one archive of 0.8 GB), vsco2, vcsl (Versilian Studios). The real guitar playing for Poly is fetched by lab.poly.strums.build.
A clip is the first channel at its own rate and level, not changed in any way. Where a note starts is only the place of the cut."""
import collections, csv, hashlib, math, os, sys, time, urllib.request, zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from .. import paths

HERE = Path(__file__).resolve().parent


def table(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


ORIGINALS = table(HERE / 'originals.csv')
CATALOG = {r['id']: r for r in table(HERE / 'catalog.csv')}         # the 3,247 clips: what they are, how they were cut, and the SHA-256 of their samples


def of(*folders):
    """rows of these folders, whose files must be there"""
    for f in folders:
        paths.need(paths.SRC / f, 'A folder of public recordings (python -m lab.recordings fetch ' + f + ')')
    return [r for f in folders for r in ORIGINALS if r['folder'] == f]


def file_of(r):
    return paths.SRC / r['folder'] / r['path']


def clip(id):
    """the file of one of the 3,247 notes"""
    return paths.need(paths.DERIVED / CATALOG[id]['clip'], 'A note (python -m lab.recordings clips)')


def digest(p):
    with open(p, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def _download(url, to):
    part = to.with_name(to.name + '.part')
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as a, open(part, 'wb') as b:
                while block := a.read(1 << 20):
                    b.write(block)
            os.replace(part, to)
            return
        except OSError:
            if attempt == 3:
                raise
            time.sleep(3 * 2 ** attempt)


def _one(job):
    p, url, sha, get = job
    if p.exists() and digest(p) == sha:
        return 'there', p
    if not get:
        return ('damaged' if p.exists() else 'missing'), p
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        if url.endswith('.zip'):
            with zipfile.ZipFile(p.parent.parent / url.rsplit('/', 1)[1]) as z:
                p.write_bytes(z.read(p.name))
        else:
            _download(url, p)
    except (OSError, KeyError) as e:
        return f'failed ({e})', p
    return ('fetched' if digest(p) == sha else 'not the file it was'), p


def fetch(folders, get=True):
    files = {file_of(r): (r['url'], r['sha256']) for r in ORIGINALS if not folders or r['folder'] in folders}
    if get:
        for url in {u for p, (u, _) in files.items() if u.endswith('.zip') and not p.exists()}:
            to = next(p for p, (u, _) in files.items() if u == url).parent.parent / url.rsplit('/', 1)[1]
            to.parent.mkdir(parents=True, exist_ok=True)
            if not to.exists():
                print('downloading', url, flush=True)
                _download(url, to)
    count, bad = collections.Counter(), []
    with ThreadPoolExecutor(4) as ex:
        for i, (what, p) in enumerate(ex.map(_one, [(p, *v, get) for p, v in files.items()]), 1):
            count[what.split(' (')[0]] += 1
            if what not in ('there', 'fetched'):
                bad.append(f'  {what}: {p}')
            if i % 250 == 0:
                print(i, 'of', len(files), flush=True)
    print(', '.join(f'{n} {w}' for w, n in count.items()))
    if bad:
        print('\n'.join(bad[:20]) + (f'\n  and {len(bad) - 20} more' if len(bad) > 20 else ''))
        sys.exit(1)


# ---- clips ----

def _start(x, sr, f0):
    """where a note starts, for the cut only"""
    import numpy as np
    from scipy import signal
    lo, hi = max(15, f0 * .66), min(sr * .45, max(f0 * 1.42, min(2200., f0 * 14.)))
    y = signal.sosfilt(signal.butter(3, [lo, hi], 'bandpass', fs=sr, output='sos'), x)
    n = int(round(.005 * sr))
    p = np.mean(y[:len(y) // n * n].reshape(-1, n) ** 2, axis=1)
    above = p > p.max() * .00631                # about -22 dB
    ok = signal.convolve(above.astype(int), np.ones(4, int), 'valid') >= 3
    hit = np.flatnonzero(above[:len(ok)] & ok)
    return int((hit[0] if len(hit) else p.argmax()) * n)


def _sounds_right(p, c):
    """by its samples: another version of the FLAC library writes other bytes for the same sound"""
    import soundfile as sf
    return p.exists() and hashlib.sha256(sf.read(p, dtype='int32')[0].astype('<i4').tobytes()).hexdigest()[:16] == c['sound_sha256']


def _clip(r):
    import numpy as np
    import soundfile as sf
    c = CATALOG[r['id']]
    to = paths.DERIVED / c['clip']
    if _sounds_right(to, c):
        return r['id'], 'there'
    with sf.SoundFile(file_of(r)) as f:
        sr = f.samplerate
        a = round(float(r['start_s'] or 0) * sr)
        f.seek(a)
        x = f.read((round(float(r['end_s']) * sr) if r['end_s'] else len(f)) - a, dtype='float64', always_2d=True)[:, int(r['channel'])]
    at, before = _start(x, sr, 440 * 2 ** ((int(r['midi']) - 69) / 12)), round(.5 * sr)
    clip = np.pad(x[max(0, at - before):at + round(1.2 * sr)], (max(0, before - at), 0))
    sf.write(to, clip, sr, subtype='PCM_24')
    return r['id'], 'made' if _sounds_right(to, c) else 'other than they were'


def clips():
    R = [r for r in of('iowa', 'kw', 'meta', 'plucks', 'vsco2', 'iowaplus', 'vcsl') if r['id'] in CATALOG]
    (paths.DERIVED / 'clips').mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(paths.JOBS) as ex:
        done = dict(ex.map(_clip, R, chunksize=16))
    count = collections.Counter(done.values())
    print(', '.join(f'{n} {w}' for w, n in count.items()))
    if count['other than they were']:
        sys.exit('Not the sound the catalog knows: ' + ' '.join([i for i, w in done.items() if w == 'other than they were'][:10]))


def main(a):
    if a and a[0] in ('fetch', 'check'):
        fetch(a[1:], a[0] == 'fetch')
    elif a == ['clips']:
        clips()
    else:
        print(__doc__)

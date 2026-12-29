"""The scale of Mono (app: mono/yardstick_weights.inc), taught with the 3,247 recorded notes and made strings.

    python -m lab.teach mono examples <round,...> [--per 14] [--seed 101]          examples (../cpp/feed.cc), each round with the next seed
    python -m lab.teach mono learn <round,...> <out.inc> [--epochs 12] [--hidden 64,32]
    python -m lab.teach mono judge <weights.inc> <round,...>                       on the notes that are held out

One example: what a listener finds in one look, and up to 16 notes proposed for it, each described by 104 numbers. The scale gives every note a
belief; belief 0 stands for "none of them". Taught is: the note that sounds (within 60 cents of the truth) before all others and before none.
--app <folder>: the engine in that folder (a copy of the app's cpp) finds the lines, proposes and describes. After any change to Yardstick, Lines or
FrontEnd the scale has to be taught with that very copy.
One recorded note in four is never taught. The scale in the app came from rounds of the seeds 101 to 106 (docs/teach.md)."""
import ctypes, hashlib, json, time
import numpy as np
import soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .. import engine, paths
from ..mono.sets import SOUNDS
from ..recordings import CATALOG, clip
from . import learn

ROOM = paths.DATA / 'teach/mono'
INPUTS, NOTES, PARTS = 104, 16, 4
GROUP = np.dtype([('clip', '<i4'), ('kind', '<i4'), ('count', '<i4'), ('with', '<i4'), ('hz', '<f4'), ('tau', '<f4'), ('share', '<f4'), ('also', '<f4')])
REACH = np.ones(INPUTS, np.float32)                 # as in feed.cc
REACH[[64 + 6, 64 + 8, 64 + 13]] = 2, 8, 1.5
held = lambda clip: clip // 4 % 4 == 1              # never taught


class Clip(ctypes.Structure):
    _fields_ = [('x', ctypes.c_void_p), ('n', ctypes.c_longlong), ('rate', ctypes.c_double), ('hz', ctypes.c_double), ('seconds', ctypes.c_double), ('also', ctypes.c_double), ('onset', ctypes.c_longlong), ('struck', ctypes.c_longlong)]


class Args(ctypes.Structure):
    _fields_ = [('heap', ctypes.c_void_p), ('heapSize', ctypes.c_longlong), ('clips', ctypes.c_void_p), ('count', ctypes.c_longlong),
                ('first', ctypes.c_longlong), ('step', ctypes.c_longlong), ('per', ctypes.c_longlong), ('seed', ctypes.c_longlong), ('strings', ctypes.c_double), ('together', ctypes.c_double),
                ('groups', ctypes.c_void_p), ('inputs', ctypes.c_void_p), ('notes', ctypes.c_void_p), ('done', ctypes.c_longlong),
                ('sound', ctypes.c_void_p), ('samples', ctypes.c_longlong), ('rate', ctypes.c_double), ('out', ctypes.c_void_p)]


_D = None


def _start(path):
    global _D
    _D = engine.Door(path, Args)


def _front(i):
    x, rate = sf.read(clip(i), dtype='float32')
    x = np.ascontiguousarray(x)
    out, a = np.zeros(len(x) + 8, '<f4'), _D.a
    a.sound, a.samples, a.rate, a.out = x.ctypes.data, len(x), rate, out.ctypes.data
    _D.call(2)
    return out[:a.done].copy(), a.rate


def notes(path, cpp):
    """all recorded notes as the engine's FrontEnd hands them on, once for each FrontEnd"""
    h = hashlib.sha256(b''.join((cpp / 'dsp' / n).read_bytes().replace(b'\r\n', b'\n') for n in ('front_end.cpp', 'front_end.hpp'))).hexdigest()[:8]
    f = ROOM / f'notes.{h}.f32'
    if not f.with_suffix('.json').exists():
        ROOM.mkdir(parents=True, exist_ok=True)
        L, at = [], 0
        with ProcessPoolExecutor(paths.JOBS, initializer=_start, initargs=(path,)) as ex, open(f, 'wb') as o:
            for (i, c), (x, rate) in zip(CATALOG.items(), ex.map(_front, CATALOG, chunksize=32)):
                x.tofile(o)
                L.append((at, len(x), rate, *SOUNDS[i], int(c['onset_clip_sample']) / int(c['sr']), round(float(c['available_ms']) / 1000, 4), c['family'] in ('Piano', 'Plucked')))
                at += len(x)
        f.with_suffix('.json').write_text(json.dumps(L))
    return f


def _feed(job):
    file, per, seed, part, strings, together = job
    L, x, a = json.loads(file.with_suffix('.json').read_text()), np.memmap(file, '<f4', 'r'), _D.a
    C = (Clip * len(L))(*[Clip(x.ctypes.data + 4 * at, n, rate, hz, seconds, also, round(onset * rate), struck) for at, n, rate, hz, also, onset, seconds, struck in L])
    m = len(range(part, len(L) * per, PARTS))
    G, X, H = np.zeros(m, GROUP), np.zeros((m, NOTES, INPUTS), np.uint8), np.zeros((m, NOTES, 3), np.float32)
    a.clips, a.count, a.first, a.step, a.per, a.seed, a.strings, a.together = ctypes.addressof(C), len(L), part, PARTS, per, seed, strings, together
    a.groups, a.inputs, a.notes = G.ctypes.data, X.ctypes.data, H.ctypes.data
    _D.call(1)
    return G[:a.done], X[:a.done], H[:a.done]


def examples(names, per=14, seed=101, strings=.35, together=.5, cpp=None, flags=()):
    path = engine.build(cpp, flags, 'feed.cc')
    file = notes(path, Path(cpp or paths.CPP))
    with ProcessPoolExecutor(paths.JOBS, initializer=_start, initargs=(path,)) as ex:
        for i, name in enumerate(names):
            t0 = time.time()
            r = [np.concatenate(z) for z in zip(*ex.map(_feed, [(file, per, seed + i, part, strings, together) for part in range(PARTS)]))]
            np.savez(ROOM / f'{name}.npz', G=r[0], X=r[1], H=r[2])
            print(f'{name}: seed {seed + i}, {len(r[0])} examples, {(r[2][:, :, 0] > 0).sum()} notes proposed, {time.time() - t0:.0f} s', flush=True)


def load(names):
    Z = [np.load(paths.need(ROOM / f'{n}.npz', 'The examples (python -m lab.teach mono examples ' + n + ')')) for n in names]
    G, X, H = (np.concatenate([z[k] for z in Z]) for k in 'GXH')

    def away(hz):
        ok, c = (hz[:, None] > 0) & (H[:, :, 0] > 0), np.full(H.shape[:2], 9999, np.float32)
        c[ok] = np.abs(1200 * np.log2(H[:, :, 0][ok] / np.broadcast_to(hz[:, None], ok.shape)[ok]))
        return c
    c = away(G['hz'])
    Y = (c < 60) | (away(G['hz'] * G['also']) < 60)
    return G, X, Y, (H[:, :, 0] > 0) & ~((c < 150) & ~Y)        # a note may start a little off: such a proposal is neither right nor wrong


def forward(net, x):
    A = [x]
    for i, (W, b) in enumerate(zip(*net)):
        x = x @ W + b
        x = np.maximum(x, 0) if i < len(net[0]) - 1 else x
        A.append(x)
    return A


def teach(X, use, Y, hidden, epochs, rows, seed=0, batch=512, rate=3e-3):
    r = np.random.default_rng(seed)
    dims = [INPUTS, *hidden, 1]
    W, b = [(r.standard_normal((p, q)) * np.sqrt(2 / p)).astype(np.float32) for p, q in zip(dims[:-1], dims[1:])], [np.zeros(q, np.float32) for q in dims[1:]]
    W[-1] *= .1
    A = W + b
    M, V = [np.zeros_like(p) for p in A], [np.zeros_like(p) for p in A]
    r, k, steps = np.random.default_rng(seed), 0, epochs * (len(rows) // batch)
    for _ in range(epochs):
        o = r.permutation(len(rows))
        for i in range(0, len(o) - batch + 1, batch):
            j = np.sort(rows[o[i:i + batch]])
            m, y = use[j], Y[j]
            a = forward((W, b), (X[j].astype(np.float32) * (REACH / 255)).reshape(-1, INPUTS))
            l = np.where(m, a[-1].reshape(batch, NOTES), -1e9)
            top = np.maximum(l.max(1), 0)                       # 0: none of them
            q = np.exp(l - top[:, None])
            p, yq = q / (q.sum(1) + np.exp(-top))[:, None], q * y
            s = yq.sum(1)
            d = ((p - np.where(s[:, None] > 0, yq / np.maximum(s, 1e-30)[:, None], 0)) * m / batch).reshape(-1, 1).astype(np.float32)
            gW, gb = [], []
            for z in range(len(W) - 1, -1, -1):
                if z < len(W) - 1:
                    d = d * (a[z + 1] > 0)
                gW.insert(0, a[z].T @ d)
                gb.insert(0, d.sum(0))
                d = d @ W[z].T
            lr = rate * (.5 * (1 + np.cos(np.pi * k / steps)) * .98 + .02)
            k += 1
            c1, c2 = 1 - .9 ** k, 1 - .999 ** k
            for p, g, u, v in zip(A, gW + gb, M, V):
                u *= .9
                u += .1 * g
                v *= .999
                v += .001 * g * g
                p -= lr * ((u / c1) / (np.sqrt(v / c2) + 1e-8) + 1e-5 * p * (p.ndim > 1) * 1.0)
    return W, b


def judge(net, G, X, Y, use, name):
    """on the notes that are never taught, and on made strings"""
    k = held(G['clip']) | (G['kind'] == 3)
    G, X, Y, use = G[k], X[k], Y[k], use[k]
    l = np.concatenate([forward(net, (X[i:i + 4096].astype(np.float32) * (REACH / 255)).reshape(-1, INPUTS))[-1].reshape(-1, NOTES) for i in range(0, len(X), 4096)])
    l = np.where(use, l, -1e9)
    top = np.maximum(l.max(1), 0)
    p = np.exp(l - top[:, None])
    p /= (p.sum(1) + np.exp(-top))[:, None]
    I, b = np.arange(len(l)), l.argmax(1)
    right, sure, note = Y[I, b], p[I, b], G['kind'] != 2
    of = lambda s: f'{100 * right[s].mean():5.1f} % right, {100 * ((sure > .8) & ~right)[s].mean():5.2f} % surely wrong'
    print(f'{name}: {len(G)} examples of notes never taught, and of made strings')
    for what, s in (('all notes', note), ('alone', G['kind'] == 0), ('over others', G['kind'] == 1), ('made strings', G['kind'] == 3), ('others struck along', note & (G['with'] > 0)), ('first 0.1 s', note & (G['tau'] < .1)), ('below 65 Hz', note & (G['hz'] < 65))):
        print(f'    {what:22}{of(s)}')
    print(f'    {"nothing new":22}{100 * (sure > .5)[~note].mean():5.1f} % taken for a note')


def main(a, how, cpp=None):
    if len(a) == 2 and a[0] == 'examples':
        examples(a[1].split(','), how.per, how.seed, cpp=cpp)
    elif len(a) == 3 and a[0] == 'judge':
        judge(learn.read(a[1]), *load(a[2].split(',')), a[1])
    elif len(a) == 3 and a[0] == 'learn':
        t0, (G, X, Y, use) = time.time(), load(a[1].split(','))
        rows = np.flatnonzero(~held(G['clip']) | (G['kind'] == 3))
        print(f'{len(G)} examples, {len(rows)} taught', flush=True)
        net = teach(X, use, Y, [int(x) for x in (how.hidden or '64,32').split(',')], how.epochs or 12, rows)
        learn.write_scale(Path(a[2]), net, 'Yardstick::inputs')
        print(f'written: {a[2]} ({time.time() - t0:.0f} s)', flush=True)
        judge(learn.read((cpp or paths.CPP) / 'mono/yardstick_weights.inc'), G, X, Y, use, 'as it is there now')
        judge(net, G, X, Y, use, a[2])
    else:
        print(__doc__)

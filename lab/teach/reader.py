"""The ear of Chromatic Poly (poly/reader.* in the app): one small net that reads the sound around each harmonic, the same for all sixteen, and a second one that weighs what
was read together with what is said of the tone as a whole. Taught like the other nets, see learn.py; only its form is another.

What is told of a harmonic stands in SEEN, in this order; what is said of the tone are the last 26 numbers of Ear::describe."""
import re, time
import numpy as np

HARMONICS, WHOLE = 16, 26
SEEN = dict(usual=13, slow=13, brief=7, before=1, order=1, loud=1, expected=1, between=4)
#      the usual look, one of 0.68 s and the last 0.15 s around the harmonic; what was there before the last strike; whose harmonic it is as well (1 / its number) and how loud that
#      tone is; what the others are likely to sound there; what stands half and a third of the way to the harmonics beside it
EACH = sum(SEEN.values())
SIZE = ([32, 16], [128, 48])         # cells: of the net that reads, of the one that weighs


def split(x):
    """rows of bytes (200 = 1) as harmonics (n, 16, EACH) and the tone as a whole (n, WHOLE)"""
    return x[:, :HARMONICS * EACH].reshape(-1, HARMONICS, EACH), x[:, HARMONICS * EACH:]


def _all(P):
    return [z for q in P['read'] + P['top'] for z in q] + [P['place']]


def _go(P, h, g):
    """log odds, and what every layer said"""
    n, z, Z = len(h), h.reshape(len(h) * HARMONICS, -1), []
    Z.append(z)
    for i, (W, b) in enumerate(P['read']):
        z = np.maximum(z @ W + b + (np.tile(P['place'], (n, 1)) if i == 0 else 0), 0)
        Z.append(z)
    a = np.concatenate([z.reshape(n, -1), g], 1)
    A = [a]
    for i, (W, b) in enumerate(P['top']):
        a = a @ W + b
        a = np.maximum(a, 0) if i < len(P['top']) - 1 else a
        A.append(a)
    return a[:, 0], Z, A


def run(P, X, batch=16384):
    H, G = split(X)
    out = [_go(P, H[i:i + batch].astype(np.float32) / 200, G[i:i + batch].astype(np.float32) / 200)[0] for i in range(0, len(X), batch)]
    return np.concatenate(out) if out else np.zeros(0, np.float32)


def fit(X, y, w, held, epochs=8, rate=3e-3, batch=1024, seed=1, size=SIZE, start=None):
    """y: what is to be learned, 0 to 1. start: a net to go on from. The net that comes out is the mean of its last states (each step counts a thousandth)."""
    H, G = split(X)
    rng, use = np.random.default_rng(seed), np.flatnonzero(~held)
    net = lambda dims: [[(rng.standard_normal((a, b)) * np.sqrt(2 / a)).astype(np.float32), np.zeros(b, np.float32)] for a, b in zip(dims[:-1], dims[1:])]
    P = dict(read=net([EACH, *size[0]]), top=net([HARMONICS * size[0][-1] + WHOLE, *size[1], 1]), place=np.zeros((HARMONICS, size[0][0]), np.float32))
    P['top'][-1][0] *= .1
    P = start or P
    A = _all(P)
    M, V, S = [np.zeros_like(p) for p in A], [np.zeros_like(p) for p in A], [p.copy() for p in A]
    steps, k, last = max(1, epochs * (len(use) // batch)), 0, len(P['top']) - 1
    for _ in range(epochs):
        o = rng.permutation(use)
        for i in range(0, len(o) - batch + 1, batch):
            q = np.sort(o[i:i + batch])
            l, Z, B = _go(P, H[q].astype(np.float32) / 200, G[q].astype(np.float32) / 200)
            d = (w[q] * (1 / (1 + np.exp(-np.clip(l, -30, 30))) - y[q]) / batch)[:, None].astype(np.float32)
            gT, gR = [], []
            for z in range(last, -1, -1):
                d = d if z == last else d * (B[z + 1] > 0)
                gT[:0] = [B[z].T @ d, d.sum(0)]
                d = d @ P['top'][z][0].T
            r = size[0][-1]
            d = d[:, :HARMONICS * r].reshape(-1, r)
            for z in range(len(P['read']) - 1, -1, -1):
                d = d * (Z[z + 1] > 0)
                gR[:0] = [Z[z].T @ d, d.sum(0)]
                if z:
                    d = d @ P['read'][z][0].T
            k += 1
            lr, c1, c2 = rate * (.5 * (1 + np.cos(np.pi * k / steps)) * .98 + .02), 1 - .9 ** k, 1 - .999 ** k
            for u, g, m, v, s in zip(A, gR + gT + [d.reshape(len(q), HARMONICS, -1).sum(0)], M, V, S):
                m *= .9
                m += .1 * g
                v *= .999
                v += .001 * g * g
                u -= lr * ((m / c1) / (np.sqrt(v / c2) + 1e-8) + 1e-5 * u * (u.ndim > 1))
                s += (1 - min(.999, k / (k + 10))) * (u - s)
            if k % 50 == 0:
                for m in M + V:
                    m[np.abs(m) < 1e-18] = 0        # tiny numbers are slow
    for u, s in zip(A, S):
        u[...] = s
    return P


# ---- as the app keeps them ----

_n = lambda v: '%.4gf' % v if ('.' in '%.4g' % v or 'e' in '%.4g' % v) else '%.4g.0f' % v
_row = lambda a: '{' + ', '.join(_n(v) for v in a) + '}'
_mat = lambda m: '{\n' + ',\n'.join('    ' + _row(r) for r in m) + '\n}'


def write(path, P, head=''):
    (r0, r0b), (r1, r1b) = P['read']
    (t0, t0b), (t1, t1b), (t2, t2b) = P['top']
    path.write_text(head + f'constexpr std::size_t near = {r0.shape[1]}, told = {r1.shape[1]}, first = {t0.shape[1]}, last = {t1.shape[1]};\n'
                    f'constexpr float nearWeight[Reader::seen][near] = {_mat(r0)};\nconstexpr float nearBias[Reader::orders][near] = {_mat(P["place"] + r0b)};\n'
                    f'constexpr float toldWeight[near][told] = {_mat(r1)};\nconstexpr std::array<float, told> toldBias{_row(r1b)};\n'
                    f'constexpr float firstWeight[Reader::orders * told + Reader::whole][first] = {_mat(t0)};\nconstexpr std::array<float, first> firstBias{_row(t0b)};\n'
                    f'constexpr float lastWeight[first][last] = {_mat(t1)};\nconstexpr std::array<float, last> lastBias{_row(t1b)};\n'
                    f'constexpr std::array<float, last> outWeight{_row(t2[:, 0])};\nconstexpr float outBias = {float(t2b[0]):.5f}f;\n', newline='\n')


def read(path):
    """the net out of the app's file (what stood in `place` and in the first bias is one table there)"""
    t = open(path, encoding='utf-8').read()
    num = lambda z: np.array([float(x.rstrip('f')) for x in re.findall(r'-?\d[\d.e+-]*f', z)], np.float32)
    g = lambda k: num(re.search(r'\b' + k + r'(?:\[[^\]]*\])*\s*=?\s*(\{.*?\n?\};|-?[\d.]+f;)', t, re.S)[1])
    near, told, first, last = (int(re.search(rf'\b{k} = (\d+)', t)[1]) for k in ('near', 'told', 'first', 'last'))
    zero = lambda n: np.zeros(n, np.float32)
    return dict(read=[[g('nearWeight').reshape(-1, near), zero(near)], [g('toldWeight').reshape(near, told), g('toldBias')]], place=g('nearBias').reshape(-1, near),
                top=[[g('firstWeight').reshape(-1, first), g('firstBias')], [g('lastWeight').reshape(first, last), g('lastBias')], [g('outWeight')[:, None], g('outBias')]])


def shift(P, by):
    P['top'][-1][1] = P['top'][-1][1] + np.float32(by)
    return P

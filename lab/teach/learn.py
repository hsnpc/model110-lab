"""The small nets of Poly, taught with the truth of the passages that were played.

    python -m lab.teach play <round> <free|preset> <t1,t2,...>          the engine plays teaching passages and keeps what it asked and knew
    python -m lab.teach free ear   <round/set,...> <out.inc> [--epochs 4] [--hidden 64,32]
    python -m lab.teach free later <round/set,...> <out.inc> [--epochs 6] [--hidden 32,16] [--from <weights.inc> --rate 0.001]
    python -m lab.teach preset ear|later ...                                                 the same for the engine of presets
    python -m lab.teach judge <free|preset> <ear|later> <weights.inc> <round/set,...>        log loss on passages it was not taught with
    python -m lab.teach mono ...                                                             the scale of Mono, see `python -m lab.teach mono`

--app <folder>: with the engine in that folder (a copy of the app's cpp), for playing and for comparing.

ear: is there a tone here, beside the others that are already accepted? (one look)     later: does it sound now, after all that was heard so far?
trusted (taught together with later): is its pitch right within 10 cents?

Truth of an answer: a tone lies there: yes | nothing within 55 cents, now or a moment ago: no | in between, too soft to be heard, just stopped: left out.
One clip in ten is held out; the printed log loss is that of the held out ones."""
import json, re, time
import numpy as np
from .. import paths
from ..poly.run import where

ROWS = paths.DATA / 'teach/rows'
EAR, RIVALS = 128, (98, 102)                    # inputs of the ear; those that only the free listener is told (Ear::rivals)
FACTS = dict(free=23, preset=14)
FILES = {('free', 'ear'): 'poly/crowd_ear_weights.inc', ('free', 'later'): 'poly/crowd_weights.inc', ('preset', 'ear'): 'poly/ear_weights.inc', ('preset', 'later'): 'poly/chorus_weights.inc'}
cents = lambda a, b: 1200 * np.abs(np.log2(np.maximum(a, 1e-6) / np.maximum(b, 1e-6)))


def rows(engine, stage, name):
    """heads (clip, second, ..., hertz, ...) and inputs of one set of one round"""
    width = 32 + (EAR if stage == 'ear' else FACTS[engine])
    p = paths.need(ROWS / name.split('/')[0] / f"{name.split('/')[1]}.{0 if stage == 'ear' else 1}", 'What the engine asked (python -m lab.teach play)')
    raw = np.fromfile(p, np.uint8)
    raw = raw[:len(raw) // width * width].reshape(-1, width)
    x = raw[:, 32:].copy()
    return raw[:, :32].copy().view('<f4'), x if stage == 'ear' else x.view(np.int8)


def _clips(name, H):
    s = name.split('/')[1]
    home = paths.need(where(s) or paths.DATA / 'poly/sets' / f'{s}.npz', 'The passages')
    J, Z = json.load(open(home / f'{s}.json')), np.load(home / f'{s}.npz')
    clip = H[:, 0].astype(int)
    order = np.argsort(clip, kind='stable')
    for r in np.split(order, np.flatnonzero(np.diff(clip[order])) + 1):
        j = J[clip[r[0]]]
        hz = Z[j['id'] + '/hz']
        level = np.where(hz > 0, Z[j['id'] + '/level'], -140.)
        yield r, j, hz, level - level.max(0), Z[j['id'] + '/seen'], np.minimum(hz.shape[1] - 1, np.rint(H[r, 1] / .02).astype(int))


def label_free(stage, name, H):
    """Y: 1 yes, 0 no, 2 left out. E: cents beside the truth of the last moments"""
    Y, E = np.full(len(H), 2, np.uint8), np.full(len(H), 9999., np.float32)
    span, reach = (lambda h: h[:, 4], 12.) if stage == 'ear' else (lambda h: np.full(len(h), .25), 25.)
    for r, j, hz, L, S, k in _clips(name, H):
        lh, f = np.where(hz > 0, 1200 * np.log2(np.maximum(hz, 1e-6)), -1e7), 1200 * np.log2(H[r, 3])
        now = np.abs(lh[:, k] - f)
        close, late = now.copy(), np.full(now.shape, 1e7)
        for b in (3, 6, 9, 12, 15, 20, 25, 30):
            d = np.abs(lh[:, np.maximum(0, k - b)] - f)
            close = np.where((b * .02 <= span(H[r]))[None], np.minimum(close, d), close)
            late = np.where((b * .02 <= np.maximum(.3, span(H[r])))[None], np.minimum(late, d), late)
        on = lh[:, k] > -1e6
        yes = (on & (close < reach) & (L[:, k] >= -36) & (S[:, k] >= 1)).any(0)
        some = ((on & (np.minimum(now, close) < 55)) | (late < 55)).any(0)
        Y[r] = np.where(yes, 1, np.where(some, 2, 0))
        E[r] = np.where(on, close, 1e4).min(0)
    return Y, E


def label_preset(stage, name, H):
    """here a question belongs to a string of the preset (H[:, 2]); strings with the same target are one"""
    Y, E = np.full(len(H), 2, np.uint8), np.full(len(H), 9999., np.float32)
    back, still = ((0, 4, 8, 15), (3, 6, 9, 12, 15)) if stage == 'ear' else ((0, 3, 6, 9, 12), (3, 6, 9))
    for r, j, hz, L, S, k in _clips(name, H):
        g = np.array(j['group'])[H[r, 2].astype(int)]
        for h in np.unique(g):
            Q, m = [q for q in range(len(j['group'])) if j['group'][q] == h], g == h
            rr, kk = r[m], k[m]
            f, on = H[rr, 3], (hz[Q][:, kk] > 0).any(0)
            d = np.full(len(rr), 9999.)
            for b in back:
                for q in Q:
                    v = hz[q, np.maximum(0, kk - b)]
                    d = np.minimum(d, np.where(v > 0, cents(f, v), 9999))
            recent = np.any([(hz[Q][:, np.maximum(0, kk - b)] > 0).any(0) for b in still], 0)
            soft = (L[Q][:, kk].max(0) < -36) | (S[Q][:, kk].max(0) == 0)
            Y[rr] = np.where(on, np.where(d < 30, np.where(soft, 2, 1), np.where(d < 55, 2, 0)), np.where(recent, 2, 0))
            E[rr] = d
    return Y, E


# ---- nets of two hidden layers, in plain numpy ----

def run(net, x, scale):
    W, b = net
    out = []
    for i in range(0, len(x), 32768):
        z = x[i:i + 32768].astype(np.float32) / scale
        for q in range(len(W)):
            z = z @ W[q] + b[q]
            z = np.maximum(z, 0) if q < len(W) - 1 else z
        out.append(z[:, 0])
    return np.concatenate(out) if out else np.zeros(0, np.float32)


def tell(name, l, y, w):
    p = 1 / (1 + np.exp(-np.clip(l, -30, 30)))
    loss = -np.average(np.where(y > 0, np.log(p + 1e-9), np.log(1 - p + 1e-9)), weights=w)
    print(f'{name}: log loss {loss:.4f}, no called yes {100 * np.average(l[y == 0] > 0, weights=w[y == 0]):.2f} %, yes called no {100 * np.average(l[y > 0] <= 0, weights=w[y > 0]):.2f} %', flush=True)
    return loss


def fit(x, scale, y, w, held, hidden, epochs, name, rate, batch, start=None):
    rng, t0 = np.random.default_rng(1), time.time()
    dims = [x.shape[1], *hidden, 1]
    W = [(rng.standard_normal((a, b)) * np.sqrt(2 / a)).astype(np.float32) for a, b in zip(dims[:-1], dims[1:])]
    b = [np.zeros(n, np.float32) for n in dims[1:]]
    W[-1] *= .1
    if start:
        W, b = [[np.array(z, np.float32) for z in q] for q in start]
    A = W + b
    M, V = [np.zeros_like(p) for p in A], [np.zeros_like(p) for p in A]
    use = np.flatnonzero(~held)
    steps, k, n = max(1, epochs * (len(use) // batch)), 0, len(W)
    for _ in range(epochs):
        o = rng.permutation(use)
        for i in range(0, len(o) - batch + 1, batch):
            q = np.sort(o[i:i + batch])
            a = [x[q].astype(np.float32) / scale]
            for z in range(n):
                h = a[-1] @ W[z] + b[z]
                a.append(np.maximum(h, 0) if z < n - 1 else h)
            p = 1 / (1 + np.exp(-np.clip(a[-1][:, 0], -30, 30)))
            d = (w[q] * (p - y[q]) / batch)[:, None].astype(np.float32)
            gW, gb = [], []
            for z in range(n - 1, -1, -1):
                if z < n - 1:
                    d = d * (a[z + 1] > 0)
                gW.insert(0, a[z].T @ d)
                gb.insert(0, d.sum(0))
                d = d @ W[z].T
            k += 1
            lr, c1, c2 = rate * (.5 * (1 + np.cos(np.pi * k / steps)) * .98 + .02), 1 - .9 ** k, 1 - .999 ** k
            if k % 40 == 0:
                for m in M + V:
                    m[np.abs(m) < 1e-18] = 0        # tiny numbers are slow
            for u, g, m, v in zip(A, gW + gb, M, V):
                m *= .9
                m += .1 * g
                v *= .999
                v += .001 * g * g
                u -= lr * ((m / c1) / (np.sqrt(v / c2) + 1e-8) + 1e-5 * u * (u.ndim > 1))
    tell(f'{name}, taught ({time.time() - t0:.0f} s)', run((W, b), x[held], scale), y[held], w[held])
    return W, b


# ---- weights as the app keeps them ----

_n = lambda v: '%.4gf' % v if ('.' in '%.4g' % v or 'e' in '%.4g' % v) else '%.4g.0f' % v
_row = lambda a: '{' + ', '.join(_n(v) for v in a) + '}'
_mat = lambda q: ',\n'.join('    ' + _row(r) for r in q)
HEAD = '// Learned by model110-lab (lab/teach/learn.py) from passages of recorded and made notes. Do not edit by hand.\n'


def write_ear(path, net, inputs):
    W, b = net
    path.write_text(HEAD + f'constexpr std::size_t first = {W[0].shape[1]}, second = {W[1].shape[1]};\nconstexpr std::array<float, first> bias1{_row(b[0])};\nconstexpr std::array<float, second> bias2{_row(b[1])};\n'
                    f'constexpr float weight1[{inputs}][first] = {{\n{_mat(W[0])}\n}};\nconstexpr float weight2[first][second] = {{\n{_mat(W[1])}\n}};\nconstexpr std::array<float, second> weight3{_row(W[2][:, 0])};\nconstexpr float bias3 = {float(b[2][0]):.4f}f;\n', newline='\n')


def text(name, net):
    W, b = net
    (n, h1), h2 = W[0].shape, W[1].shape[1]
    return f'''constexpr std::array<float, {h1}> {name}Bias1{_row(b[0])};
constexpr std::array<float, {h2}> {name}Bias2{_row(b[1])};
constexpr float {name}Weight1[{n}][{h1}] = {{
{_mat(W[0])}
}};
constexpr float {name}Weight2[{h1}][{h2}] = {{
{_mat(W[1])}
}};
constexpr std::array<float, {h2}> {name}Weight3{_row(W[2][:, 0])};
constexpr float {name}Bias3 = {float(b[2][0]):.4f}f;
template <class Input> double {name}(const Input& in) noexcept {{
    std::array<float, {h1}> a = {name}Bias1; std::array<float, {h2}> b = {name}Bias2; float out = {name}Bias3;
    for (std::size_t i = 0; i < in.size(); ++i) for (std::size_t j = 0; j < a.size(); ++j) a[j] += in[i] * {name}Weight1[i][j];
    for (std::size_t i = 0; i < a.size(); ++i) if (a[i] > 0.0f) for (std::size_t j = 0; j < b.size(); ++j) b[j] += a[i] * {name}Weight2[i][j];
    for (std::size_t j = 0; j < b.size(); ++j) out += std::max(0.0f, b[j]) * {name}Weight3[j];
    return out;
}}
'''


def read(path, name=''):
    """a net out of a weights file; name: later or trusted, nothing for an ear"""
    t = open(path, encoding='utf-8').read()
    key = lambda k: name + k if name else k[0].lower() + k[1:]
    num = lambda z: np.array([float(x.rstrip('f')) for x in re.findall(r'-?\d[\d.e+-]*f', z)], np.float32)
    g = lambda k: num(re.search(r'\b' + key(k) + r'(?:\[[^\]]*\])*\s*=?\s*(\{.*?\};|-?[\d.]+f;)', t, re.S)[1])
    b1, b2 = g('Bias1'), g('Bias2')
    return [g('Weight1').reshape(-1, len(b1)), g('Weight2').reshape(len(b1), len(b2)), g('Weight3')[:, None]], [b1, b2, g('Bias3')]


# ---- putting it together ----

def gather(engine, stage, names, nth=2):
    X, Y, E, G, w = [], [], [], [], []
    for i, name in enumerate(names):
        H, x = rows(engine, stage, name)
        if engine == 'free' and stage == 'later':       # neighbours in time say the same; what the rule for silent tones decides is not taught
            keep = ((np.rint(H[:, 1] * 42).astype(int) + H[:, 0].astype(int)) % nth == 0) & (H[:, 7] > -8.99)
            H, x = H[keep], x[keep]
        y, e = (label_free if engine == 'free' else label_preset)(stage, name, H)
        k = y < 2
        X.append(x[k]); Y.append(y[k]); E.append(e[k]); G.append(H[k, 0].astype(int) + 10000 * i)
        w.append(H[k, 7] if (engine, stage) == ('free', 'ear') else np.ones(k.sum(), np.float32))
    X, Y, w = np.concatenate(X), np.concatenate(Y).astype(np.float32), np.concatenate(w)
    if (engine, stage) == ('preset', 'ear'):
        X = np.delete(X, np.s_[RIVALS[0]:RIVALS[1]], 1)
    return X, Y, np.concatenate(E), np.concatenate(G), w / w.mean()


def teach(engine, stage, names, out, epochs, hidden, start=None, rate=None, cpp=None):
    X, Y, E, G, w = gather(engine, stage, names)
    held = G % 10 == 3
    print(f'{len(X)} answers, {X.shape[1]} inputs, {100 * np.average(Y, weights=w):.0f} % yes')
    if stage == 'ear':
        tell('as it is there now', run(read((cpp or paths.CPP) / FILES[engine, stage]), X[held], 200), Y[held], w[held])
        write_ear(out, fit(X, 200, Y, w, held, hidden or [64, 32], epochs or 4, 'ear', rate or 3e-3, 1024, start and read(start)), 'Ear::inputs - Ear::rivals' if engine == 'preset' else 'Ear::inputs')
    else:
        tell('as it is there now', run(read((cpp or paths.CPP) / FILES[engine, stage], 'later'), X[held], 80), Y[held], w[held])
        a = fit(X, 80, Y, w, held, hidden or [32, 16], epochs or 6, 'later', rate or 4e-3, 2048, start and read(start, 'later'))
        k = (Y == 1) & ((E < 8) | (E > 10))
        t = fit(X[k], 80, (E[k] < 9).astype(np.float32), w[k], held[k], [16, 8], epochs or 6, 'trusted', rate or 4e-3, 2048, start and read(start, 'trusted'))
        out.write_text(HEAD + text('later', a) + text('trusted', t), newline='\n')
    print('written:', out)


def judge(engine, stage, weights, names):
    for name in names:
        X, Y, E, _, w = gather(engine, stage, [name], 3)
        if stage == 'ear':
            tell(name, run(read(weights), X, 200), Y, w)
        else:
            tell(name + ', later', run(read(weights, 'later'), X, 80), Y, w)
            k = (Y == 1) & ((E < 8) | (E > 10))
            tell(name + ', trusted', run(read(weights, 'trusted'), X[k], 80), (E[k] < 9).astype(np.float32), w[k])

"""The small nets of Poly, taught with the truth of the passages that were played.

    python -m lab.teach play <round> <free|preset> <t1,t2,...>          the engine plays teaching passages and keeps what it asked and knew
    python -m lab.teach free ear   <round/set,...> <out.inc> [--epochs 8] [--seed 1] [--mix plain|root|thin] [--from <weights.inc> --rate 0.0015]       the ear of Chromatic has a form of its own, see reader.py
    python -m lab.teach free later <round/set,...> <out.inc> [--epochs 6] [--hidden 32,16] [--chords 1] [--stopped 1] [--picked 1] [--unheard 1] [--seed 1] [--from <weights.inc> --rate 0.001]
    python -m lab.teach pupil free ear|later <round/set,...> <a.inc[*3],b.inc,...> <out.inc> [--soft 0.8]     one net that learns what several say on the mean
    python -m lab.teach shift <ear.inc|later.inc> <by> <out.inc>        an ear all of whose answers are moved by so much (`judge` says by how much they should be); a `later` that takes them for so much higher
    python -m lab.teach join <a.inc> <b.inc> <share of a> <out.inc>      two `later` as one: the weighed mean of what they say; `trusted` is that of b
    python -m lab.teach preset ear|later ...                                                 the same for the engine of presets
    python -m lab.teach judge <free|preset> <ear|later> <weights.inc> <round/set,...>        log loss on passages it was not taught with
    python -m lab.teach mono ...                                                             the scale of Mono, see `python -m lab.teach mono`

A round/set may be followed by *0.5: then it counts half.
--app <folder>: with the engine in that folder (a copy of the app's cpp), for playing and for comparing.

ear: is there a tone here, beside the others that are already accepted? (one look)     later: does it sound now, after all that was heard so far?
trusted (taught together with later): is its pitch right within 10 cents?

Truth of an answer: a tone lies there: yes | nothing within 55 cents, now or a moment ago: no | in between, too soft to be heard, just stopped: left out.
--chords, --stopped, --picked: how many times more a moment of accompaniment, of a passage in which the hand stops some strings, or of one in which they are plucked one after another counts than any other.
--unheard: how much a true tone counts that poly/score.py does not ask for (hardly to be seen, or with every line on a harmonic of another tone). Below 1 the lesson is also weighed as the
score weighs it: a no counts for the time that can be seen, a yes for the time that must be heard.
--mix: how much the instruments count: as often as they come (plain), by the root of their share (root), or bars, tines and recorded notes three times (thin). One teacher
of each kind and a pupil of their mean: see teach.md, 0.3.1-dev3.
--seed: another beginning, another net. Four of them differ enough that their mean is clearly better than each; a pupil keeps two thirds of that.
One clip in ten is held out; the printed log loss is that of the held out ones."""
import json, re, time
import numpy as np
from .. import paths
from ..poly.passages import SETS
from ..poly.run import where
from . import reader

ROWS = paths.DATA / 'teach/rows'
EAR_FACTS, EAR_UNIT = [0, 1, 2, 3, 10, 15, 18], 1 / 7    # the facts of `later` (Chromatic) that are answers of the ear, and the scale they are told in
FILES = {('free', 'ear'): 'poly/reader_weights.inc', ('free', 'later'): 'poly/crowd_weights.inc', ('preset', 'ear'): 'poly/ear_weights.inc', ('preset', 'later'): 'poly/chorus_weights.inc'}
THIN = ('bar', 'xy', 'gk', 'bf', 'vz', 'az', 'bz', 'ps')         # made bars and tines, and every recorded instrument that is plucked or struck but the piano
JUMP = 60                       # cents from one fiftieth of a second to the next: no peg and no slide goes so fast. The string was fingered anew, and its old tone is over
NO_LESSON = {'tb', 'ti'}         # tubular bells and timpani: the pitch that is written is one line among several as strong, at 0.6 and 1.5 times it; every eighth no would be said of such a line (other instruments: 0 to 4 in 100)
cents = lambda a, b: 1200 * np.abs(np.log2(np.maximum(a, 1e-6) / np.maximum(b, 1e-6)))


def sizes(round=None, cpp=None):
    """how many inputs the ear has and how many facts each second stage is told: of an engine (as its weights say) or of a round that was played"""
    if cpp:
        return dict(ear=reader.HARMONICS * reader.EACH + reader.WHOLE, preset_ear=read(cpp / FILES['preset', 'ear'])[0][0].shape[0], free=read(cpp / FILES['free', 'later'], 'later')[0][0].shape[0], preset=read(cpp / FILES['preset', 'later'], 'later')[0][0].shape[0])
    return json.load(open(paths.need(ROWS / round / 'sizes.json', 'What this round is made of')))


def rows(engine, stage, name):
    """heads (clip, second, ..., hertz, ...) and inputs of one set of one round"""
    width = 32 + sizes(name.split('/')[0])[engine if stage != 'ear' else 'ear' if engine == 'free' else 'preset_ear']
    p = paths.need(ROWS / name.split('/')[0] / f"{name.split('/')[1]}.{0 if stage == 'ear' else 1}", 'What the engine asked (python -m lab.teach play)')
    raw = np.fromfile(p, np.uint8)
    if len(raw) % width:
        raise SystemExit(f'{p} does not consist of rows of {width} bytes: it was played by an engine with other inputs, or is not finished')
    raw = raw.reshape(-1, width)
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


def _no_lesson(name, H, kinds=()):
    """which rows come from clips that teach nothing: of instruments in NO_LESSON, or of these kinds"""
    s = name.split('/')[1]
    return np.array([j.get('kind') in kinds or bool(NO_LESSON & set(j.get('inst', '').split('-'))) for j in json.load(open(where(s) / f'{s}.json'))])[H[:, 0].astype(int)]


def label_free(stage, name, H):
    """Y: 1 yes, 0 no, 2 left out. E: cents beside the truth of the last moments"""
    Y, E = np.full(len(H), 2, np.uint8), np.full(len(H), 9999., np.float32)
    span, reach = (lambda h: h[:, 4], 12.) if stage == 'ear' else (lambda h: np.full(len(h), .25), 25.)
    for r, j, hz, L, S, k in _clips(name, H):
        lh, f = np.where(hz > 0, 1200 * np.log2(np.maximum(hz, 1e-6)), -1e7), 1200 * np.log2(H[r, 3])
        now = np.abs(lh[:, k] - f)
        close, late = now.copy(), np.full(now.shape, 1e7)
        note = np.cumsum(np.concatenate([np.zeros((len(lh), 1), int), np.abs(np.diff(lh, axis=1)) > JUMP], 1), 1)      # which one this is, of those the string sounds one after another
        for b in (3, 6, 9, 12, 15, 20, 25, 30):
            q = np.maximum(0, k - b)
            d = np.abs(lh[:, q] - f)
            close = np.where((b * .02 <= span(H[r]))[None] & (note[:, k] == note[:, q]), np.minimum(close, d), close)
            late = np.where((b * .02 <= np.maximum(.3, span(H[r])))[None], np.minimum(late, d), late)
        on = lh[:, k] > -1e6
        yes = (on & (close < reach) & (L[:, k] >= -36) & (S[:, k] >= 1)).any(0)
        some = ((on & (np.minimum(now, close) < 55)) | (late < 55)).any(0)
        Y[r] = np.where(yes, 1, np.where(some, 2, 0))
        E[r] = np.where(on, close, 1e4).min(0)
    Y[_no_lesson(name, H)] = 2
    return Y, E


def audible(name, H):
    """which rows lie at a tone that the score asks for, from its first moment on (two clear lines, one of them its own, not more than 30 dB below the loudest); and the time that must be
    heard as a share of the time that can be seen"""
    out, must, seen = np.zeros(len(H), bool), 0, 0
    before = lambda A: np.maximum(A, A[:, np.maximum(0, np.arange(A.shape[1]) - 5)])
    s = name.split('/')[1]
    Z = np.load(where(s) / f'{s}.npz')
    for r, j, hz, L, S, k in _clips(name, H):
        clear, own = (hz > 0) & (before(S) >= 2) & (before(L) >= -30), before(Z[j['id'] + '/own']) >= 1
        seen, must = seen + clear.sum(), must + (clear & own).sum()
        out[r] = ((cents(hz[:, k], H[r, 3]) <= 45) & (clear & own)[:, k]).any(0)
    return out, must / max(1, seen)


def label_preset(stage, name, H):
    """here a question belongs to a string of the preset (H[:, 2]); strings with the same target are one. Where another tone sounds than that of the string, a no would be a lie: one string is fingered so that it
    sounds like the open one beside it, or somebody else plays along. Such questions are left out, and chords that change altogether"""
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
        other = np.min([cents(H[r, 3], v).min(0) for v in (np.where(hz[:, b] > 0, hz[:, b], 1e-6) for b in (np.maximum(0, k - x) for x in (0, 3, 6, 9, 12, 15)))], 0)
        Y[r] = np.where((Y[r] == 0) & (other < 55), 2, Y[r])
    Y[_no_lesson(name, H, ('play',)) | (_chords(name, H) if name.split('/')[1] in ('l2', 'd2') else False)] = 2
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


def fit(x, scale, y, w, held, hidden, epochs, name, rate, batch, start=None, seed=1):
    rng, t0 = np.random.default_rng(seed), time.time()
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

def _kind(name, *kinds):
    """which clips of a set are of one of these kinds"""
    s = name.split('/')[1]
    return np.array([j['kind'] in kinds for j in json.load(open(where(s) / f'{s}.json'))])


def _chords(name, H):
    """which rows come from chords that change"""
    s = name.split('/')[1]
    J, clip = json.load(open(where(s) / f'{s}.json')), H[:, 0].astype(int)
    if s not in ('l2', 'd2'):
        return np.array([j['kind'] == 'play' for j in J])[clip]
    # four quarters of 16 s; Ap: instrument A plays accompaniment; a tuning (t) lasts two quarters
    K = np.array([[p == 'p' for p in j['family'][1::2] for _ in range(2 if p == 't' else 1)] for j in J])
    return K[clip, np.minimum(3, H[:, 1] // 16).astype(int)]


def _share(name):
    """n1/t1*0.5: this set of this round counts half"""
    a, _, b = name.partition('*')
    return a, float(b or 1)


def gather(engine, stage, names, nth=2, chords=1.0, stopped=1.0, picked=1.0, unheard=1.0):
    X, Y, E, G, w = [], [], [], [], []
    for i, name in enumerate(names):
        name, share = _share(name)
        H, x = rows(engine, stage, name)
        if engine == 'free' and stage == 'later':       # neighbours in time say the same; what the rule for silent tones decides is not taught
            keep = ((np.rint(H[:, 1] * 42).astype(int) + H[:, 0].astype(int)) % nth == 0) & (np.abs(H[:, 7] + 9) > 1e-5)
            H, x = H[keep], x[keep]
        y, e = (label_free if engine == 'free' else label_preset)(stage, name, H)
        k = y < 2
        X.append(x[k]); Y.append(y[k]); E.append(e[k]); G.append(H[k, 0].astype(int) + 10000 * i)
        v = H[k, 7] if (engine, stage) == ('free', 'ear') else np.where(_chords(name, H[k]), chords, 1.0) if chords != 1 else np.ones(k.sum(), np.float32)
        for times, kinds in ((stopped, ('hush',)), (picked, ('pick', 'cross'))):
            v = v * np.where(_kind(name, *kinds)[H[k, 0].astype(int)], times, 1.0) if times != 1 else v
        if (engine, stage) == ('free', 'later') and unheard != 1:
            asked, heard = audible(name, H[k])
            v = v * np.where(y[k] == 0, heard, np.where(asked, 1.0, unheard))
        w.append(v * share)
    X, Y, w = np.concatenate(X), np.concatenate(Y).astype(np.float32), np.concatenate(w)
    return X, Y, np.concatenate(E), np.concatenate(G), (w / w.mean()).astype(np.float32)


def mixture(names, G, w, how):
    """the weights of the rows with the instruments mixed otherwise (--mix); made notes in passages of bars only are bars"""
    if how == 'plain':
        return w
    kind = np.empty(len(G), 'U8')
    for i, name in enumerate(names):
        s = _share(name)[0].split('/')[1]
        k = np.array([j['inst'].split('-')[0] for j in json.load(open(where(s) / f'{s}.json'))])
        m = G // 10000 == i
        kind[m] = np.where(k == 'sy', 'bar' if SETS[s].get('bars') else 'sy', k)[G[m] % 10000] if s in SETS else k[G[m] % 10000]
    if how == 'thin':
        v = w * np.where(np.isin(kind, THIN), 3, 1)
    else:
        v = w.astype(float)
        for k in np.unique(kind):
            v[kind == k] *= (w[kind == k].sum() / w.sum()) ** -.5
    return (v / v.mean()).astype(np.float32)


def join(a, b, share, out):
    """The cells of both stand side by side in one net, which says exactly share * a + (1 - share) * b. Costs no code, only numbers."""
    A, B = read(a, 'later'), read(b, 'later')
    (p, q), (r, s) = A[0][1].shape, B[0][1].shape
    W2 = np.zeros((p + r, q + s), np.float32)
    W2[:p, :q], W2[p:, q:] = A[0][1], B[0][1]
    net = ([np.concatenate([A[0][0], B[0][0]], 1), W2, np.concatenate([share * A[0][2], (1 - share) * B[0][2]])],
           [np.concatenate([A[1][0], B[1][0]]), np.concatenate([A[1][1], B[1][1]]), share * A[1][2] + (1 - share) * B[1][2]])
    note = f'// later(): two nets side by side, {p}-{q} of 0.2.1 and {r}-{s} taught with long passages, weighed {share:.3f} : {1 - share:.3f}. The zeros between them are no mistake; do not teach further from this file.\n'
    out.write_text(HEAD + note + text('later', net) + text('trusted', read(b, 'trusted')), newline='\n')
    print('written:', out)


def fitted(net, n, stage):
    """a net that was taught with fewer inputs, beside one that has more: what it never heard of counts nothing for it"""
    W, b = net
    more = n - W[0].shape[0]
    if not more:
        return net
    at = W[0].shape[0] - 26 if stage == 'ear' else W[0].shape[0]
    return [np.concatenate([W[0][:at], np.zeros((more, W[0].shape[1]), np.float32), W[0][at:]]), *W[1:]], b


def teach(engine, stage, names, out, epochs, hidden, start=None, rate=None, cpp=None, chords=1.0, stopped=1.0, picked=1.0, seed=1, masters='', soft=0.8, unheard=1.0, mix='plain'):
    """masters: weights files whose mean answer is taught (soft: how much of the lesson is theirs, the rest is the truth), each with *<how much it counts>"""
    X, Y, E, G, w = gather(engine, stage, names, chords=chords, stopped=stopped, picked=picked, unheard=unheard)
    held, n, L = G % 10 == 3, X.shape[1], Y
    if (engine, stage) == ('free', 'ear'):
        return teach_reader(X, Y, w, held, out, epochs or 8, rate or 3e-3, cpp, seed, masters, soft, mixture(names, G, w, mix), start)
    net, scale = '' if stage == 'ear' else 'later', 200 if stage == 'ear' else 80
    print(f'{len(X)} answers, {n} inputs, {100 * np.average(Y, weights=w):.0f} % yes')
    tell('as it is there now', run(fitted(read((cpp or paths.CPP) / FILES[engine, stage], net), n, stage), X[held], scale), Y[held], w[held])
    if masters:
        M = [(q.partition('*')[0], float(q.partition('*')[2] or 1)) for q in masters.split(',')]
        said = sum(c * run(fitted(read(f, net), n, stage), X, scale) for f, c in M) / sum(c for _, c in M)
        tell('what the masters say', said[held], Y[held], w[held])
        L = np.where(held, Y, soft / (1 + np.exp(-np.clip(said, -30, 30))) + (1 - soft) * Y).astype(np.float32)
    if stage == 'ear':
        write_ear(out, fit(X, scale, L, w, held, hidden or [96, 48], epochs or 8, 'ear', rate or 3e-3, 1024, start and read(start), seed), 'Ear::inputs')
    else:
        a = fit(X, scale, L, w, held, hidden or [32, 16], epochs or 6, 'later', rate or 4e-3, 2048, start and read(start, 'later'), seed)
        k = (Y == 1) & ((E < 8) | (E > 10))
        t = fit(X[k], scale, (E[k] < 9).astype(np.float32), np.ones(k.sum(), np.float32), held[k], [16, 8], 6, 'trusted', rate or 4e-3, 2048, start and read(start, 'trusted'), seed)
        out.write_text(HEAD + text('later', a) + text('trusted', t), newline='\n')
    print('written:', out)


def teach_reader(X, Y, w, held, out, epochs, rate, cpp, seed, masters, soft, mixed, start=None):
    """the ear of Chromatic; mixed: how much each row counts in the lesson (w: in the figures that are printed)"""
    t0, L = time.time(), Y
    print(f'{len(X)} answers, {X.shape[1]} inputs, {100 * np.average(Y, weights=w):.0f} % yes')
    tell('as it is there now', reader.run(reader.read((cpp or paths.CPP) / FILES['free', 'ear']), X[held]), Y[held], w[held])
    if masters:
        M = [(q.partition('*')[0], float(q.partition('*')[2] or 1)) for q in masters.split(',')]
        said = sum(c * reader.run(reader.read(f), X) for f, c in M) / sum(c for _, c in M)
        tell('what the masters say', said[held], Y[held], w[held])
        L = (soft / (1 + np.exp(-np.clip(said, -30, 30))) + (1 - soft) * Y).astype(np.float32)
    P = reader.fit(X, L, mixed, held, epochs, rate, seed=seed, start=start and reader.read(start))
    tell(f'ear, taught ({time.time() - t0:.0f} s)', reader.run(P, X[held]), Y[held], w[held])
    reader.write(out, P, HEAD)
    print('written:', out)


def shift(weights, by, out):
    """An ear: every answer is by so much higher. A `later`: it takes every answer of the ear for so much higher than it is."""
    t = open(weights, encoding='utf-8').read()
    if 'nearWeight' in t:
        reader.write(out, reader.shift(reader.read(weights), by), HEAD)
    elif 'laterBias1' in t:
        W, b = read(weights, 'later')
        out.write_text(HEAD + text('later', (W, [b[0] + by * EAR_UNIT * W[0][EAR_FACTS].sum(0), *b[1:]])) + text('trusted', read(weights, 'trusted')), newline='\n')
    else:
        W, b = read(weights)
        write_ear(out, (W, [*b[:2], b[2] + by]), 'Ear::inputs')
    print('written:', out)


def judge(engine, stage, weights, names):
    for name in names:
        X, Y, E, _, w = gather(engine, stage, [name], 3)
        if stage == 'ear':
            said = reader.run(reader.read(weights), X) if engine == 'free' else run(read(weights), X, 200)
            tell(name, said, Y, w)
            loss = {by: np.average(np.logaddexp(0, said + by) - Y * (said + by), weights=w) for by in np.arange(-10, 11) / 20}
            by = min(loss, key=loss.get)
            print(f'    lowest, {loss[by]:.4f}, with all answers moved by {by:+.2f}')
        else:
            tell(name + ', later', run(read(weights, 'later'), X, 80), Y, w)
            k = (Y == 1) & ((E < 8) | (E > 10))
            tell(name + ', trusted', run(read(weights, 'trusted'), X[k], 80), (E[k] < 9).astype(np.float32), w[k])

"""Long sittings: one engine that listens on while the playing changes. All other sets start a new engine for every clip and cannot show what a long past does.

    python -m lab.poly.sittings make [set ...]              the passages (docs/poly-tests.md says how long it takes)
    python -m lab.poly.sittings play <tag> [set ...] [--app ...]        plays them, results under this name
    python -m lab.poly.sittings score <tag> [<tag> ...]     side by side, the first one is what the others are compared with

A room is one noise that goes round in 16 s without a seam; in every room lie the same number of instruments, each with its tuning, loudness and
colour, and each plays some pieces, its pegs staying where the piece before left them. At the end of each piece the hand stops the strings; 0.9 to
3.3 s pass until the next stroke. So the pieces of a room can follow one another in any order. What they are, a letter each:
s session (16 s: single strings, strums, now and then a peg)   p accompaniment, chords that change (16 s)   t all strings tuned one after another (32 s)

humps1, humpl1: ps1 and pl1 again, but every room hums: does its noise come up as a tone in the short breaks of the playing?

How a room is played: runs: every instrument its pieces in a row, then the next one | change: another instrument after every piece | fresh: a new
engine for every piece. The real accompaniments (gsdev, gsseal, techseal) are played as three sittings each.

To teach with, one clip each of 64 s: l1 (sessions, the instrument changes), l2 (chords, then strings that ring, tunings); d2: as l2, to judge by."""
import collections, json, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from .. import engine, paths
from . import passages as P, score as S, run

OUT, RESULTS, SR, N16 = P.OUT, paths.DATA / 'poly/out', 48000, 16 * 48000
#            instruments, seed, rooms, instruments in each, pieces, what they are, the noise if it is the same in all rooms
ROOMS = dict(p1=('dev', 5201, 6, 12, 3, 's'), ps1=('dev', 5204, 6, 8, 2, 'ps'), tu1=('dev', 5202, 6, 6, 2, 'ts'), pl1=('dev', 5203, 6, 6, 2, 'p'),
             humps1=('dev', 9501, 6, 6, 2, 'ps', 'hum'), humpl1=('dev', 9502, 6, 4, 2, 'p', 'hum'),
             p9=('test', 9301, 6, 12, 3, 's'), ps9=('test', 9304, 6, 8, 2, 'ps'), tu9=('test', 9302, 6, 6, 2, 'ts'), pl9=('test', 9303, 6, 6, 2, 'p'))
REAL = ['gsdev', 'gsseal', 'techseal']
LONG = dict(l1=('teach', 6101, 56), l2=('teach', 6202, 60), d2=('dev', 6303, 30))
NOISES = ['white', 'air', 'hum', 'air', 'white', 'hum']
KIND = dict(s='session', p='play', t='tune')
WAYS = dict(l1=['As As Bs Cs', 'As Bs Cs Ds', 'As Bs As Bs', 'As As As Bs', 'As Bs Bs Cs', 'As Bs Cs As', 'As As As As'],
            l2=['Ap As Ap As', 'Ap Ap As As', 'At As As', 'Ap At As', 'As Ap Bs Bs', 'Ap Bs As Bp', 'At Bp Bs', 'Ap Bp Cs As', 'As Bs Bp As', 'At Bt'])
HELD = ('mi', 'po', 'ro', 'ac', 'wi', 'hm', 'bo')           # nothing to pluck, or the owner's


def _loop(g, kind):
    """16 s of noise whose end fits its beginning, rms 1"""
    w = g.standard_normal(N16)
    if kind == 'air':
        f = np.fft.rfftfreq(N16, 1 / SR)
        w = np.fft.irfft(np.fft.rfft(w) / (1 + 1j * f / g.uniform(150, 900)), N16) + .05 * g.standard_normal(N16)
    elif kind == 'hum':
        t, whole = np.arange(N16) / SR, lambda f: np.round(f * 16) / 16
        f, w = whole(g.choice([50, 60, 33.35, g.uniform(20, 125)])), .025 * w
        for k in range(1, 14):
            w = w + P.db(g.uniform(-24, 0)) * np.sin(2 * np.pi * f * k * t + g.uniform(0, 6.28)) * (1 + .1 * np.sin(2 * np.pi * whole(g.uniform(.1, 3)) * t))
    return w / np.sqrt(np.mean(w ** 2))


def _floor(g, kind):
    return min(g.uniform(-38, -22) - (g.uniform(34, 52) if kind == 'white' else g.uniform(16, 40)), -50.0)


def _tool(g, what):
    """an instrument as it lies there"""
    return dict(what=what, a4=440 if g.random() < .7 else g.uniform(432, 445), level=g.uniform(-38, -22), eq=[int(x) for x in g.integers(0, 2 ** 31, 2)], useeq=bool(g.random() < .6), det=None)


def _room(a):
    split, seed, r, i, pieces, plan, *noises = a
    g, nk = np.random.default_rng([seed, r]), (noises or NOISES)[r % len(noises or NOISES)]
    noise = _loop(g, nk)
    floor, out = _floor(g, nk), []
    g = np.random.default_rng([seed, r, i, 5])
    while True:
        w = P.preset(g)
        if w[2] not in HELD and ('p' not in plan or 3 <= len(w[1]) <= 6):
            break
    t = _tool(g, w)
    for k in range(pieces):
        kind = KIND[plan[k % len(plan)]]
        fix = dict(t, nk=nk, floor=floor, noise=np.tile(noise, 2), gap=float(g.uniform(.3, 2.5)))
        info, b, d = P.make((kind, (r * 100 + i) * 10 + k), fix)
        t['det'] = [float(z) for z in g.uniform(-3, 3, len(w[1]))] if kind == 'tune' else fix['end']
        info.update(id=f'r{r}i{i:02d}{"abcdefgh"[k]}_{w[0]}_{w[2]}', room_no=r, tool=i, piece=k)
        out.append((info, b, {info['id'] + '/' + q.split('/')[-1]: v for q, v in d.items()}))
    return out


def _clip(a):
    """64 s in one clip; a row for every string of every instrument"""
    name, seed, i = a
    ways = WAYS['l1' if name == 'l1' else 'l2']
    g, way, tools = np.random.default_rng([seed, i, 77 if name == 'l1' else 78]), ways[i % len(ways)].split(), {}
    if name != 'l1':
        nk = NOISES[:4][int(g.integers(4))]
        noise = _loop(g, nk)
        floor = _floor(g, nk)
    chords = {w[0] for w in way if w[1] == 'p'}
    for w, _ in way:
        while w not in tools:
            t = _tool(g, P.preset(g))
            if t['what'][2] in HELD or (w in chords and not 3 <= len(t['what'][1]) <= 6):
                continue
            if name != 'l1' or t['what'][2] == 'sy' or all(t['what'][2] != o['what'][2] for o in tools.values()):
                tools[w] = t
    if name == 'l1':
        nk = NOISES[:4][int(g.integers(4))]
        floor, noise = _floor(g, nk), P.noise(g, 4 * N16, nk)
    first, rows = {}, 0
    for w, _ in way:
        if w not in first:
            first[w] = rows
            rows += len(tools[w]['what'][1])
    out = {k: np.zeros((rows, 3200), np.float32 if k in ('hz', 'level') else np.int16) for k in ('hz', 'level', 'seen', 'own')}
    out['level'][:] = -140
    pcm, voices, note, at = [], [], '', 0
    for k, (w, what) in enumerate(way):
        here = noise[at * SR:(at + 16) * SR] if name == 'l1' else np.tile(noise, 2)
        fix = dict(tools[w], nk=nk, floor=floor, noise=here, gap=float(g.uniform(.3, 2.5)))
        info, b, d = P.make((KIND[what], i * 10 + k), fix)
        q0, k0 = first[w], at * SR // 960
        tools[w]['det'] = [float(z) for z in g.uniform(-3, 3, len(tools[w]['what'][1]))] if what == 't' else fix['end']
        pcm.append(b)
        note += f'| {w}{what} {info["inst"]}: {info["note"][:60]}'
        for key, v in d.items():
            key = key.split('/')[-1]
            out[key][q0:q0 + len(v), k0:k0 + v.shape[1]] = v
        for v in info['voices']:
            voices.append(dict(v, q=v['q'] + q0, at=round(v['at'] + at, 4), stop=None if v.get('stop') is None else round(v['stop'] + at, 4)))
        at += len(b) // 4 // SR
    tg = [float(P.hz(m) * tools[w]['a4'] / 440) for w in first for m in tools[w]['what'][1]]
    id = f'{name}_{"".join(way)}_{"-".join(tools[w]["what"][2] for w in first)}_{i}'
    info = dict(id=id, kind='session', family=''.join(way), inst='-'.join(tools[w]['what'][2] for w in first), targets=[round(t, 4) for t in tg], strings=rows, rows=rows,
                group=list(range(rows)), noise=nk, room=round(floor, 1), strong=int(g.random() < .5), note=note, voices=voices)
    return [(info, b''.join(pcm), {f'{id}/{k}': v for k, v in out.items()})]


def make(name):
    split, seed, count, *plan = ROOMS.get(name) or LONG[name]
    r = P.recipe(split, seed, strange=0, session=1, hands=split == 'teach', quick=name in ('l2', 'd2'))
    paths.need(f"{r['sources']}/tracks.npz", 'The single notes for passages (python -m lab.poly sources ' + ('teach' if split == 'teach' else 'open') + ')')
    OUT.mkdir(parents=True, exist_ok=True)
    what, todo = (_room, [(split, seed, q, i, *plan[1:]) for q in range(count) for i in range(plan[0])]) if name in ROOMS else (_clip, [(name, seed, i) for i in range(count)])
    J, D, off, t0 = [], {}, 0, time.time()
    with ProcessPoolExecutor(paths.JOBS, initializer=P._start, initargs=(r,)) as ex, open(OUT / f'{name}.f32', 'wb') as pcm, open(OUT / f'{name}.jobs', 'w', newline='\n') as jobs:
        for done in ex.map(what, todo, chunksize=1):
            for info, b, d in done:
                n, t = len(b) // 4, info['targets'] if name in ROOMS else [220., 330.]
                pcm.write(b)
                jobs.write(f"{info['id']} {info['strong']} 1 48000 {off} {n} 1 {len(t)} " + ' '.join('%.4f' % x for x in t) + '\n')
                off += n
                J.append(info)
                D.update(d)
    json.dump(J, open(OUT / f'{name}.json', 'w'))
    np.savez_compressed(OUT / f'{name}.npz', **D)
    print(f'{name}: {len(J)} passages, {off / SR:.0f} s, made in {time.time() - t0:.0f} s', flush=True)


# ---- playing ----

def _orders(J, how):
    """lists of ids: one list, one engine"""
    ids = [i for i, j in J.items() if j['kind'] != 'room']
    if how == 'fresh':
        return [[i] for i in ids]
    if 'room_no' not in J[ids[0]]:
        return [ids[q::3] for q in range(3)]
    R, g, out = collections.defaultdict(lambda: collections.defaultdict(list)), np.random.default_rng(77), []
    for i in ids:
        R[J[i]['room_no']][J[i]['tool']].append(i)
    for T in R.values():
        if how == 'runs':
            out.append([i for t in g.permutation(sorted(T)) for i in T[int(t)]])
            continue
        left, last, o = {t: list(v) for t, v in T.items()}, None, []
        while any(left.values()):
            c = [t for t in left if left[t] and t != last] or [t for t in left if left[t]]
            w = np.array([len(left[t]) for t in c], float) ** 2
            last = c[int(g.choice(len(c), p=w / w.sum()))]
            o.append(left[last].pop(0))
        out.append(o)
    return out


_E = _T = None


def _start(path, home, name):
    global _E, _T
    _E = engine.Engine(path=path)
    J, Z = S.truth(home, name)
    _T = {j['id']: j for j in J}, Z, {q[0]: q for q in run.jobs_of(home, name)}, home / f'{name}.f32'


def _sit(ids):
    J, Z, Q, sound = _T
    out, base, false = {}, 0, collections.defaultdict(list)
    for k, i in enumerate(ids):
        _, _, mic, rate, off, n, _ = Q[i]
        z = _E.raw(np.fromfile(sound, '<f4', n, offset=4 * off), rate, mode='poly', gain=engine.GAIN * mic, fresh=k == 0)
        ti, tc, T, a = [], [], [], 0
        while a < len(z):
            m = int(z[a + 3])
            ti.append((z[a] - base) / rate)
            tc.append((z[a + 1] - base) / rate)
            T.append([(round(z[b + 1] or -z[b + 2], 3), 1.0, z[b] == 3) for b in range(a + 4, a + 4 + 4 * m, 4) if z[b]])
            a += 4 + 4 * m
        base += n
        wrong = []
        r, _, first = S.clip(J[i], Z, (np.array(ti), np.array(tc), T), wrong)
        dt = float(np.median(np.diff(ti)))
        r['oldmissed'] = dt * sum(w[1] == 'miss' and w[6] > 2 for w in wrong)          # of tones struck more than 2 s ago
        out[i] = dict(r), first
        for w in wrong:
            if w[1] == 'false':
                false[round(24 * np.log2(w[2] / 20))].append((w[2], i, dt))
    for v in false.values():            # the same wrong pitch for more than 3 s of a sitting: a line of the room, or a harmonic
        if sum(d for _, _, d in v) > 3 and np.std(1200 * np.log2([h for h, _, _ in v])) < 6:
            for _, i, d in v:
                out[i][0]['stands'] = out[i][0].get('stands', 0.) + d
    return out


PLAN = [('p1', 'runs'), ('p1', 'change'), ('ps1', 'runs'), ('tu1', 'runs'), ('pl1', 'runs'), ('humps1', 'runs'), ('humpl1', 'runs'), *((n, 'runs') for n in REAL), ('p1', 'fresh'), ('ps1', 'fresh'), ('tu1', 'fresh'), ('pl1', 'fresh')]


def play(tag, names, cpp=None):
    path = engine.build(cpp)
    for name, how in PLAN + [(n, h) for n in names if n in ROOMS and n not in dict(PLAN) for h in ('runs', 'change', 'fresh')]:
        if names and name not in names:
            continue
        home, t0 = run.where(name), time.time()
        if not home:
            print(f'{name}: not there yet, left out (python -m lab.poly.sittings make {name})')
            continue
        J = {j['id']: j for j in S.truth(home, name)[0]}
        with ProcessPoolExecutor(paths.JOBS, initializer=_start, initargs=(path, home, name)) as ex:
            R = {i: r for part in ex.map(_sit, _orders(J, how)) for i, r in part.items()}
        (RESULTS / tag).mkdir(parents=True, exist_ok=True)
        pickle.dump(R, open(RESULTS / tag / f'{name}.{how}.pkl', 'wb'))
        print(f'{name} {how}: {len(R)} pieces in {time.time() - t0:.0f} s', flush=True)


def _add(rows):
    c = collections.Counter()
    for r in rows:
        c.update(r)
    return c


def compare(A, B, group, n=4000):
    """cost of B minus cost of A, and 95 % by drawing the instruments again (all pieces of one stay together)"""
    G = collections.defaultdict(list)
    for i in A:
        if i in B:
            G[group(i)].append(i)
    f = lambda z: 100 - 100 * z[..., 1] / z[..., 0] + 100 * z[..., 2] / z[..., 3]
    a, b = (np.array([[_add([X[i][0] for i in v])[k] for k in ('must', 'found', 'false', 'seen')] for v in G.values()], float) for X in (A, B))
    W = np.random.default_rng(1).multinomial(len(a), np.ones(len(a)) / len(a), n)
    return f(b.sum(0)) - f(a.sum(0)), *np.percentile(f(W @ b) - f(W @ a), [2.5, 97.5])


def score(tags):
    L = lambda t, n, h: pickle.load(open(p, 'rb')) if (p := RESULTS / t / f'{n}.{h}.pkl').exists() else None
    show = lambda R: (lambda r, x: f'{x["missed"]:5.1f} /{x["false"]:5.1f} ({x["cost"]:5.1f}) {100 * r["oldmissed"] / r["must"]:4.1f} {r["stands"]:4.0f}')(*(lambda r: (r, S.figures(r)))(_add([q[0] for q in R.values()])))
    print('missed / false (cost), then: tones struck more than 2 s ago that are missed, in % of all that must be heard; seconds in which a wrong tone stood that stood for more than 3 s of a sitting; the difference of the cost, 95 %')
    print(f'{"":16}' + ''.join(f'{t[:24]:>31}' + ' ' * 22 * (k > 0) for k, t in enumerate(tags)))
    for name, how in dict.fromkeys(PLAN + sorted({tuple(p.stem.split('.')) for t in tags for p in (RESULTS / t).glob('*.*.pkl')})):
        R = [L(t, name, how) for t in tags]
        if not R[0]:
            continue
        J = {j['id']: j for j in S.truth(run.where(name), name)[0]}
        group = lambda i: (J[i].get('room_no', i), J[i].get('tool', 0))
        o = f'{name + " " + how:16}{show(R[0]):>31}'
        for r in R[1:]:
            o += f'{show(r):>31}' + (' {:+5.1f} [{:+5.1f} {:+5.1f}] '.format(*compare(R[0], r, group))) if r else f'{"-":>31}' + ' ' * 22
        print(o)


def main(a):
    what, cpp = a[0] if a else '', None
    if '--app' in a:
        i = a.index('--app')
        cpp = Path(a[i + 1])
        cpp = cpp / 'app/src/main/cpp' if (cpp / 'app').exists() else cpp
        paths.need(cpp / 'tuner.hpp', 'An engine')
        del a[i:i + 2]
    names = [x for x in a[1:] if x in ROOMS or x in LONG or x in REAL]
    tags = [x for x in a[1:] if x not in names]
    if what == 'make' and not tags:
        for n in names or [n for n in ROOMS if n[-1] == '1']:
            make(n)
    elif what == 'play' and len(tags) == 1:
        play(tags[0], names, cpp)
    elif what == 'score' and tags:
        score(tags)
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])

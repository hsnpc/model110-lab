"""python -m lab.mono make [set ...]              makes the public test sets (about five minutes, 2.7 GB in DATA)
python -m lab.mono play <tag> [set ...] [--app <repository or cpp folder>]    plays them with an engine, results under this name
python -m lab.mono score <tag> [<tag> ...] [set ...]                          figures side by side; `baseline` is a tag too
python -m lab.mono clips <tag> [<tag>] <set> [<clip>]                         the clips in which most goes wrong, or that differ most between
                                                                              two results; or one clip over time
python -m lab.mono check [set ...] [--app ...]                                plays today's app and sets it against baseline/mono.json
python -m lab.mono keep <tag>                                                 makes these results the new baseline/mono.json"""
import json, sys, time
from pathlib import Path
from .. import engine, paths
from . import score as S, sets

ROOMS = [sets.OUT, paths.PRIVATE / 'sets/mono']         # the second only on the owner's computer
RESULTS = paths.DATA / 'mono/out'
BASELINE = paths.HOME / 'baseline/mono.json'
ALL = list(sets.SETS) + ['vary', 'order', 'start1']


def where(name):
    return next((d for d in ROOMS if (d / f'{name}.jobs').exists()), None)


def play(tag, names, cpp=None):
    d = RESULTS / tag
    d.mkdir(parents=True, exist_ok=True)
    for name in names:
        home = where(name)
        if not home:
            print(f'{name}: ' + ("the owner's recordings are not here, left out" if name not in sets.SETS else 'not made yet (python -m lab.mono make), left out'))
            continue
        t0, jobs = time.time(), [l.split() for l in open(home / f'{name}.jobs')]
        todo = [(str(home / f'{name}.f32'), int(o), int(n), int(r), dict(mode='mono', strong=int(st), gain=engine.GAIN if mic == '1' else 0)) for _, st, mic, r, o, n in jobs]
        cpu = hops = 0
        with open(d / f'{name}.txt', 'w', newline='\n') as f:
            for (id, *_), (z, sec) in zip(jobs, engine.play_all(todo, cpp)):
                z = z.reshape(-1, 8)
                cpu, hops = cpu + sec, hops + len(z)
                f.write(id + ''.join(f' {int(a)}:{h if k == 1 else 0:.4f}' for a, _, _, _, k, h, _, _ in z) + '\n')
        sound = sum(int(j[5]) / int(j[3]) for j in jobs)
        print(f'{name}: {len(jobs)} clips, {sound:.0f} s of sound in {time.time() - t0:.0f} s, {1000 * cpu / hops:.2f} ms of processor time a hop', flush=True)


def read(tag, name):
    """what was shown, {clip: [(second, hertz or 0), ...]}, and what really sounded"""
    p, home = RESULTS / tag / f'{name}.txt', where(name)
    if not p.exists() or not home:
        return None
    rate = {l.split()[0]: int(l.split()[3]) for l in open(home / f'{name}.jobs')}
    R = {}
    for l in open(p):
        id, *z = l.split()
        R[id] = [(int(a) / rate[id], float(b)) for a, b in (q.split(':') for q in z)]
    return R, json.loads((home / f'{name}.json').read_text())


def results(tag, name):
    if tag == 'baseline':
        return json.loads(BASELINE.read_text()).get(name)
    got = read(tag, name)
    return got and S.score(name, *got)


def clips(tags, name, one=None):
    got = [read(t, name) for t in tags]
    if not all(got):
        sys.exit(f'{name} has not been played as ' + ' and '.join(t for t, g in zip(tags, got) if not g))
    truth = got[0][1]
    if one:
        print('truth:', truth[one] if isinstance(truth, dict) else next(m for m in truth if m['id'] == one))
        for t, (R, _) in zip(tags, got):
            print(f'{t}, seconds: Hz')
            z, a = R[one], 0
            for i in range(1, len(z) + 1):          # stretches in which it stays within 10 cents
                if i == len(z) or (z[i][1] > 0) != (z[a][1] > 0) or (z[i][1] > 0 and abs(S.cents(z[i][1], z[a][1])) > 10):
                    print(f'    {z[a][0]:7.3f} to {z[i - 1][0]:7.3f}   ' + (f'{z[a][1]:9.2f}' if z[a][1] > 0 else '        -'))
                    a = i
        return
    if name == 'tune':
        sys.exit('The figures of this set make no sense for a single clip; name one to see it over time.')
    rows = []
    for i in got[0][0]:
        try:
            f = [S.SCORERS[name]({i: R[i]}, J) for R, J in got]
        except ZeroDivisionError:                   # a clip that is not scored
            continue
        bad = [_bad(q) for q in f]
        rows.append((abs(bad[0] - bad[-1]) if len(f) > 1 else bad[0], i, f))
    text = lambda x: '-' if x is None else f'{x:.0f}'
    print(f'{"":44}' + ''.join(f'{k:>{6 + 6 * len(f)}}' for k in rows[0][2][0]) + (f'     {tags[0]} > {tags[1]}' if len(tags) > 1 else ''))
    for _, i, f in sorted(rows, key=lambda q: -q[0])[:30]:
        print(f'{i[:43]:44}' + ''.join(f'{" > ".join(text(q[k]) for q in f):>{6 + 6 * len(f)}}' for k in f[0]))


def _bad(q):
    """one number to sort clips by; what lasts counts more"""
    return sum(S.WORSE[k] * (v or 0) * (5 if k in ('held', 'never', 'off') else 1) for k, v in q.items() if S.UNIT.get(k) != 'ms' or k == 'arrives')


def show(columns, names):
    """columns: {title: {set: {part: figures}}}"""
    T = list(columns)
    print(f'{"":46}' + ''.join(f'{t[:14]:>15}' for t in T))
    worse = []
    for name in names:
        have = [columns[t].get(name) for t in T]
        if not any(have):
            continue
        for part in next(h for h in have if h):
            print(f'{name}' + ('' if part == 'all' else f', {part}'))
            for key in next(h for h in have if h)[part]:
                v = [h[part][key] if h and part in h else None for h in have]
                line = f'    {key:10}{S.UNIT.get(key, "%"):6}' + ' ' * 26 + ''.join(f'{x:15.2f}' if x is not None else f'{"-":>15}' for x in v)
                if len(v) == 2 and None not in v:
                    d = (v[1] - v[0]) * S.WORSE[key]
                    small = max(.05, .02 * abs(v[0]))
                    line += '   worse' if d > small else '   better' if d < -small else ''
                    if d > small:
                        worse.append(f'{name}, {part}: {key} {v[0]:.2f} -> {v[1]:.2f}')
                print(line)
    return worse


def main(a):
    what = a[0] if a else ''
    if what not in ('make', 'play', 'score', 'clips', 'check', 'keep'):
        print(__doc__)
        return
    cpp = None
    if '--app' in a:
        i = a.index('--app')
        cpp = Path(a[i + 1])
        cpp = cpp / 'app/src/main/cpp' if (cpp / 'app').exists() else cpp
        paths.need(cpp / 'tuner.hpp', 'An engine')
        del a[i:i + 2]
    names, tags = [x for x in a[1:] if x in ALL], [x for x in a[1:] if x not in ALL]
    if what in ('make', 'check') and tags:
        sys.exit(f'No such set: {" ".join(tags)}. There are: {" ".join(ALL)}')
    if what in ('play', 'keep') and len(tags) != 1:
        sys.exit(f'One name for the results is needed (and sets, if not all: {" ".join(ALL)}), not: {" ".join(tags) or "none"}')
    if what == 'score':
        for t in tags:
            if t != 'baseline' and not (RESULTS / t).exists():
                sys.exit(f'{t} is neither a set nor a result. Results: baseline {" ".join(sorted(p.name for p in RESULTS.glob("*")))}')
    if what == 'clips':
        played = [t for t in tags if (RESULTS / t).exists()]
        if len(names) != 1 or not 1 <= len(played) <= 2 or len(tags) - len(played) > 1:
            sys.exit('python -m lab.mono clips <tag> [<tag>] <set> [<clip>]')
        clips(played, names[0], next((t for t in tags if t not in played), None))
        return
    names = names or ALL
    if what == 'make':
        done = set()
        for n in sets.SETS:
            if n in names and sets.SETS[n] not in done:
                done.add(sets.SETS[n])
                sets.SETS[n]()
    elif what == 'play':
        play(tags[0], names, cpp)
    elif what == 'score':
        show({t: {n: r for n in names if (r := results(t, n))} for t in tags}, names)
    elif what == 'keep':
        BASELINE.write_text(json.dumps({n: r for n in ALL if (r := results(tags[0], n))}, indent=1) + '\n', newline='\n')
        print('kept in', BASELINE)
    else:
        names = [n for n in names if where(n)] or sys.exit('None of these sets is here.')
        play('check', names, cpp)
        worse = show({'baseline': json.loads(BASELINE.read_text()), 'now': {n: results('check', n) for n in names}}, names)
        print(f'\nNothing is worse than the baseline in: {" ".join(names)}' if not worse else '\nWorse than the baseline:\n  ' + '\n  '.join(worse))
        if gone := [n for n in ALL if not where(n)]:
            print(f'Not here, so not played: {" ".join(gone)}')
        sys.exit(bool(worse))

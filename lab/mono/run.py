"""python -m lab.mono make [set ...]              makes the public test sets (about five minutes, 2.7 GB in DATA)
python -m lab.mono play <tag> [set ...] [--app <repository or cpp folder>]    plays them with an engine, results under this name
python -m lab.mono score <tag> [<tag> ...] [set ...]                          figures side by side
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


def results(tag, name):
    p, home = RESULTS / tag / f'{name}.txt', where(name)
    if not p.exists() or not home:
        return None
    rate = {l.split()[0]: int(l.split()[3]) for l in open(home / f'{name}.jobs')}
    R = {}
    for l in open(p):
        id, *z = l.split()
        R[id] = [(int(a) / rate[id], float(b)) for a, b in (q.split(':') for q in z)]
    return S.score(name, R, json.loads((home / f'{name}.json').read_text()))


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
    if not a or a[0] not in ('make', 'play', 'score', 'check', 'keep'):
        print(__doc__)
        return
    cpp = None
    if '--app' in a:
        i = a.index('--app')
        cpp = Path(a[i + 1])
        cpp = cpp / 'app/src/main/cpp' if (cpp / 'app').exists() else cpp
        del a[i:i + 2]
    what, rest = a[0], a[1:]
    names = [x for x in rest if x in ALL] or ALL
    tags = [x for x in rest if x not in ALL]
    if what == 'make':
        done = set()
        for n in ([x for x in rest if x in sets.SETS] or sets.SETS):
            if sets.SETS[n] not in done:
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
        play('check', names, cpp)
        worse = show({'baseline': json.loads(BASELINE.read_text()), 'now': {n: r for n in names if (r := results('check', n))}}, names)
        print('\nNothing is worse than the baseline.' if not worse else '\nWorse than the baseline:\n  ' + '\n  '.join(worse))
        sys.exit(bool(worse))

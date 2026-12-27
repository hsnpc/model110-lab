"""python -m lab.poly sources                      single notes for passages, made of the public recordings (about 2 GB in DATA)
python -m lab.poly make [set ...]                  the passages (the open sets and those of new instruments; t1 to t12, to teach with, by name)
python -m lab.poly play <tag> [set ...] [--app ...]           plays them, results under this name: <tag> without strings, <tag>.preset told the strings
python -m lab.poly score <tag> [<tag> ...] [set ...] [--kinds]
python -m lab.poly check [set ...] [--app ...]     plays today's app and sets it against baseline/poly.json
python -m lab.poly keep <tag>                      makes these results the new baseline/poly.json"""
import json, sys, time
from pathlib import Path
from .. import engine, paths
from . import score as S

ROOMS = [paths.DATA / 'poly/sets', paths.POLY, paths.PRIVATE / 'sets/poly']     # made here; real strums; the owner's own
RESULTS = paths.DATA / 'poly/out'
BASELINE = paths.HOME / 'baseline/poly.json'
REAL = ['gsdev', 'gsseal', 'techseal']              # real strums, see docs/poly-tests.md
OWNER = ['ustrum']
CHORDS = ['plays', 'new_plays']                     # chords that change: no preset fits


def names_of_all():
    from . import passages
    return passages.OPEN + REAL + OWNER, passages.SETS


def where(name):
    return next((d for d in ROOMS if (d / f'{name}.jobs').exists() and (d / f'{name}.npz').exists()), None)


def jobs_of(home, name):
    J = []
    for l in open(home / f'{name}.jobs'):
        id, strong, mic, rate, off, n, _, k, *t = l.split()
        J.append((id, int(strong), mic == '1', int(rate), int(off), int(n), [float(x) for x in t[:int(k)]]))
    return J


def line(id, z, factor=1):
    """a hop:  samples heard@centre of the look:hertz~sure[~]/...  ; a second ~: it sounds, but how high cannot be told; hertz below 0: so says the
    string with this target; -: nothing"""
    o, i, z = [id], 0, z.tolist()
    while i < len(z):
        n = int(z[i + 3])
        tones = {f'{z[j + 1] or -z[j + 2]:.3f}~1.0000' + ('~' if z[j] == 3 else '') for j in range(i + 4, i + 4 + 4 * n, 4) if z[j]}
        o.append(f'{int(z[i])}@{int(z[i + 1])}:' + ('/'.join(sorted(tones, key=lambda t: float(t.split('~')[0]))) or '-'))
        i += 4 + 4 * n
    return ' '.join(o)


def play(tag, names, cpp=None, preset=(False, True)):
    for told in preset:
        d = RESULTS / (tag + '.preset' * told)
        d.mkdir(parents=True, exist_ok=True)
        for name in names:
            home = where(name)
            if not home:
                if not told:
                    print(f'{name}: ' + ("the owner's recordings are not here, left out" if name in OWNER else 'not there yet, left out (docs/poly-tests.md says how it is made)'))
                continue
            J, t0 = jobs_of(home, name), time.time()
            if told and name in REAL + OWNER + CHORDS:
                continue
            todo = [(str(home / f'{name}.f32'), off, n, rate, dict(mode='poly', strong=strong, gain=engine.GAIN * mic, targets=t if told else [])) for _, strong, mic, rate, off, n, t in J]
            cpu = hops = 0
            with open(d / f'{name}.txt', 'w', newline='\n') as f:
                for j, (z, sec) in zip(J, engine.play_all(todo, cpp)):
                    f.write(line(j[0], z) + '\n')
                    cpu, hops = cpu + sec, hops + j[5] / j[3] * 42
            print(f'{name}{" as a preset" * told}: {len(J)} clips, {sum(j[5] / j[3] for j in J):.0f} s of sound in {time.time() - t0:.0f} s, {1000 * cpu / hops:.2f} ms of processor time a hop', flush=True)


def results(tag, names, parts=False):
    R = {}
    for how, t in (('', tag), (' as a preset', tag + '.preset')):
        for n in names:
            p, home = RESULTS / t / f'{n}.txt', where(n)
            if p.exists() and home:
                R[n + how] = S.score(home, n, S.read(p), strings_only=bool(how), parts=parts)
    return R


def show(columns):
    T = list(columns)
    worse = []
    print(f'{"":34}' + ''.join(f'{t[:24]:>26}' for t in T) + '\n' + f'{"":34}' + f'{"missed  false   cost  first":>26}' * 0 + ''.join(f'{"missed/false (cost) first":>26}' for _ in T))
    for n in dict.fromkeys(k for c in columns.values() for k in c):
        for part in dict.fromkeys(p for c in columns.values() for p in c.get(n, {})):
            v = [c.get(n, {}).get(part) for c in columns.values()]
            o = ''.join(f'{x["missed"]:6.1f} /{x["false"]:5.1f} ({x["cost"]:5.1f}){x.get("first", 0):5.0f}' if x else f'{"-":>26}' for x in v)
            mark = ''
            if len(v) == 2 and all(v):
                d = v[1]['cost'] - v[0]['cost']
                mark = '   worse' if d > .5 else '   better' if d < -.5 else ''
                if d > .5 and part == 'all':
                    worse.append(f'{n}: cost {v[0]["cost"]:.1f} -> {v[1]["cost"]:.1f}')
            print(f'{n if part == "all" else "    " + part:34}{o}{mark}')
    return worse


def main(a):
    if not a or a[0] not in ('sources', 'make', 'play', 'score', 'check', 'keep'):
        print(__doc__)
        return
    cpp, kinds = None, '--kinds' in a
    a = [x for x in a if x != '--kinds']
    if '--app' in a:
        i = a.index('--app')
        cpp = Path(a[i + 1])
        cpp = cpp / 'app/src/main/cpp' if (cpp / 'app').exists() else cpp
        del a[i:i + 2]
    usual, recipes = names_of_all()
    names = [x for x in a[1:] if x in recipes or x in usual] or usual
    tags = [x for x in a[1:] if x not in recipes and x not in usual]
    if a[0] == 'sources':
        from . import sources
        for k in tags or ('open', 'teach'):
            sources.make(k)
    elif a[0] == 'make':
        from . import passages
        for n in names:
            if n in recipes:
                passages.make_set(n)
    elif a[0] == 'play':
        play(tags[0], names, cpp)
    elif a[0] == 'score':
        show({t: results(t, names, kinds) for t in tags})
    elif a[0] == 'keep':
        BASELINE.write_text(json.dumps(results(tags[0], usual), indent=1) + '\n', newline='\n')
        print('kept in', BASELINE)
    else:
        play('check', names, cpp)
        now = results('check', names)
        worse = show({'baseline': {k: v for k, v in json.loads(BASELINE.read_text()).items() if k in now}, 'now': now})
        print('\nNothing is worse than the baseline by more than 0.5.' if not worse else '\nWorse than the baseline:\n  ' + '\n  '.join(worse))
        sys.exit(bool(worse))

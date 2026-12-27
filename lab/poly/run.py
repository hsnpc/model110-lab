"""python -m lab.poly sources [open] [teach]          single notes for passages (0.9 GB in DATA); open: for the test sets, teach: to teach with
python -m lab.poly make [set ...]                  the passages (the test sets; t1 to t8 and t10 to t12, to teach with, by name)
python -m lab.poly play <tag> [set ...] [--app ...]           plays them; results under this name: <tag> in Chromatic, <tag>.preset told the strings
python -m lab.poly score <tag> [<tag> ...] [set ...] [--kinds]       figures side by side; `baseline` is a tag too
python -m lab.poly clips <tag> [<tag>] <set> [<clip>]                the clips in which most goes wrong, or that differ most between two results;
                                                                     or everything that goes wrong in one clip
python -m lab.poly check [set ...] [--app ...]     plays today's app and sets it against baseline/poly.json
python -m lab.poly keep <tag>                      makes these results the new baseline/poly.json"""
import json, sys, time
from pathlib import Path
import numpy as np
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
    if tag == 'baseline':
        return {k: v for k, v in json.loads(BASELINE.read_text()).items() if k.split(' as ')[0] in names}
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


def clips(tags, name, one=None):
    home = where(name)
    J, Z = S.truth(home, name)
    J, shown = {j['id']: j for j in J}, [S.read(paths.need(RESULTS / t / f'{name}.txt', 'This result')) for t in tags]
    if one:
        j = J[one]
        print(', '.join(f'{k} {j[k]}' for k in ('kind', 'inst', 'targets', 'note') if j.get(k)))
        for v in j['voices']:
            print(f'    {v["at"]:7.2f} s ' + (f'to {v["stop"]:6.2f} s ' if v.get('stop') else ' ' * 12) + f' string {v["q"]}: {_hertz(Z, j, v)}')
        for t, D in zip(tags, shown):
            wrong = []
            S.clip(j, Z, D[one], wrong)
            print(f'{t}: what goes wrong, seconds: Hz')
            runs = []
            for at, what, hz, *_ in sorted(wrong, key=lambda w: (w[1], w[0])):
                last = next((q for q in reversed(runs) if q[0] == what and at - q[2] < .06 and hz > 0 and abs(1200 * np.log2(hz / q[3])) < 50), None)
                if last:
                    last[2] = at
                else:
                    runs.append([what, at, at, hz])
            for what, a, b, hz in sorted(runs, key=lambda q: q[1]):
                print(f'    {a:7.2f} to {b:7.2f}   {dict(miss="missed", double="shown twice").get(what, what):12}{hz:9.2f}')
        return
    rows = []
    for i, j in J.items():
        if all(i in D for D in shown):
            f = [S.figures(S.clip(j, Z, D[i])[0]) for D in shown]
            rows.append((abs(f[0]['cost'] - f[-1]['cost']) if len(f) > 1 else f[0]['cost'], i, f))
    print(f'{"":36}' + ''.join(f'{t[:24]:>26}' for t in tags) + '\n' + ' ' * 36 + f'{"missed / false (cost)":>26}' * len(tags))
    for _, i, f in sorted(rows, key=lambda q: -q[0])[:30]:
        print(f'{i[:35]:36}' + ''.join(f'{x["missed"]:12.1f} /{x["false"]:5.1f} ({x["cost"]:4.0f})' for x in f))


def _hertz(Z, j, v):
    """from where to where the pitch of this stroke goes, until it stops or the string is struck again"""
    end = min([w['at'] for w in j['voices'] if w['q'] == v['q'] and w['at'] > v['at']] + [v.get('stop') or 1e9])
    x = Z[j['id'] + '/hz'][v['q']]
    x = x[max(0, int((v['at'] + .1) / .02)):int(min(end, 1e6) / .02)]
    x = x[x > 0]
    return '-' if not len(x) else f'{x[0]:.2f} Hz' if x.max() / x.min() < 1.003 else f'{x[0]:.2f} to {x[-1]:.2f} Hz'


def main(a):
    what = a[0] if a else ''
    if what not in ('sources', 'make', 'play', 'score', 'clips', 'check', 'keep'):
        print(__doc__)
        return
    cpp, kinds = None, '--kinds' in a
    a = [x for x in a if x != '--kinds']
    if '--app' in a:
        i = a.index('--app')
        cpp = Path(a[i + 1])
        cpp = cpp / 'app/src/main/cpp' if (cpp / 'app').exists() else cpp
        paths.need(cpp / 'tuner.hpp', 'An engine')
        del a[i:i + 2]
    if what == 'sources':
        from . import sources
        if set(a[1:]) - {'open', 'teach', 'read'}:
            sys.exit('python -m lab.poly sources [open] [teach]')
        if 'read' in a:
            sources.read()
        else:
            for k in a[1:] or ['open']:
                sources.make(k)
        return
    usual, recipes = names_of_all()
    names, tags = [x for x in a[1:] if x in recipes or x in usual], [x for x in a[1:] if x not in recipes and x not in usual]
    if what in ('make', 'check') and tags:
        sys.exit(f'No such set: {" ".join(tags)}. There are: {" ".join(usual)}; to teach with: {" ".join(n for n in recipes if n not in usual)}')
    if what in ('play', 'keep') and len(tags) != 1:
        sys.exit(f'One name for the results is needed (and sets, if not all: {" ".join(usual)}), not: {" ".join(tags) or "none"}')
    if what == 'score':
        for t in tags:
            if t != 'baseline' and not (RESULTS / t).exists():
                sys.exit(f'{t} is neither a set nor a result. Results: baseline {" ".join(sorted(p.name for p in RESULTS.glob("*") if not p.name.endswith(".preset")))}')
    if what == 'clips':
        played = [t for t in tags if (RESULTS / t).exists()]
        if len(names) != 1 or not 1 <= len(played) <= 2 or len(tags) - len(played) > 1:
            sys.exit('python -m lab.poly clips <tag> [<tag>] <set> [<clip>]')
        clips(played, names[0], next((t for t in tags if t not in played), None))
        return
    names = names or usual
    if what == 'make':
        from . import passages
        for n in names:
            if n in recipes:
                passages.make_set(n)
    elif what == 'play':
        play(tags[0], names, cpp)
    elif what == 'score':
        show({t: results(t, names, kinds) for t in tags})
    elif what == 'keep':
        BASELINE.write_text(json.dumps(results(tags[0], usual), indent=1) + '\n', newline='\n')
        print('kept in', BASELINE)
    else:
        names = [n for n in names if where(n)] or sys.exit('None of these sets is here.')
        play('check', names, cpp)
        now = results('check', names)
        worse = show({'baseline': {k: v for k, v in json.loads(BASELINE.read_text()).items() if k in now}, 'now': now})
        print(f'\nNothing is worse than the baseline by more than 0.5 in: {" ".join(names)}' if not worse else '\nWorse than the baseline:\n  ' + '\n  '.join(worse))
        if gone := [n for n in usual if not where(n)]:
            print(f'Not here, so not played: {" ".join(gone)}')
        sys.exit(bool(worse))

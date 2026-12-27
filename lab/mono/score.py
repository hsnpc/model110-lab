"""What was shown against what really sounded. Truth is in hertz; a note is right within 60 cents of it.
Every scorer gives a dictionary of figures; WORSE says for each whether more of it is worse (1) or better (-1)."""
import collections, math
import numpy as np
from .sets import CATALOG, OUT, hertz

HOP = 286 * 4 / 48000                                       # seconds
cents = lambda a, b: 1200 * math.log2(a / b)
near = lambda h, f, c=60: h > 0 and abs(cents(h, f)) < c
WORSE = dict(right=-1, wrong=1, blank=1, caught=-1, held=1, first=1, late=1, other=1, never=1, before=1, soft=-1, arrives=1, arrives90=1,
             off=1, turning=1, after=1, settled=-1, beats=1, beats90=1, second=-1, moved=1)
UNIT = dict(first='ms', late='ms', arrives='ms', arrives90='ms', turning='cents', after='cents', beats='cents', beats90='cents')
MEANS = dict(right='% of the time the right note stands there', wrong='% of the time another note', blank='% of the time nothing',
             caught='% of the notes shown at all', held='% of the clips with a wrong note for 0.1 s or more', first='until the note is shown, median', late='the same, 9 in 10',
             other='% of the time a string that only rings on', never='% of the plucks never answered', before='% of the starts with a note before the first pluck',
             soft='% of the time the soft high note is shown', arrives='until the new pitch is reached within 6 cents, median', arrives90='the same, 9 in 10',
             off='% that never arrive', turning='error while the string is turned', after='error later than half a second', settled='% within 2 cents after half a second',
             beats='how far the shown pitch wanders on beating strings, median', beats90='the same, 9 in 10', second='% of the slurred notes shown', moved='')


def middle(a, q=.5):
    a = sorted(a)
    return 1000 * a[min(len(a) - 1, int(q * len(a)))] if a else None


def _share(n):
    t = sum(n.values()) or 1
    return dict(right=100 * n[1] / t, wrong=100 * n[2] / t, blank=100 * n[0] / t)


def _runs(marks, least=4):
    run = best = 0
    for m in marks:
        run = run + 1 if m else 0
        best = max(best, run)
    return best >= least


def _third(times, right):
    """when it was right three hops in a row"""
    run = 0
    for t, ok in zip(times, right):
        run = run + 1 if ok else 0
        if run == 3:
            return t - 2 * HOP
    return None


def native(R, J, only=None):
    n, first, caught, held, count = collections.Counter(), [], 0, 0, 0
    for i, z in R.items():
        if only and not only(CATALOG[i]):
            continue
        f, second, on, lasts = J[i]
        label, x = hertz(int(CATALOG[i]['midi'])), []
        for t, h in z:
            t -= on
            if 0 <= t < lasts:
                k = 0 if h <= 0 else 1 if near(h, f) or (second and near(h, f * second)) or near(h, label) else 3 if abs(cents(h, f)) < 150 else 2
                x.append((t, k))
        count += 1
        n.update(k for t, k in x if t >= .15)
        a = next((x[j][0] for j in range(len(x) - 1) if x[j][1] == 1 and x[j + 1][1] == 1), None)
        caught += a is not None
        first += [a] if a is not None else []
        held += _runs(k == 2 for _, k in x)
    return dict(_share(n), caught=100 * caught / count, held=100 * held / count, first=middle(first), late=middle(first, .9))


def dawn(R, J):
    n, first, held = collections.Counter(), [], 0
    for i, z in R.items():
        f = hertz(int(CATALOG[i]['midi']))
        k = [(t, 0 if h <= 0 else 1 if near(h, f, 75) else 2) for t, h in z]
        n.update(q for t, q in k if t > .4)
        a = next((t for t, q in k if q == 1), None)
        first += [a] if a is not None else []
        held += sum(q == 2 for _, q in k) >= 4
    return dict(_share(n), caught=100 * len(first) / len(R), held=100 * held / len(R), first=middle(first), late=middle(first, .9))


def ringing(R, J):
    """a string plucked while others ring: the time from 0.3 to 1.7 s after it"""
    n, first, held = collections.Counter(), [], 0
    for i, z in R.items():
        pluck, f, others, lev = J[i]
        if lev is None:
            continue
        x = [(t - pluck, h) for t, h in z if t >= pluck]
        a = _third([t for t, _ in x], [near(h, f, 50) for _, h in x])
        first += [a + 0 * HOP] if a is not None else []
        k = [0 if h <= 0 else 1 if near(h, f, 50) else 'other' if any(near(h, o, 50) for o in others) else 2 for t, h in x if .30 <= t <= 1.70]
        n.update(k)
        held += _runs((q == 2 for q in k), 3)
    c = sum(1 for i in R if J[i][3] is not None)
    s = _share(n)
    return dict(s, other=100 * n['other'] / sum(n.values()), caught=100 * len(first) / c, held=100 * held / c, first=middle(first), late=middle(first, .9))


def moved(R, J, which=''):
    """another note without a pluck: the time from 0.25 s after the change"""
    n, first, c = collections.Counter(), [], 0
    for i, z in R.items():
        if not i.startswith(which):
            continue
        t1, f1 = J[i][1][:2]
        c += 1
        x = [(t - t1, h) for t, h in z if t >= t1]
        a = _third([t for t, _ in x], [near(h, f1) for _, h in x])
        first += [a] if a is not None else []
        n.update(0 if h <= 0 else 1 if near(h, f1) else 2 for t, h in x if t >= .25)
    return dict(_share(n), second=100 * len(first) / max(1, c), first=middle(first), late=middle(first, .9))


def arrives(R, J):
    got, off = [], 0
    for i, z in R.items():
        t1, f1 = J[i][1][:2]
        x = [(t - t1, cents(h, f1) if h > 0 else None) for t, h in z if t >= t1]
        a = _third([t for t, _ in x], [e is not None and abs(e) <= 6 for _, e in x])
        got.append(9 if a is None else a)
        last = [e for t, e in x if t >= .35 and e is not None and abs(e) < 100]
        off += bool(last) and abs(np.median(last[-8:])) > 8
    return dict(arrives=middle(got), arrives90=middle(got, .9), off=100 * off / len(R))


def over(R, J):
    soft, never = [], 0
    for i, z in R.items():
        t1, f1 = J[i][1][:2]
        ok = [near(h, f1) for t, h in z if .15 <= t - t1 <= 1.0]
        soft.append(sum(ok) / len(ok))
        never += not any(ok)
    return dict(soft=100 * np.mean(soft), never=100 * never / len(R))


def plucks(R, J):
    """strings plucked one after another; J: [time, hertz, ...] for each"""
    n, first, count, never = collections.Counter(), [], 0, 0
    for i, z in R.items():
        for k, e in enumerate(J[i]):
            end = J[i][k + 1][0] if k + 1 < len(J[i]) else z[-1][0]
            x = [(t - e[0], 0 if h <= 0 else 1 if near(h, e[1]) else 2) for t, h in z if e[0] + .02 <= t < end]
            n.update(q for t, q in x if t >= .15)
            a = next((t for t, q in x if q == 1), None)
            count += 1
            never += a is None
            first += [a] if a is not None else []
    return dict(_share(n), never=100 * never / count, first=middle(first), late=middle(first, .9))


def starts(R, J):
    """the app has just been opened in the owner's room; J: when the low E is plucked"""
    first, before = [], 0
    for i, z in R.items():
        a = _third([t - J[i] for t, _ in z if t >= J[i]], [near(h, 82.87) for t, h in z if t >= J[i]])
        first += [a] if a is not None else []
        before += any(h > 0 for t, h in z if t < J[i] - .05)
    return dict(caught=100 * len(first) / len(R), before=100 * before / len(R), first=middle(first), late=middle(first, .9))


def tune(R, J):
    """Against the known movement of the string. Which harmonic defines "the" pitch of a real string is a matter of a few cents,
    so every clip is first laid on what was shown before the turn. Clips whose own recording does not hold still are left out."""
    Z, T4, row = np.load(OUT / 'tune.truth.npz'), [], []
    for m in J:
        if m['id'] not in R:
            continue
        own, st = Z[m['id']], np.array(m['starts'])
        g = np.arange(len(own)) * .01
        ago = lambda x: np.array([a - st[st <= a][-1] if (st <= a).any() else -1 for a in x])
        s, still = ago(g), True
        for u in (g < m['t0'], g > m['t1'] + .05):
            y = own[u & (s > .3) & ~np.isnan(own)]
            still &= len(y) <= 5 or np.percentile(y, 97) - np.percentile(y, 3) <= 2
        if not still:
            continue
        t, h = np.array(R[m['id']]).T
        e = np.where(h > 0, 1200 * np.log2(np.where(h > 0, h, 1) / m['nom']) - np.interp(t, g, np.nan_to_num(own)), np.nan)
        ok = ago(t) > .25
        good = ok & ~np.isnan(e) & (np.abs(e) < 50)
        if m['kind'] == 'T4':
            u = good & (t > st[0] + .7)
            if u.sum() > 40:
                T4.append(np.percentile(e[u], 97.5) - np.percentile(e[u], 2.5))
            continue
        pre = good & (t > st[0] + .45) & (t < m['t0'])
        if pre.sum() < 8:
            continue
        d = np.abs(e - np.median(e[pre]))
        bad = ok & (t > m['t1']) & ~(d <= 2)
        turn, late = good & (t >= m['t0']) & (t <= m['t1']), good & (t > m['t1'] + .5)
        row.append((d[turn].mean() if turn.any() else np.nan, d[late].mean() if late.any() else np.nan, not bad.any() or (t[bad] - m['t1']).max() <= .5))
    a = np.array(row, float)
    return dict(turning=np.nanmean(a[:, 0]), after=np.nanmean(a[:, 1]), settled=100 * a[:, 2].mean(), beats=np.median(T4), beats90=np.percentile(T4, 90))


REGISTERS = [('C0 to B1', 0, 36), ('C2 to B3', 36, 60), ('C4 to B5', 60, 84), ('C6 to C8', 84, 128)]


def score(name, R, J):
    """figures of one set, by part of the set"""
    if name == 'native':
        held = {i for k, i in enumerate(J) if k // 4 % 4 == 1}      # as in ../teach/mono.py
        r = {'all': native(R, J), 'never taught': native({i: z for i, z in R.items() if i in held}, J)}
        for n, a, b in REGISTERS:
            r[n] = native(R, J, lambda c: a <= int(c['midi']) < b)
        return r
    if name == 'order':
        G = collections.defaultdict(dict)
        for i, z in R.items():
            G[i.rsplit('_', 2)[0]][i] = z
        return {'all': plucks(R, J), **{g: plucks(z, J) for g, z in G.items()}}
    if name == 'slide':
        return {k: moved(R, J, k) for k in ('slide', 'touch12')}
    f = dict(dawn=dawn, strings=ringing, fresh=ringing, seq=ringing, legato=moved, jump=arrives, glide=arrives, over=over, tune=tune, vary=plucks, start1=starts)[name]
    return {'all': f(R, J)}

"""A check of a minute that needs no recordings: python -m lab.quick [--app <another copy of the app or of its cpp folder>]

Made strings at pitches drawn at random between and on the semitones, alone and together; the same sound with another A4, in other portions, softer and
louder, twice; silence; odd sounds and settings. It tells whether the engine is whole, not whether it is good: that is what lab.mono and lab.poly are for."""
import subprocess, sys, time
from pathlib import Path
import numpy as np
from . import engine

SR = 48000
CENTS = lambda a, b: 1200 * np.log2(a / b)


def string(g, hz, seconds, loud=-25.0):
    """a plucked stiff string"""
    t, y = np.arange(int(seconds * SR)) / SR, 0
    stiff, at, life = 10 ** g.uniform(-5, -4), g.uniform(.1, .4), g.uniform(1, 3) * min(1, (200 / hz) ** .5)
    for k in range(1, 40):
        f = k * hz * np.sqrt(1 + stiff * k * k)
        if f > 9000:
            break
        y = y + abs(np.sin(np.pi * k * at)) / k * np.exp(-t / (life / (1 + (k / 12) ** 2))) * np.sin(2 * np.pi * f * t + g.uniform(0, 6.28))
    y *= np.minimum(1, t / .002)
    return y / np.sqrt(np.mean(y[:SR // 4] ** 2)) * 10 ** (loud / 20)


def scene(g, notes, seconds):
    """notes: (hertz, start) ...; the pitch meant is that of the first harmonic"""
    x = g.standard_normal(int(seconds * SR)) * 10 ** (-85 / 20)
    for hz, at in notes:
        i = int(at * SR)
        x[i:] += string(g, hz, seconds, g.uniform(-30, -24))[:len(x) - i]
    return x.astype('<f4')


def judge(H, notes, near=8, wide=45):
    """share of the time from 0.35 s after its start in which a note is shown; and of all shown tones the share that nobody played"""
    must = got = shown = wrong = 0
    for heard, _, _, tones in H:
        t = heard / SR
        T = [z[1] for z in tones if z[0] and z[1] > 0]
        sounding = [f for f, at in notes if t > at]
        for f, at in notes:
            if t > at + .35:
                must += 1
                got += any(abs(CENTS(z, f)) < near for z in T)
        shown += len(T)
        wrong += sum(all(abs(CENTS(z, f)) > wide for f in sounding) for z in T)
    return 100 * got / max(1, must), 100 * wrong / max(1, shown)


def odd(e, seconds):
    """sounds and settings nobody would choose; the engine has to live through them"""
    g, t0, n = np.random.default_rng(5), time.time(), 0
    while time.time() - t0 < seconds:
        rate, n = int(g.choice([8000, 11025, 16000, 22050, 44100, 48000, 96000, 192000])), n + 1
        m = int(rate * g.uniform(.05, 1.5))
        x = [lambda: np.zeros(m), lambda: g.standard_normal(m) * 10 ** g.uniform(-6, 1), lambda: np.sign(np.sin(np.arange(m) * g.uniform(0, 3))), lambda: np.full(m, g.uniform(-1, 1)),
             lambda: np.sin(np.arange(m) * g.uniform(0, 3.1)) * g.uniform(0, 4), lambda: (g.random(m) < .001) * 1.0, lambda: np.repeat(g.standard_normal(m // 50 + 1), 50)[:m]][g.integers(7)]()
        poly = bool(g.integers(2))
        k = int(g.choice([0, *range(2, 9)])) if poly else int(g.integers(0, 50))
        o = e.raw(x, rate, mode='poly' if poly else 'mono', targets=list(np.sort(g.uniform(14, 4800, k))), a4=g.uniform(380, 500), strong=int(g.integers(2)), gate=g.uniform(-90, -20),
                  gain=float(g.choice([0, engine.GAIN])), block=int(g.integers(1, 4097)), fresh=bool(g.integers(2)))
        if not np.isfinite(o).all():
            return n, 'a number that is none'
    return n, ''


def run(cpp):
    t0, bad = time.time(), []
    def say(ok, what):
        print(('ok     ' if ok else 'WRONG  ') + what, flush=True)
        ok or bad.append(what)
    e, g = engine.Engine(cpp), np.random.default_rng(110)
    say(True, f'the engine is built and answers ({time.time() - t0:.0f} s)')

    # one note at a time: any pitch
    P, W, S = [], [], []
    for lo, hi, n in ((30, 80, 5), (80, 1000, 12), (1000, 4000, 5)):
        for _ in range(n):
            notes = [(float(np.exp(g.uniform(np.log(lo), np.log(hi)))), .5)]
            x = scene(g, notes, 1.8)
            S.append((x, notes))
            a, b = judge(e.play(x, SR), notes)
            P.append(a)
            W.append(b)
    say(np.mean(P) > 97 and np.mean(W) < 1, f'Mono, {len(P)} strings of any pitch from 30 to 4000 Hz: shown {np.mean(P):.1f} % of the time, wrong {np.mean(W):.1f} %')

    # the name of a note must not matter
    d = n = 0
    for x, _ in S[::3]:
        a = e.raw(x, SR).reshape(-1, 8)
        for a4 in (415.3, 453, 466.2):
            b = e.raw(x, SR, a4=a4).reshape(-1, 8)
            d, n = d + int((a[:, [4, 5]] != b[:, [4, 5]]).any(1).sum()), n + len(a)
    say(d == 0, f'Mono with another A4: {d} of {n} moments have another frequency')

    # a stopped string has to go, soon after its stroke as well, two that beat have to stay
    late, soon, held, q = [], [], [], np.random.default_rng(111)
    for _ in range(8):
        hz, beat, seed = float(np.exp(q.uniform(np.log(80), np.log(600)))), float(np.exp(q.uniform(np.log(.4), np.log(3)))), int(q.integers(1 << 30))
        one, two = (string(np.random.default_rng(seed), f, 2.7) for f in (hz, hz + beat))
        x, y, z = (scene(q, [], 3.0) for _ in range(3))
        x[-len(one):] += (one * np.clip((1.23 - np.arange(len(one)) / SR) / .03, 0, 1)).astype('<f4')       # over at 1.5 s
        y[-len(one):] += (.5 * (one + two)).astype('<f4')
        z[SR:] += (one[:2 * SR] * np.clip((.2 - np.arange(2 * SR) / SR) / .03, 0, 1)).astype('<f4')         # over at 1.2 s; strikes are known only from 0.4 s after the start on
        last = lambda sound: max([h[0] / SR for h in e.play(sound, SR) if any(t[0] for t in h[3])], default=0)
        late.append(last(x) - 1.53)
        soon.append(last(z) - 1.2)
        held.append(judge(e.play(y, SR), [(hz + beat / 2, .3)], near=30)[0])
    say(np.median(late) < .5 and max(late) < 1.2 and np.median(soon) < .6 and np.mean(held) > 97,
        f'Mono, 8 stopped strings: gone after {np.median(late):.2f} s, the last after {max(late):.2f}; 0.2 s after their stroke: {np.median(soon):.2f}, {max(soon):.2f}; 8 pairs that beat: shown {np.mean(held):.1f} % of the time')

    # several at once
    C, F, M = [], [], []
    for _ in range(10):
        k = int(g.integers(2, 6))
        while True:                             # at least a semitone apart, none on a harmonic of another
            f = np.sort(np.exp(g.uniform(np.log(80), np.log(700), k)))
            r = f[None] / f[:, None]
            if all(abs(CENTS(r[i, j], round(r[i, j]))) > 60 for i in range(k) for j in range(i + 1, k)) and (k < 2 or CENTS(f[1:], f[:-1]).min() > 100):
                break
        notes = [(float(z), .5 + .01 * i) for i, z in enumerate(f)]
        x = scene(g, notes, 2.0)
        M.append(x)
        a, b = judge(e.play(x, SR, mode='poly'), notes, near=12)
        C.append(a)
        F.append(b)
    say(np.mean(C) > 85 and np.mean(F) < 5, f'Poly without strings, {len(C)} chords of 2 to 5: shown {np.mean(C):.1f} %, wrong {np.mean(F):.1f} %')
    d = n = 0
    for x in M[:4]:
        a, b = (e.play(x, SR, mode='poly', a4=q) for q in (440, 453))
        d, n = d + sum([z[1] for z in p[3]] != [z[1] for z in q[3]] for p, q in zip(a, b)), n + len(a)
    say(d == 0, f'Poly without strings with another A4: {d} of {n} moments have other frequencies')
    C, F = [], []
    for tuning in ([82.41, 110, 146.83, 196, 246.94, 329.63], [392, 261.63, 329.63, 440], [41.2, 55, 73.42, 98]):
        for _ in range(3):
            notes = [(float(t * 2 ** (g.uniform(-40, 40) / 1200)), .5 + .02 * i) for i, t in enumerate(tuning)]
            a, b = judge(e.play(scene(g, notes, 2.2), SR, mode='poly', targets=tuning), notes, near=12)
            C.append(a)
            F.append(b)
    say(np.mean(C) > 85 and np.mean(F) < 5, f'Poly with a preset, {len(C)} strums of detuned strings: shown {np.mean(C):.1f} %, wrong {np.mean(F):.1f} %')

    # the same sound, the same answer
    x, same = M[0], True
    for mode in ('mono', 'poly'):
        a = e.raw(x, SR, mode=mode)
        same &= all(np.array_equal(a, e.raw(x, SR, mode=mode, block=b)) for b in (64, 256, 1000, 4096))
    say(same, 'the same answer again, whatever the size of the portions')
    # through the microphone path: neither the size of the phone's portions nor the loudness may matter. The gate is wide open.
    other = lambda a, b: len(a) != len(b) or any(x[0] != y[0] or (x[1] > 0 and abs(CENTS(x[1], y[1])) > .1) for x, y in zip(a, b))
    d = [0, 0]
    n = 0
    for x in [S[0][0], S[7][0], M[1], M[2]]:
        for mode in ('mono', 'poly'):
            how = dict(mode=mode, gate=-120, gain=engine.GAIN)
            a = e.play(x, SR, **how)
            n += len(a)
            d[0] += sum(p[3] != q[3] for b in (96, 480) for p, q in zip(a, e.play(x, SR, block=b, **how)))
            d[1] += sum(other(p[3], q[3]) for f in (.25, 4) for p, q in zip(a, e.play((x * f).astype('<f4'), SR, **how)))
    say(d[0] == 0, f'through the microphone path in other portions: {d[0]} of {2 * n} moments differ')
    say(d[1] < .01 * n, f'the same 12 dB softer and louder: {d[1]} of {2 * n} moments differ by more than a tenth of a cent')
    # something falls on the desk beside the phone while a string rings, some 40 dB louder than it: the string goes on, and so must its note
    K = {}
    for _ in range(8):
        hz, at, n = float(np.exp(g.uniform(np.log(80), np.log(500)))), int(1.4 * SR), int(g.uniform(.12, .25) * SR)
        x = scene(g, [], 2.6)
        x[SR // 2:] += string(g, hz, 2.1, -46)[:len(x) - SR // 2].astype('<f4')
        bang = g.standard_normal(n) * np.exp(-np.arange(n) / (.05 * SR))
        x[at:at + n] += (bang / np.abs(bang).max()).astype('<f4')
        for mode, targets in (('mono', []), ('poly', []), ('poly', [hz, 1.3348 * hz, 1.7818 * hz])):
            H = [h for h in e.play(np.clip(x, -1, 1), SR, mode=mode, targets=targets, gain=engine.GAIN) if h[0] / SR > 1.42]
            K.setdefault((mode, bool(targets)), []).append(np.mean([any(z[0] and abs(CENTS(abs(z[1]) or z[2], hz)) < 45 for z in h[3]) for h in H]))
    say(min(map(np.mean, K.values())) > .95, 'after a bang beside the phone a ringing string is still shown: Mono, Poly without strings, Poly with a preset ' + ', '.join(f'{100 * np.mean(v):.0f}' for v in K.values()) + ' % of the time')
    # a metronome ticks beside the phone, and the hand stops the string: its note has to go all the same
    K = {}
    for i in range(10):
        hz, n = float(np.exp(g.uniform(np.log(80), np.log(500)))), int(.03 * SR)
        x = scene(g, [], 4.6)
        s = string(g, hz, 1.2, -42)
        s[-480:] *= np.linspace(1, 0, 480)
        x[SR // 2:SR // 2 + len(s)] += s.astype('<f4')
        for at in np.arange(.2, 4.5, .35 + .08 * (i % 5)):
            x[int(at * SR):int(at * SR) + n] += (.015 * g.standard_normal(n) * np.exp(-np.arange(n) / (.004 * SR))).astype('<f4')
        for mode, targets in (('mono', []), ('poly', []), ('poly', [hz, 1.3348 * hz, 1.7818 * hz])):
            H = [h for h in e.play(x, SR, mode=mode, targets=targets, gain=engine.GAIN) if h[0] / SR > 1.7]
            K.setdefault((mode, bool(targets)), []).append(max([h[0] / SR - 1.7 for h in H if any(z[0] and abs(CENTS(abs(z[1]) or z[2], hz)) < 45 for z in h[3])], default=0.))
    say(sum(t > 2 for v in K.values() for t in v) <= 2, 'while a metronome ticks a string stopped by the hand is gone after (s): Mono, Poly without strings, Poly with a preset ' + ', '.join(f'{np.mean(v):.1f}' for v in K.values()) + f'; longest {max(map(max, K.values())):.1f}')
    q = e.play(np.zeros(3 * SR), SR) + e.play(np.zeros(3 * SR), SR, mode='poly')
    say(not any(z[0] for h in q for z in h[3]), 'nothing is shown in silence')
    n, why = odd(e, 12)
    say(not why, f'{n} odd sounds with settings drawn at random' + (': ' + why if why else ''))
    print(f'{time.time() - t0:.0f} s' + ('' if not bad else f', {len(bad)} WRONG'))
    return len(bad)


def main(a):
    if a and a[0] == '--child':
        sys.exit(run(Path(a[1]) if len(a) > 1 else None))
    if '-h' in a or '--help' in a or (a and a[0] != '--app'):
        print(__doc__)
        return
    cpp = []
    if a:
        p = Path(a[1]).resolve()
        cpp = [str(p / 'app/src/main/cpp' if (p / 'app').exists() else p)]
    # in a process of its own: an engine that refuses something or falls stops it
    code = subprocess.run([sys.executable, '-m', 'lab.quick', '--child', *cpp]).returncode
    if code < 0 or code > 100:
        print(f'WRONG  the engine fell (code {code})')
    sys.exit(bool(code))


if __name__ == '__main__':
    main(sys.argv[1:])

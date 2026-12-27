"""techs.py <guitartechs folder> <out folder> [P1/Set1_min ...] : one Guitar-TECHS recording (room microphone) -> <out>/<P1_Set1_min>.npz with 32 s of its sound and the truth.
There is no sound per string. The midi of the hexaphonic pickup says which notes were fingered (semitones, late, with gaps); pitch, start, end and level are measured in the recording."""
import sys, os, json, time, zlib, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strings as st, room as rm, midi
from strings import R12, OPEN, cents
from scipy.signal import resample_poly, firwin
from scipy.fft import rfft
# stiffness of the open strings of the two guitars: medians over all recordings of a player (first run of this program)
GUITAR = {'P1': np.array([36, 18.4, 12.8, 4.5, 9.6, 2.5]) * 1e-5, 'P2': np.array([20, 11.5, 8.3, 10.3, 8.5, 4.0]) * 1e-5}
ROW = {'E': 0, 'A': 1, 'D': 2, 'G': 3, 'B': 4, 'e': 5}; SEC = 32.0
def demod(y, f, t, n=600):
    """amplitude and phase of a line at f (Hz) in windows of n samples centred on the times t"""
    w = np.hanning(n + 2)[1:-1]; w = w / w.sum(); i = np.round(t * R12).astype(int) - n // 2; p = np.pad(y, (n, n)); S = p[np.clip(i + n, 0, len(p) - n)[:, None] + np.arange(n)[None]]; return 2 * (S * w) @ np.exp(-2j * np.pi * f * (np.arange(n) - n // 2) / R12)
def peaks(y, a, n=8192, nf=32768):
    """clear lines in the n samples from a: frequency, dB below the strongest"""
    x = y[max(0, a):a + n]; w = np.hanning(len(x) + 1)[:len(x)]; A = rfft(x * w, nf); D = rfft(x * np.gradient(w), nf); bn = R12 / nf; M = np.abs(A); F = np.arange(len(M)) * bn - (D * np.conj(A)).imag / (M ** 2 + 1e-20) * R12 / (2 * np.pi); lo, hi = int(60 / bn), int(5000 / bn); big = M[lo:hi].max(); sl = int(round(3.2 * R12 / len(x) / bn))
    p = np.nonzero((M[1:-1] > M[:-2]) & (M[1:-1] >= M[2:]) & (M[1:-1] > .004 * big))[0] + 1; p = p[(p > lo) & (p < hi)]; keep = []
    for q in p:
        s = M[max(0, q - sl):q + sl + 1]
        if M[q] < .12 * s.max(): continue                       # foot of a stronger line
        if M[q] > 5 * np.median(M[max(0, q - 110):q + 111]): keep.append(q)
    keep = np.array(keep, int); return F[keep], 20 * np.log10(M[keep] / big), 20 * np.log10(big * 2 / w.sum())
BL = np.array([0, 3e-5, 6e-5, 1e-4, 1.5e-4, 2.2e-4, 3e-4, 4.5e-4, 7e-4, 1.1e-3])
def series(fr, am, p, span, free=None, K=12, b=None):
    """best harmonic series near p (within span cents) through the peaks: strength, f0, B, index of the peak of every harmonic (-1: none)"""
    k = np.arange(1, K + 1); best = (-1, p, 0, np.full(K, -1))
    for B in (BL if b is None else b):
        f0 = p * 2 ** (np.arange(-span, span + .1, 1.5) / 1200); fk = f0[:, None] * k * np.sqrt(1 + B * k * k); j = np.clip(np.searchsorted(fr, fk), 1, len(fr) - 1); j = np.where(np.abs(fr[j] - fk) < np.abs(fr[j - 1] - fk), j, j - 1); d = np.abs(fr[j] - fk); s = np.exp(-.5 * (d / (.8 + .0008 * fk)) ** 2) * np.clip(am[j] + 46, 0, 30) * (fk < 4900) * (1 if free is None else np.where(free[j], 1, .15)); q = int(np.argmax(s.sum(1)))
        if s[q].sum() > best[0] * 1.001: best = (s[q].sum(), f0[q], B, np.where((d[q] < 2.2 + .0012 * fk[q]) & (fk[q] < 4900), j[q], -1))
    return best
def refine(fr, am, hit, f0, B, free):
    """least squares for f0 and B: (f_k / k)^2 = f0^2 (1 + B k^2), lines that belong to this tone alone count fully"""
    k = np.arange(1, len(hit) + 1)[hit >= 0]; j = hit[hit >= 0]
    if len(k) < 2: return f0 if len(k) == 0 else fr[j[0]] / k[0] / np.sqrt(1 + B * k[0] ** 2), B, 0.0
    w = np.where(free[j], 1.0, .05) * np.clip(am[j] + 46, 1, 30) * np.minimum(k, 6); y = (fr[j] / k) ** 2
    if len(k) >= 4 and k.max() >= 5:
        for r in range(3):
            A = np.stack([np.ones(len(k)), k ** 2.], 1); z = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]; B1 = np.clip(z[1] / z[0], 0, 1.5e-3); f1 = np.sqrt((w * y / (1 + B1 * k * k)).sum() / w.sum()); e = cents(fr[j], f1 * k * np.sqrt(1 + B1 * k * k)); w = np.where(np.abs(e) > 6 + 1800 / fr[j], w * .02, w)
        return float(f1), float(B1), float(np.sqrt((w * e ** 2).sum() / w.sum()))
    f1 = np.sqrt((w * y / (1 + B * k * k)).sum() / w.sum()); e = cents(fr[j], f1 * k * np.sqrt(1 + B * k * k)); return float(f1), float(B), float(np.sqrt((w * e ** 2).sum() / w.sum()))
def main(root, out, name):
    t00 = time.time(); import soundfile as sf; pl, nm = name.split('/'); f = f'{root}/{pl}/exo_{nm}.mp3'; mf = f'{root}/{pl}/midi_{nm}.mid'; seed = zlib.crc32(name.encode()); T_, *_ = midi.read(mf); lab = {i: e[3].decode('latin1') for i, E in enumerate(T_) for e in E if e[1] == 'meta' and e[2] == 3}; raw = [(ROW[lab[tr]], a, b, p, v) for tr, ch, p, v, a, b in midi.notes(mf) if lab.get(tr) in ROW]
    x, r = sf.read(f, dtype='float32', always_2d=True); assert r == 48000; x = x[:, 0].astype(float); y = resample_poly(x, 1, 4, window=firwin(2 * 24 * 4 + 1, .94 / 4, window=('kaiser', 9.0)))
    # the constant shift between midi and sound: jumps of the upper frequencies against the starts of the notes
    good = [n for n in raw if n[2] - n[1] > .3 and n[4] > 15]; e = st.rms(np.diff(y, prepend=0), 120, 60); d = np.clip(e[2:] - e[:-2], 0, 25); d = np.concatenate([[0], d, [0]]); d = d - np.median(d); td = np.arange(len(d)) * 60 / R12; on = np.array([n[1] for n in good]); L = np.arange(-.3, .3, .005); sc = np.array([np.interp(on + l, td, d, left=0, right=0).mean() for l in L]); sc = np.convolve(sc, np.ones(3) / 3, 'same'); shift = float(L[int(np.argmax(sc))]); clear = float(sc.max() / np.sort(sc)[-1 - 12:].min() if False else sc.max() / np.median(np.sort(sc)[-60:]))
    ch = []
    for n in sorted(good, key=lambda n: n[1]):
        n = (n[0], n[1] + shift, n[2] + shift, n[3], n[4])
        if ch and n[1] - ch[-1][0][1] < .6 and n[0] not in [q[0] for q in ch[-1]]: ch[-1].append(n)
        elif not ch or n[1] - ch[-1][0][1] > .6: ch.append([n])
    starts = [c[0][1] for c in ch]; total = len(x) / 48000; can = [i for i, s in enumerate(starts) if s > .05 and s - .4 + SEC <= total] or [0]; i0 = can[int(np.random.default_rng(seed).integers(len(can)))]; q = max(0, starts[i0] - .4); ea = st.rms(y[int(q * R12):int((starts[i0] - .05) * R12)], 240, 120); t0 = max(0.0, q + (int(np.argmin(ea)) * .01 if len(ea) else 0)); t0 = round(t0 * 100) / 100; dur = min(SEC, total - t0); y = y[int(t0 * R12):int((t0 + dur) * R12)]; x = x[int(t0 * 48000):int((t0 + dur) * 48000)]
    hum = rm.steady_lines(y); hums = np.array([h[0] for h in hum] + [-99.]); seg = [[(n[0], n[1] - t0, n[2] - t0, n[3], n[4]) for n in c] for c in ch if c[0][1] - t0 > -.05 and c[0][1] - t0 < dur - .5]; hf = st.rms(np.diff(y, prepend=0), 36, 12)
    use = np.bincount([n[0] for c in ch for n in c], minlength=6); usual = [s for s in range(6) if use[s] > .35 * len(ch)]
    tune = np.zeros(6); Bs = GUITAR[pl].copy(); chords = []; missing = 0; dropped = 0; extra = 0
    for turn in range(2):       # the second time with the tuning and the stiffness that the first one gave
        off = [[] for _ in range(6)]; bb = [[] for _ in range(6)]; chords = []; missing = dropped = extra = 0
        for i, c in enumerate(seg):
            lim = seg[i + 1][0][1] if i + 1 < len(seg) else dur; a = max(n[1] for n in c) + .14; b_ = min(lim - .05, a + 8192 / R12)
            if b_ - a < .25: continue
            fr, am, lv = peaks(y, int(a * R12), int((b_ - a) * R12)); free = np.ones(len(fr), bool); tones = []; owner = np.zeros(len(fr), int); room_tone = np.abs(fr[:, None] - hums[None]).min(1) < 1.2
            if len(fr) < 3: continue
            cand = [(n[0], 440 * 2 ** ((n[3] - 69) / 12), n) for n in c]
            for s, p, n in cand:
                bl = None if np.isnan(Bs[s]) else np.array([.6, .8, 1, 1.25, 1.6]) * Bs[s] * (p / OPEN[s]) ** 2; S_, f0, B, hit = series(fr, am, p * 2 ** (tune[s] / 1200), 55 if turn == 0 else 22, None, b=bl); tones.append(dict(s=s, f0=f0, B=B, hit=hit, n=n)); owner[hit[hit >= 0]] += 1
            for z in tones: z['f0'], z['B'], z['res'] = refine(fr, am, z['hit'], z['f0'], z['B'], owner == 1)
            # a fingered note is believed when its lines are there; one that lies an octave (12th, two octaves) below another and has nothing of its own is a slip of the midi pickup
            ok = []
            for z in tones:
                h = z['hit'][z['hit'] >= 0]; low = -99.0; up = [q for q in tones if q is not z and any(abs(cents(q['f0'], m * z['f0'])) < 45 for m in (2, 3, 4))]
                if up:
                    u = np.zeros(len(fr), bool)
                    for q in up: u[q['hit'][q['hit'] >= 0]] = True
                    mine = h[~u[h]]; low = am[mine].max(initial=-60) - am[h].max(initial=-60)
                    if low < -20: z['bad'] = True; continue
                al = owner[h] == 1; strong = am[h] > -40; short = z['n'][2] - z['n'][1] < .7
                if (al & (am[h] > -30)).sum() >= 2 or not short and (strong.sum() >= 2 or (am[h] > -20).any()): ok.append(z)
                else: z['bad'] = True
            for z in tones:
                if z.get('bad'): h = z['hit'][z['hit'] >= 0]; owner[h] -= 1; dropped += 1
            # lines that no fingered note explains: another string?
            for r_ in range(3):
                left = (owner == 0) & (am > -36) & ~room_tone; have = [z['s'] for z in ok]
                if left.sum() < 2: break
                best = None
                for s in range(6):
                    if s in have: continue
                    for fret in range(0, 21):
                        p = OPEN[s] * 2 ** (fret / 12 + tune[s] / 1200)
                        if any(abs(cents(p, q['f0'])) < 80 for q in ok): continue
                        bl = np.array([1e-4, 2.5e-4]) * 2 ** (fret / 6) if np.isnan(Bs[s]) else np.array([1.0]) * Bs[s] * (p / OPEN[s]) ** 2
                        S_, f0, B, hit = series(fr, am, p, 40 if turn == 0 else 25, left, b=bl); h = hit[hit >= 0]
                        if len(h) == 0: continue
                        nl = left[h]; kk = np.nonzero(hit >= 0)[0] + 1; kl = kk[nl]; first3 = (hit[:3] >= 0).sum(); score = S_ + (12 if s in usual and s not in [n[0] for n in c] else 0) + (6 if fret == 0 else 0)
                        if nl.sum() >= 2 and first3 >= 2 and (1 in kl or 2 in kl) and (nl.sum() >= 3 or am[h][nl].max() > -18) and (best is None or score > best[0]): best = (score, dict(s=s, f0=f0, B=B, hit=hit, n=None, fret=fret, nl=int(nl.sum())))
                if best is None: break
                z = best[1]; owner[z['hit'][z['hit'] >= 0]] += 1; z['f0'], z['B'], z['res'] = refine(fr, am, z['hit'], z['f0'], z['B'], owner == 1); ok.append(z); extra += 1; missing += z['s'] in usual
            for z in ok:
                nom = OPEN[z['s']] * 2 ** (np.round(12 * np.log2(z['f0'] / OPEN[z['s']])) / 12); off[z['s']].append(cents(z['f0'], nom)); h = z['hit'][z['hit'] >= 0]
                if (z['hit'] >= 0).sum() >= 4 and np.nonzero(z['hit'] >= 0)[0].max() >= 4 and z['res'] < 4: bb[z['s']].append(z['B'] / (z['f0'] / OPEN[z['s']]) ** 2)
            rest = [(float(q), float(w)) for q, w, o, h_ in zip(fr, am, owner, room_tone) if o == 0 and w > -30 and not h_]; chords.append(dict(c=c, a=a, tones=ok, lim=lim, bad=[z for z in tones if z.get('bad')], rest=rest, lv=lv))
        for s in range(6):
            if len(off[s]) >= 2: tune[s] = np.median(off[s])
    seenB = [float(np.median(b)) if len(b) >= 2 else 0.0 for b in bb]; B0 = Bs; stiff = lambda s, f: B0[s] * (np.maximum(f, 1) / OPEN[s]) ** 2
    # every tone followed through its chord
    noise = np.percentile(np.abs(np.array([rm.look(y, e_) for e_ in range(4096, len(y), 2048)])), 15, 0) / (rm.HANN.sum() / 2); tones = [[] for _ in range(6)]; HH = np.zeros((len(y), 6))
    for c in chords:
        P = [(z, z['f0']) for z in c['tones']]
        for z, f0 in P:
            s = z['s']; K = np.arange(1, 1 + min(16, int(4900 / f0))); fk = f0 * K * np.sqrt(1 + stiff(s, f0) * K * K); far = np.full(len(K), 1e9)
            for q, g0 in P:
                if q is not z: k2 = np.arange(1, 1 + int(5000 / g0)); g = g0 * k2 * np.sqrt(1 + stiff(q['s'], g0) * k2 * k2); far = np.minimum(far, np.min(np.abs(fk[:, None] - g[None]), 1))
            nk = noise[np.clip((fk / rm.BN).astype(int), 0, rm.NB - 1)]; ta = z['n'][1] if z['n'] else np.median([n[1] for n in c['c']]); lim = c['lim'] if c['lim'] < dur else dur; tt = np.arange(ta - .25, min(lim + .12, dur - .02), .005); tt = tt[tt > .02]
            amp = np.array([np.abs(demod(y, q, tt)) for q in fk]).T; mid = (tt > ta + .1) & (tt < ta + .6); lev = np.median(amp[mid], 0); t2 = tt[::4]; n0 = nk; amp2 = np.array([np.interp(tt, t2, np.abs(demod(y, q, t2, 2048))) for q in fk]).T; amp4 = np.array([np.interp(tt, tt[::8], np.abs(demod(y, q, tt[::8], 4096))) for q in fk]).T; nk = nk * 2.6; own_ = (far > 26) & (lev > 3 * nk)      # noise in the short windows used here
            if not own_.any(): own_ = (far > 9) & (lev > 3 * nk)
            sure = own_.any(); pick = np.nonzero(own_ if sure else lev > 2 * nk)[0]
            if not len(pick): continue
            pick = pick[np.argsort(-lev[pick])][:5]; E = np.sqrt((amp[:, pick] ** 2).sum(1))
            # start: half of the first plateau, then the nearest jump of the upper frequencies
            w = np.nonzero((tt > ta - .15) & (tt < ta + .3))[0]; hit = None
            for j in w:
                pl_ = E[j + 8:j + 28].max(initial=0)
                if E[j] < .5 * pl_ and E[min(j + 1, len(E) - 1)] >= .5 * pl_ and E[max(0, j - 12):j + 1].min() < .4 * pl_ and pl_ > .35 * E[w].max(): hit = tt[j] + .0025; break
            ons = hit if hit is not None else ta; o2, jump = st.onset(hf, ons, .03, .03); ons = o2 if jump >= 5 else ons; soft = hit is None
            # end: where it falls by 14 dB within 0.12 s, or when its best line no longer stands clear of the room in a look of a third of a second
            vis = (20 * np.log10(amp4[:, pick] / n0[pick] + 1e-9)).max(1)
            j0 = np.searchsorted(tt, ons + .06); EL = (20 * np.log10(np.maximum(amp[:, pick], nk[pick]) + 1e-9)).mean(1); stop = None; offt = None
            for j in range(j0, len(tt)):
                ref = EL[max(j0, j - 24):j + 1].max()
                if EL[j] < ref - 14 and tt[j] > ons + .1 and EL[j:j + 50].max() < ref - 9: m = np.nonzero(EL[max(j0, j - 24):j + 1] >= ref - 6)[0][-1] + max(j0, j - 24); stop = float(tt[m] + .0025); offt = stop + .02; break
                if tt[j] > ons + .2 and vis[j:j + 50].max() < 15: offt = float(tt[j]); break
            if offt is None: offt = float(min(tt[-1], lim)); stop = float(lim) if lim < dur - .01 else None
            if offt - ons < .1: continue
            # pitch from the lines that nobody shares
            tf = np.arange(ons + .05, offt - .03, .02); tf = np.round(tf * R12) / R12
            if len(tf) < 3: continue
            ph = []; wt = []; fr2 = []
            for k_ in np.nonzero(own_)[0] if sure else pick:
                lng = (tf > ons + .12) & (tf < offt - .12); z1, z2 = [np.where(lng, demod(y, fk[k_], tf + h_, 2048), demod(y, fk[k_], tf + h_, 1024)) for h_ in (-.01, .01)]; df = np.angle(z2 * np.conj(z1) * np.exp(-2j * np.pi * fk[k_] * .02)) / (2 * np.pi * .02); a1 = np.minimum(np.abs(z1), np.abs(z2)); snr = a1 / (n0[k_] * np.where(lng, 1.41, 2.0)); fr2.append((fk[k_] + df) / (K[k_] * np.sqrt(1 + stiff(s, f0) * K[k_] ** 2))); wt.append(np.where(snr > 4, (np.minimum(K[k_], 6) * np.minimum(snr, 60)) ** 2, 0) * (np.abs(df) < 9))
            fr2 = np.array(fr2); wt = np.array(wt)
            for r_ in range(3): W_ = wt.sum(0); m = (wt * fr2).sum(0) / np.maximum(W_, 1e-9); wt = np.where(np.abs(cents(fr2, m)) > 7 + 900 / np.maximum(fk[np.nonzero(own_)[0] if sure else pick], 1)[:, None], wt * .03, wt)
            W_ = wt.sum(0); m = (wt * fr2).sum(0) / np.maximum(W_, 1e-9); sd = np.sqrt((wt * np.where(wt > 0, cents(fr2, m), 0) ** 2).sum(0) / np.maximum(W_, 1e-9)); gd = (W_ > 60) & (np.abs(cents(np.maximum(m, 1), f0)) < 60)
            if gd.sum() >= 3: gd &= st.steady(m, gd, 8)
            good_ = sure and gd.sum() >= 5 and np.median(sd[gd]) < 6 and not (soft and z['n'] is None and offt - ons < .4)
            if gd.sum() < 3: tm, fm, sm = np.array([ons + .05, offt - .03]), np.array([f0, f0]), np.array([9., 9.])
            else: tm, fm, sm = tf[gd], m[gd], sd[gd]
            lv_ = np.interp(tm, tt, EL)
            # what this string plays: its lines with the size they have in the recording
            i = np.arange(int(ons * R12), min(len(y), int((offt + .01) * R12))); tm_ = i / R12; ff = np.exp(np.interp(tm_, tm, np.log(fm))); phi = 2 * np.pi * np.cumsum(ff) / R12; edge = np.minimum(1, (tm_ - ons) / .002) * (np.clip((offt + .01 - tm_) / .03, 0, 1) if stop else 1)
            for kk, q in enumerate(K):
                if lev[kk] > 1.5 * nk[kk]: mix = np.clip((np.minimum(tt - ons, offt - tt) - .1) / .05, 0, 1); hold = amp2[:, kk] * mix + amp[:, kk] * (1 - mix); hold = np.where(tt < ons + .03, np.interp(ons + .03, tt, amp[:, kk]), hold); hold = np.where((tt > offt - .045), np.interp(offt - .045, tt, amp[:, kk]), hold) if stop else hold; HH[i, s] += np.interp(tm_, tt, hold) * edge * np.cos(q * np.sqrt(1 + stiff(s, f0) * q * q) * phi)
            tones[s].append(st.Tone(s=s, on=float(ons), off=float(offt), stop=stop, src='note' if z['n'] else 'found', sure=bool(good_), t=tm, f=fm, sd=sm, nl=np.full(len(tm), int(own_.sum())), lev=lv_, ann=(z['n'][1], z['n'][2], 440 * 2 ** ((z['n'][3] - 69) / 12)) if z['n'] else None, nx=None, jump=jump, f0=f0))
    for s in range(6): tones[s].sort(key=lambda z: z.on)
    first = min([z.on for s in range(6) for z in tones[s]], default=0); lead = 1.0 if first < 1.0 else 0.0; y48 = rm.front(x, 48000, seed, lead, hum); m12 = resample_poly(y48, 1, 4, window=firwin(2 * 24 * 4 + 1, .94 / 4, window=('kaiser', 9.0))); H2 = np.zeros((len(m12), 6)); k = int(lead * R12); q = min(len(HH), len(m12) - k); H2[k:k + q] = HH[:q]
    for s in range(6):
        for z in tones[s]: z.on += lead; z.off += lead; z.t = z.t + lead; z.stop = None if z.stop is None else z.stop + lead; z.ann = None if z.ann is None else (z.ann[0] + lead, z.ann[1] + lead, z.ann[2])
    G = np.arange(int(np.ceil(len(y48) / 960))) * rm.HOP; hz, now, may = rm.columns(tones, G); T = len(G)
    def maybe(f, a, b, s):       # into the row of the string if it is free, else into any free one
        c = (G >= a) & (G < b)
        for q in [s] + list(range(6)):
            if not (may[q, c] > 0).any(): may[q, c] = f; return
    for c in chords:
        end_ = min(c['lim'], dur) + lead
        for z in c['bad']: near = [q for q, w in c['rest'] if abs(cents(q, z['f0'])) < 60]; maybe(near[0] if near else z['f0'], z['n'][1] + lead, min(end_, z['n'][2] + lead + .3), z['s'])
        for q, w in c['rest']:      # a line of its own, not beside a harmonic of what sounds: named by itself
            if w > -26 and q < 1300 and all(abs(cents(q, z['f0'] * h * np.sqrt(1 + z['B'] * h * h))) > 45 for z in c['tones'] for h in range(1, 14)): maybe(q, c['c'][0][1] + lead, end_, 0)
    class One:
        db = staticmethod(lambda s, f: np.zeros(np.shape(f)))
        def __call__(z, s, f): return np.ones(np.shape(f)) if np.ndim(f) else 1.0
    hidden = 0
    for c in chords:
        gone = [s for s in usual if s not in [z['s'] for z in c['tones']]]
        if not gone: continue
        fr, am, lv = peaks(y, int(c['a'] * R12), int(min(8192, max(3000, (min(c['lim'], dur) - .05 - c['a']) * R12)))); end_ = min(c['lim'], dur) + lead
        for q, w in zip(fr, am):
            if w > -20 and np.abs(q - hums).min() > 1.2 and any(OPEN[s] * .97 < q < OPEN[s] * 3.2 for s in gone) and all(abs(cents(q, z['f0'])) > 60 for z in c['tones']) and (np.abs(cents(fr, 2 * q)) < 25).any(): maybe(float(q), c['c'][0][1] + lead, end_, gone[0]); hidden += 1
    J, C, _ = rm.judge(m12, H2, tones, hz, G, lead, stiff, One()); V, TT, tr = rm.listing(tones); ex = J['ex']; n_on = np.array([(z.on - z.ann[0], z.jump) for s in range(6) for z in tones[s] if z.ann])
    np.savez(f'{out}/{pl}_{nm}.npz', pcm=y48.astype('<f4'), hz=hz, now=now, may=may, lead=lead, tr=tr, B0=B0, tune=tune, hum=np.array(hum).reshape(-1, 2), seenB=np.array(seenB), js=json.dumps(dict(voices=V, tones=TT, shift=shift, start=t0, rest=[[c['c'][0][1] + lead, c['rest']] for c in chords], bad=[[c['c'][0][1] + lead, [(z['s'], z['f0']) for z in c['bad']]] for c in chords])), **J)
    m = ex[:, 0] > lead + .3; print(f"{name} from {t0:.2f} s, shift {shift*1000:.0f} ms (clear {clear:.1f}) chords {len(chords)} midi notes {sum(len(c) for c in seg)} not in the sound {dropped} not in the midi {extra} may hide {hidden} | sure {len(V)} unsure {sum(not t['sure'] for t in TT)} | steady tones of the room {len(hum)} | tuning {np.round(tune).astype(int)} B seen {np.round(np.array(seenB)*1e5,1)} | explained {10*np.log10(ex[m,1].sum()/ex[m,2].sum()):.1f} dB, median look {np.median(10*np.log10(ex[m,1]/ex[m,2])):.1f} | left-over lines per look {len(J['left'])/len(ex):.2f} | start minus midi ms {np.round(np.percentile(n_on[:,0]*1000,[10,50,90])) if len(n_on) else ''} | {time.time()-t00:.0f} s", flush=True)
if __name__ == '__main__':
    root, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); L = sys.argv[3:] or [p.replace('\\', '/').split('/')[-2] + '/' + os.path.basename(p)[4:-4] for p in sorted(glob.glob(root + '/P?/exo_*.mp3'))]
    for n in L:
        if len(sys.argv) > 3 or not os.path.exists(f"{out}/{n.replace('/', '_')}.npz"): main(root, out, n)

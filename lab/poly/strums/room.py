"""from strings to the microphone: quiet in front, how loud each string is in the clip, which of its lines stand clear, what stays unexplained. Shared by gs.py and techs.py; everything at 12 kHz, looks of 4096 samples (the 16384 of bench/sets.py at 48 kHz)"""
import numpy as np
from scipy.fft import rfft, irfft
R12 = 12000; LW = 4096; LN = 8192; BN = R12 / LN; NB = int(5200 / BN); HANN = np.hanning(LW); STEP = 240      # 20 ms
def quiet(x, rate, forbid=None):
    """spectrum (amplitude per bin of a 4096-point look at 12 kHz ...) of the clip's own quietest moments: per frequency the 5th percentile over time; lines that belong to strings are cut down to their surroundings"""
    n = int(rate * .1); n += n % 2; w = np.hanning(n); F = np.lib.stride_tricks.sliding_window_view(x, n)[::n // 2]; P = np.abs(rfft(F * w, axis=1)) ** 2; return P, n, w
def preroll(x, rate, seconds, seed, keep=.12):
    """noise with the spectrum of the quietest moments of x (the quietest keep share of all 0.1 s pieces, per frequency), random phases"""
    P, n, w = quiet(x, rate); q = np.sort(P, 0); k = max(2, int(len(P) * keep)); S = q[:k].mean(0)
    # the mean of the lowest share of exponentially spread values is too low: put it back
    u = np.linspace(0, 1, 4001)[1:-1]; m = -np.log(1 - u); corr = m[:max(1, int(len(m) * k / len(P)))].mean(); S = S / corr
    # narrow peaks are the tails of strings, not the room: cut them to 1.6 times the median around them
    v = 31; pad = np.pad(S, v // 2, 'edge'); med = np.median(np.lib.stride_tricks.sliding_window_view(pad, v), 1); med = np.minimum(med, np.minimum.accumulate(np.concatenate([med[:3], med[3:]])) * 1e9); S = np.minimum(S, 1.6 * med) if len(S) > v else S
    N = 2 * int(round(seconds * rate / 2)) + 2; g = np.random.default_rng(seed); f = np.fft.rfftfreq(N, 1 / rate); amp = np.sqrt(np.interp(f, np.arange(len(S)) * rate / n, S) / (w ** 2).sum()); z = rfft(g.standard_normal(N)) * amp; return irfft(z, N)
def noise_bands(P):
    """like bench/sets.py: median in 24 bands. P: magnitudes, NB bins"""
    z = NB // 24; nn = np.repeat(np.median(P[:24 * z].reshape(24, z), 1), z); return np.concatenate([nn, np.full(NB - len(nn), nn[-1])])
def look(x, e):
    """spectrum of the look that ends at sample e (12 kHz)"""
    s = e - LW; a = x[max(0, s):max(0, e)]
    if s < 0: a = np.concatenate([np.zeros(-s if e > 0 else LW), a])[-LW:]
    if len(a) < LW: a = np.concatenate([a, np.zeros(LW - len(a))])
    return rfft(a * HANN, LN)[:NB]
def delay(H, m):
    """how much later the microphone hears it than the pickup (s): jumps of the upper frequencies in 0.5 ms steps, compared string by string; looked for between 0.5 and 4.5 ms (0.2 to 1.5 m)"""
    def env(x): y = np.diff(x, prepend=x[:1]) ** 2; c = np.cumsum(np.concatenate([[0], y])); i = np.arange(24, len(x) - 24, 6); e = 10 * np.log10(c[i + 12] - c[i - 12] + 2e-5 * c[-1] / len(x) + 1e-12); d = np.clip(e[4:] - e[:-4], 0, 20); return d - d.mean()
    b = env(m); r = np.zeros(9)
    for s in range(H.shape[1]):
        a = env(H[:, s]); v = (a ** 2).sum()
        if v > 0: r += [float((a[20:-60] * b[20 + l:len(b) - 60 + l]).sum()) / np.sqrt(v * (b ** 2).sum()) for l in range(1, 10)]
    k = int(np.argmax(r)); return (k + 1) * .0005, float(r[k])
def segments(tones, X, t0, t1, stiff, reach=60):
    """a string's own spectrum cut into one piece per line, borders half-way between neighbours: list of (lo, hi, frequency). tones: those of one string that sound within the look"""
    fr = []
    for z in tones:
        i = (z.t >= t0) & (z.t <= t1); f = float(np.median(z.f[i])) if i.any() else float(z.f[np.argmin(np.abs(z.t - .5 * (t0 + t1)))]); k = np.arange(1, 1 + int(5000 / f)); fk = f * k * np.sqrt(1 + stiff(z.s, f) * k * k); fr += list(fk[fk < 5150])
    fr = np.sort(fr); one = []; M = np.abs(X)
    for x in fr:            # two tones of one string within the look: lines closer than 9 Hz are one piece, named after the stronger
        if one and x - one[-1] < 9: one[-1] = x if M[min(NB - 1, int(round(x / BN)))] > M[min(NB - 1, int(round(one[-1] / BN)))] else one[-1]
        else: one.append(x)
    out = []
    for i, x in enumerate(one): lo = max((one[i - 1] + x) / 2 / BN if i else 0, x / BN - reach); hi = min((one[i + 1] + x) / 2 / BN if i + 1 < len(one) else 1e9, x / BN + reach); out.append((max(1, int(np.ceil(lo))), min(NB - 1, int(np.ceil(hi)) - 1), x))
    return [s for s in out if s[1] > s[0]]
def solve(R, SEG, XS, G, nn):
    """complex factor for every piece so that the sum of all pieces makes the microphone's spectrum. SEG: list of (string, lo, hi, f); G(s, f): expected size of the factor (None: unknown); returns the factors and whether the line stood alone (nothing of another string within 9 bins that reaches an eighth of it)"""
    n = len(SEG); alone = np.zeros(n, bool); core = [(max(1, int(f / BN) - 9), min(NB - 1, int(f / BN) + 10)) for s, a, b, f in SEG]; H2 = (NB + 1) // 2; B = np.zeros((H2, n), np.complex64)
    wt = (1 / np.sqrt((2 * nn) ** 2 + (.05 * np.abs(R)) ** 2 + (.004 * np.abs(R).max()) ** 2))[::2]     # every second bin is enough: the look is padded to twice its length
    for q, (s, a, b, f) in enumerate(SEG): i = np.arange((a + 1) // 2, b // 2 + 1); B[i, q] = XS[s][2 * i] * wt[i]
    nb = np.sqrt((np.abs(B) ** 2).sum(0)) + 1e-9; B /= nb; K = (B.conj().T @ B).astype(complex); pr = np.array([1.0 / (2.0 * G(s, f) * nb[q]) ** 2 if G is not None else 3e-3 for q, (s, a, b, f) in enumerate(SEG)]); c = np.linalg.solve(K + np.diag(np.minimum(pr, 1e6) + 1e-6), B.conj().T @ (R[::2] * wt).astype(np.complex64)) / nb
    for q, (s, a, b, f) in enumerate(SEG): lo, hi = core[q]; me = np.abs(XS[s][lo:hi]).max() * abs(c[q]); alone[q] = all(np.abs(XS[SEG[j][0]][max(lo, SEG[j][1]):min(hi, SEG[j][2] + 1)]).max(initial=0) * abs(c[j]) < .12 * me for j in range(n) if SEG[j][0] != s and SEG[j][1] < hi and SEG[j][2] >= lo)
    return c, alone
class Curve:
    """smooth size of the factor over frequency, per string, drawn towards the curve of all strings together"""
    def __init__(z, pts, S=6, width=.07, prior=6.0):
        z.g = np.linspace(np.log2(55), np.log2(5300), 240); P = np.array(pts, float).reshape(-1, 4); lf = np.log2(np.maximum(P[:, 1], 30)); y = 20 * np.log10(np.maximum(P[:, 2], 1e-9)); w = P[:, 3]; s = P[:, 0].astype(int); z.n = np.bincount(s, minlength=S)
        off = np.zeros(S)
        def smooth(lf, y, w, base, pw, wd):
            if not len(lf): return base.copy()
            K = np.exp(-.5 * ((z.g[:, None] - lf[None]) / wd) ** 2) * w[None]; W_ = K.sum(1)
            # weighted median per grid point (robust against wrong lines)
            r = y - np.interp(lf, z.g, base); o = np.argsort(r); cs = np.cumsum(K[:, o], 1); j = np.argmax(cs >= .5 * W_[:, None] - 1e-12, 1); med = r[o][j]; return base + med * W_ / (W_ + pw)
        base = np.full(len(z.g), np.median(y) if len(y) else 0.0)
        for it in range(3):
            base = smooth(lf, y - off[s], w, np.full(len(z.g), np.median(y - off[s]) if len(y) else 0.0), .5, .09); base = np.convolve(np.pad(base, 3, 'edge'), np.ones(7) / 7, 'valid')
            for q in range(S):
                m = s == q
                if m.sum() >= 5: off[q] = np.median(y[m] - np.interp(lf[m], z.g, base))
        z.c = [smooth(lf[s == q], y[s == q], w[s == q], base + off[q], prior, width) for q in range(S)]; z.base = base; z.off = off
        z.err = y - np.array([np.interp(a, z.g, z.c[b]) for a, b in zip(lf, s)]) if len(y) else y
    def db(z, s, f): return np.interp(np.log2(np.maximum(f, 30)), z.g, z.c[s])
    def __call__(z, s, f): return 10 ** (z.db(s, f) / 20)
def count(A, R, nn, others, places):
    """seen and own of bench/sets.py. A: the string's part of the spectrum, R: the clip, others: pitches of the other strings, places: where its lines lie (Hz)"""
    M = np.abs(A); mine = np.zeros(NB, bool)
    for f in places: mine[max(1, int(f / BN) - 6):int(f / BN) + 8] = True
    rest = np.abs(R - A); big = np.abs(R).max(); pk = np.nonzero((M[1:-1] > M[:-2]) & (M[1:-1] >= M[2:]) & (M[1:-1] > 1.4 * rest[1:-1]) & (M[1:-1] > 4 * nn[1:-1]) & (M[1:-1] > .006 * big) & mine[1:-1])[0] + 1; pk = pk[np.argsort(-M[pk])]; keep = []
    for x in pk:
        if all(abs(x - y) > 12 for y in keep): keep.append(x)
        if len(keep) >= 12: break
    fr = np.array(keep) * BN; free = np.ones(len(keep), bool)
    for o in others: hh = np.maximum(1, np.round(fr / o)); free &= np.abs(fr - hh * o) > np.maximum(4.0, fr * .0058)
    n, own = len(keep), int(free.sum()); far = lambda j: M[j] > 4 * rest[j] and M[j] > 15 * nn[j]
    if n == 1 and far(keep[0]): n = 2
    if own == 1 and far(keep[int(np.argmax(free))]): own = 2
    return n, own

HOP = .02; cents = lambda a, b: 1200 * np.log2(np.maximum(a, 1e-9) / np.maximum(b, 1e-9))
def steady_lines(y):
    """hum and other tones of the room that never change: (Hz, amplitude). Lines whose lowest tenth over time stands 10 dB above the surroundings and lies within 6 dB of their median"""
    P = np.array([np.abs(look(y, e)) for e in range(LW, len(y), 1200)]); lo, mid = np.percentile(P, [10, 50], 0); v = 61; med = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(lo, v // 2, 'edge'), v), 1); out = []
    for p in np.nonzero((lo[1:-1] > lo[:-2]) & (lo[1:-1] >= lo[2:]) & (lo[1:-1] > 3.2 * med[1:-1]) & (mid[1:-1] < 2 * lo[1:-1]))[0] + 1:
        if p * BN < 30 or lo[p] < lo[max(0, p - 12):p + 13].max(): continue
        a, b, c = np.log(lo[p - 1:p + 2] + 1e-12); out.append(((p + .5 * (a - c) / (a - 2 * b + c)) * BN, float(lo[p] / (HANN.sum() / 2))))
    return out
def front(x, rate, sd, lead, lines=()):
    """lead seconds of quiet before the recording, faded into it within 5 ms; lines: steady tones of the room (Hz, amplitude) that belong into the quiet as well"""
    if not lead: return x
    k = int(.005 * rate); n = int(lead * rate); q = preroll(x, rate, lead + .005, sd); g = np.random.default_rng(sd + 1); t = np.arange(len(q)) / rate
    for f, a in lines: q = q + a * np.cos(2 * np.pi * f * t + g.uniform(0, 6.28))
    r = np.linspace(0, 1, k); y = np.concatenate([q[:n], x]); y[n:n + k] = x[:k] * r + q[n:n + k] * (1 - r); return y
def columns(tones, G):
    """hz (mean pitch over the part of the look that belongs to the tone, weighted as the look weighs it), now (pitch at that very moment), may; 6 rows, one column per 20 ms. The look: 16384 samples at 48 kHz, ends 20 ms later"""
    T = len(G); hz = np.zeros((6, T)); now = np.zeros((6, T)); may = np.zeros((6, T))
    for s in range(6):
        for z in tones[s]:
            z.med = float(np.median(z.f)); c = np.nonzero((G >= z.on + .005) & (G < z.off))[0]
            if not len(c): continue
            if not z.sure: may[s, c] = z.med; continue
            # everything the string did shortly before at (nearly) this pitch is in the same look and is heard as the same tone
            old = [q for q in tones[s] if q.sure and q.on < z.on and q.off > z.on - .4 and abs(cents(q.f[-3:].mean(), z.f[:3].mean())) < 60]; t = np.concatenate([q.t for q in old] + [z.t]); f = np.concatenate([q.f for q in old] + [z.f]); lv = np.concatenate([q.lev for q in old] + [z.lev]); sd = np.concatenate([q.sd for q in old] + [z.sd]); lo = 10 ** (np.clip(lv - lv.max(), -50, 0) / 20) / (1 + sd / 3)
            for k in c:
                e = max(G[k] + .02, z.on + .07); u = (t - (e - .3413)) / .3413; w = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)) ** 2, 0) * lo; hz[s, k] = np.exp((w * np.log(f)).sum() / w.sum()) if w.sum() > 1e-7 else z.f[np.argmin(np.abs(z.t - G[k]))]; now[s, k] = np.exp(np.interp(G[k], z.t, np.log(z.f)))
    # what may still ring: the tail of a tone that was stopped (0.4 s) or faded away (1 s), up to the next one on the string
    for s in range(6):
        for z in tones[s]:
            if not z.sure: continue
            nxt = min([q.on for q in tones[s] if q.on > z.on + .001] + [1e9]); b_ = min(nxt, z.off + (.4 if z.stop else 1.0)); c = np.nonzero((G >= z.off - .001) & (G < b_))[0]; may[s, c] = np.where((hz[s, c] == 0) & (may[s, c] == 0), z.f[-3:].mean(), may[s, c])
    return hz, now, may
def judge(m12, HH, tones, hz, G, lead, stiff, curve=None):
    """compares the microphone with the strings, look by look (every 0.1 s). HH: what every string plays (its pickup, on the clock of the clip). curve None: the way from pickup to microphone is estimated first, from lines that stand alone"""
    T = len(G); K = np.arange(0, T, 5); ends = np.round((G[K] + .02) * R12).astype(int); act = [sorted(tones[s], key=lambda z: z.on) for s in range(6)]
    # noise of the room: the lowest looks per frequency
    Rs = np.array([look(m12, e) for e in ends]); P = np.abs(Rs); valid = ends >= LW; q = np.sort(P[valid] ** 2, 0)[:max(3, int(valid.sum() * .06))].mean(0); room_ = np.sqrt(q / max(1e-9, -np.log(1 - np.linspace(0, .06, 50)).mean())); nn = noise_bands(np.minimum(room_, 3 * noise_bands(room_)))
    XS = np.array([[look(HH[:, s], e) for s in range(6)] for e in ends])
    def pieces(j):
        t1 = ends[j] / R12; t0 = t1 - .3413; o = []
        for s in range(6):
            z = [q for q in act[s] if q.on < t1 - .02 and q.off > t0 + .02 and q.lev.max() > -98]
            if z: o += [(s, a, b, f) for a, b, f in segments(z, XS[j, s], t0, t1, stiff)]
        return o
    SEG = [pieces(j) for j in range(len(K))]; pts = []
    if curve is None:
        for j in range(len(K)):
            if not SEG[j] or ends[j] < (lead + .2) * R12: continue
            c, al = solve(Rs[j], SEG[j], XS[j], None, nn)
            for q, (s, a, b, f) in enumerate(SEG[j]):
                a, b = max(a, int(f / BN) - 9), min(b, int(f / BN) + 10); am = np.abs(c[q]) * np.abs(XS[j, s, a:b + 1]).max()
                if al[q] and am > 5 * nn[int(f / BN)] and np.abs(XS[j, s, a:b + 1]).max() > .004 * np.abs(XS[j, s]).max(): B = XS[j, s, a:b + 1]; e = Rs[j, a:b + 1] - c[q] * B; pts.append((s, f, abs(c[q]), max(0.0, 1 - (np.abs(e) ** 2).sum() / ((np.abs(Rs[j, a:b + 1]) ** 2).sum() + 1e-20)) ** 2))
        pts = [p for p in pts if p[3] > .25]; curve = Curve(pts)
    C = curve
    # second pass with the curve as expectation; what is found decides over seen and own; what is left is looked at
    seen = np.zeros((6, T), np.int16); own = np.zeros((6, T), np.int16); left = []; ex = []; EE = np.zeros((len(K), NB), np.float16)
    for j, k in enumerate(K):
        R = Rs[j]; seg = SEG[j]; A = np.zeros((6, NB), complex)
        if seg:
            c, al = solve(R, seg, XS[j], C, nn)
            for q, (s, a, b, f) in enumerate(seg): g = C(s, f) * (10 if al[q] else 3.2); cc = c[q] * min(1.0, g / (abs(c[q]) + 1e-12)); A[s, a:b + 1] += cc * XS[j, s, a:b + 1]
        on = [s for s in range(6) if hz[s, k:k + 5].any()]; p = {s: hz[s, k:k + 5][hz[s, k:k + 5] > 0][0] for s in on}
        for s in on:
            grp = [q for q in on if abs(cents(p[q], p[s])) < 40]; n, o = count(A[grp].sum(0), R, nn, [p[q] for q in on if q not in grp], [f for q, a, b, f in seg if q in grp]); seen[s, k:k + 5] = n; own[s, k:k + 5] = o
        E = R - A.sum(0); lo = int(60 / BN); ex.append((G[k], (np.abs(R[lo:]) ** 2).sum(), (np.abs(E[lo:]) ** 2).sum(), (nn[lo:] ** 2).sum()))
        # lines that are left over: narrow, clearly above the room and the surroundings, not just the error beside a strong known line
        M = np.abs(E); big = np.abs(R).max(); EE[j] = np.clip(20 * np.log10(M / big + 1e-9), -99, 20); KN = np.abs(A).sum(0); near = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(KN, 7), 15), 1); x = np.nonzero((M[1:-1] > M[:-2]) & (M[1:-1] >= M[2:]) & (M[1:-1] > .03 * big) & (M[1:-1] > 6 * nn[1:-1]))[0] + 1; x = x[(M[x] > .5 * near[x]) & (x > lo)]
        for v in x:
            r = np.concatenate([M[max(0, v - 26):max(0, v - 7)], M[v + 8:v + 27]])
            if M[v] > 2.8 * np.median(r): left.append((G[k], v * BN, 20 * np.log10(M[v] / big), 20 * np.log10(M[v] / nn[v]), max(M[max(0, v - 5)], M[min(NB - 1, v + 5)]) / M[v]))
    # level: the string alone in the sound of the clip, 40 ms
    N = len(HH); f = np.fft.rfftfreq(N, 1 / R12); lev = np.zeros((6, T)); tot = np.zeros(T); i = np.round(G * R12).astype(int); a_, b_ = np.maximum(0, i - 240), np.minimum(N, i + 240)
    for s in range(6): g = np.where((f > 50) & (f < 5300), C(s, f), 0) * np.where(f < 70, np.clip((f - 50) / 20, 0, 1), 1); y = np.fft.irfft(np.fft.rfft(HH[:, s]) * g, N); cs = np.concatenate([[0], np.cumsum(y ** 2)]); lev[s] = 10 * np.log10((cs[b_] - cs[a_]) / np.maximum(1, b_ - a_) + 1e-14); tot += 10 ** (lev[s] / 10)
    cs = np.concatenate([[0], np.cumsum(m12 ** 2)]); ml = 10 * np.log10((cs[b_] - cs[a_]) / np.maximum(1, b_ - a_) + 1e-14)
    return dict(seen=seen, own=own, level=lev, left=np.array(left).reshape(-1, 5), resid=EE, ex=np.array(ex), miclev=ml, sumlev=10 * np.log10(tot + 1e-14), nn=nn), C, pts
def listing(tones):
    """voices (sure tones) and everything that is known of all tones, for the json; the frames of all tones as one array"""
    Z = [z for s in range(6) for z in tones[s]]; V = [dict(q=z.s, at=round(float(z.on), 4), stop=None if z.stop is None else round(float(z.stop), 4), src=z.src, hz=round(z.med, 2)) for z in Z if z.sure]; V.sort(key=lambda v: v['at'])
    TT = [dict(s=z.s, on=float(z.on), off=float(z.off), stop=None if z.stop is None else float(z.stop), src=z.src, sure=bool(z.sure), med=z.med, lev=float(np.median(z.lev)), ann=[float(x) for x in z.ann] if z.ann else None, n=len(z.t), sd=float(np.median(z.sd)), sig=float(np.std(cents(z.f, z.med)))) for z in Z]
    return V, TT, np.concatenate([np.stack([np.full(len(z.t), i), z.t, z.f, z.sd, z.lev, z.nl], 1) for i, z in enumerate(Z)]) if Z else np.zeros((0, 6))

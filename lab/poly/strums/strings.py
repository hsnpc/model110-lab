"""what every string does, measured in its own channel (12 kHz, six channels, bleed removed by the makers of the set). Used by gs.py.
A tone counts as a string's own where its lines stand clear of the other five channels. The annotation only says where to look."""
import numpy as np
from scipy.fft import rfft
R12 = 12000; OPEN = 440 * 2 ** ((np.array([40, 45, 50, 55, 59, 64]) - 69) / 12)
B0 = np.array([14.5, 10.2, 4.6, 2.64, 6.73, 2.16]) * 1e-5     # stiffness of the open strings (measured by stiffness.py on the clips that may be looked at); grows with the square of the pitch on the same string
cents = lambda a, b: 1200 * np.log2(np.maximum(a, 1e-9) / np.maximum(b, 1e-9))
def stiff(s, f, b0=B0): return b0[s] * (np.maximum(f, 1) / OPEN[s]) ** 2
class Spec:
    """magnitudes (a sine of amplitude 1 gives 1) and momentary frequencies of all channels; frame k is centred on sample k * hop"""
    def __init__(z, H, n=1024, hop=120, nf=4096, fmax=5000):
        w = np.hanning(n + 1)[:n].astype(np.float32); dw = np.gradient(w); z.n, z.hop, z.df = n, hop, R12 / nf; N = int(fmax / z.df) + 2; T = (len(H) + hop - 1) // hop; C = H.shape[1]; z.M = np.zeros((C, T, N), np.float32); z.F = np.zeros((C, T, N), np.float32); fb = np.arange(N) * z.df; z.t = np.arange(T) * hop / R12
        for c in range(C):
            y = np.concatenate([np.zeros(n // 2), H[:, c], np.zeros(n)]).astype(np.float32)
            for a in range(0, T, 400):
                i = np.arange(a, min(T, a + 400)); S = y[i[:, None] * hop + np.arange(n)[None]]; A = rfft(S * w, nf)[:, :N]; D = rfft(S * dw, nf)[:, :N]; P = np.abs(A) ** 2 + 1e-20; z.M[c, i] = np.sqrt(P) * 2 / w.sum(); z.F[c, i] = fb - (D * np.conj(A)).imag / P * R12 / (2 * np.pi)
        z.nz = []; z.oth = []
        for c in range(C):
            q = np.percentile(z.M[c][::3], 20, 0); v = 41; p = np.pad(q, v // 2, 'edge'); z.nz.append(np.median(np.lib.stride_tricks.sliding_window_view(p, v), 1) + 1e-7)
            if C > 1: o = np.max([z.M[j] for j in range(C) if j != c], 0); o[:, 1:-1] = np.maximum(o[:, 1:-1], np.maximum(o[:, 2:], o[:, :-2])); z.oth.append(o)
    def own(z, s, margin=8.): return np.where(z.M[s] > z.oth[s] * 10 ** (margin / 20), z.M[s], 0)
    def comb(z, s, lo=-1.3, hi=20.5, fmax=4500.):
        """reading of every frame without the annotation: best pitch, its strength (mean dB above threshold over the harmonics)"""
        O = z.own(s); T, N = O.shape; P = OPEN[s] * 2 ** (np.arange(lo * 20, hi * 20 + 1) / 240); B = stiff(s, P); K = np.maximum(1, np.minimum(12, (fmax / P).astype(int))); top = O[:, int(60 / z.df):].max(1); thr = np.maximum(z.nz[s] * 4, (top * .012)[:, None]); V = np.where(O > thr, 20 * np.log10(np.maximum(O, 1e-9) / thr), 0).astype(np.float32); V = np.minimum(V, 34)
        V[:, 1:-1] = np.maximum(V[:, 1:-1], np.maximum(V[:, 2:], V[:, :-2])); any_ = V > 0; last = N - 1 - np.argmax(any_[:, ::-1], 1); last[~any_.any(1)] = 0; fh = np.minimum(fmax, last * z.df * 1.03 + 5); S = np.zeros((T, len(P)), np.float32); W_ = np.zeros((T, len(P)), np.float32)
        for k in range(1, 13):
            f = k * P * np.sqrt(1 + B * k * k); w = k ** -.5; use = (k <= K)[None] & (f[None] <= np.maximum(fh[:, None], P[None] * 1.01)); i = np.clip(np.round(f / z.df).astype(int), 0, N - 1); g = np.clip(np.round((k - .5) * P / z.df).astype(int), 0, N - 1); S += np.where(use, w * (V[:, i] - .6 * V[:, g]), 0); W_ += np.where(use, w, 0)
        S /= np.maximum(W_, 1e-6); b = np.argmax(S, 1); return P[b], S[np.arange(T), b], top
    def at(z, s, f, i):
        """largest magnitude within one bin of the frequencies f (frames x lines) in frames i"""
        k = np.clip(np.round(f / z.df).astype(int), 1, z.M.shape[2] - 2); ii = i[:, None]; return np.max([z.M[s][ii, k + d] for d in (-1, 0, 1)], 0)
    def lines(z, s, p, i, K=12, fmax=4800., tol=45.):
        """frames i, pitch p per frame: the line near every harmonic: frequency, amplitude, height (dB) above the other channels and above the noise"""
        M, F = z.M[s], z.F[s]; k = np.arange(1, K + 1); p = np.broadcast_to(np.asarray(p, float), (len(i),)); f = p[:, None] * k * np.sqrt(1 + stiff(s, p)[:, None] * k * k); ok = f < fmax; f = np.minimum(f, fmax); wide = np.maximum(3.2, f * (2 ** (tol / 1200) - 1)); R = int(np.ceil(wide.max() / z.df)); c = np.round(f / z.df).astype(int); d = np.arange(-R, R + 1); q = np.clip(c[..., None] + d, 1, M.shape[1] - 2); ii = i[:, None]
        m = M[ii[..., None], q]; m = np.where(np.abs(q * z.df - f[..., None]) <= wide[..., None] + z.df / 2, m, 0); b = np.argmax(m, -1); pick = np.take_along_axis(q, b[..., None], -1)[..., 0]; a = np.take_along_axis(m, b[..., None], -1)[..., 0]; fr = F[ii, pick]; ok &= (a >= M[ii, pick - 1]) & (a >= M[ii, pick + 1]) & (np.abs(fr - f) <= wide + 1.0) & (a > 0)
        ab = 20 * np.log10(np.maximum(a, 1e-9) / np.maximum(z.oth[s][ii, pick], 1e-9)); an = 20 * np.log10(np.maximum(a, 1e-9) / z.nz[s][pick]); return k, fr, a, ab, an, ok
def fit(s, L, p, floor=-10):
    """one frequency per frame from all lines that stand clear, f_k = f0 k sqrt(1 + B k^2): f0, spread of the lines in cents, lines used, their level"""
    k, fr, a, ab, an, ok = L; B = stiff(s, np.broadcast_to(np.asarray(p, float), (len(fr),)))[:, None]; y = fr / (k * np.sqrt(1 + B * k * k)); snr = 10 ** (np.clip(np.minimum(ab + 14, an - 4), 0, 32) / 20); top = np.where(ok, a, 0).max(1, keepdims=True); w = np.where(ok & (ab > floor) & (an > 12) & (a > top * .01), (np.minimum(k, 6) * snr * np.sqrt(a / np.maximum(top, 1e-9))) ** 2, 0.0)
    for r in range(3):
        W_ = w.sum(1); o = np.argsort(y, 1); cs = np.cumsum(np.take_along_axis(w, o, 1), 1); j = np.argmax(cs >= .5 * W_[:, None], 1); med = np.take_along_axis(y, np.take_along_axis(o, j[:, None], 1), 1); w = np.where(np.abs(cents(y, med)) > (22 if r == 0 else 10) + 2600 / (k * np.maximum(med, 1)), 0, w)
    W_ = w.sum(1); f0 = np.where(W_ > 0, (w * y).sum(1) / np.maximum(W_, 1e-12), 0); c = cents(y, f0[:, None]); sd = np.sqrt((w * np.where(w > 0, c, 0) ** 2).sum(1) / np.maximum(W_, 1e-12)); return f0, sd, (w > 0).sum(1), 10 * np.log10((np.where(w > 0, a, 0) ** 2).sum(1) + 1e-14)
def rms(x, n, hop):
    """rms in windows of n samples centred on k * hop, dB"""
    c = np.cumsum(np.concatenate([[0], x.astype(float) ** 2])); m = np.arange(0, len(x), hop); a = np.maximum(0, m - n // 2); b = np.minimum(len(x), m + n // 2); return 10 * np.log10((c[b] - c[a]) / (b - a) + 1e-14)
def onset(e, a, back=.05, fore=.05):
    """e: level of the upper frequencies in 3 ms windows every ms. The moment near a (s) where it jumps up: (time, jump in dB)"""
    lo = max(16, int((a - back) * 1000)); hi = min(len(e) - 45, int((a + fore) * 1000))
    if hi <= lo: return a, 0.0
    i = np.arange(lo, hi); w = np.lib.stride_tricks.sliding_window_view(e, 12); after = w[i].max(1); before = w[i - 15].mean(1); peak = e[max(0, int((a - .02) * 1000)):int((a + .06) * 1000) + 1].max(); j = after - before - np.abs(i / 1000 - a) / .02 * 3 - np.maximum(0, peak - 14 - after); b = int(np.argmax(j)); k = i[b]; top = after[b]; seg = e[k - 3:k + 12]; q = np.nonzero(seg >= top - 8)[0]; return (k - 3 + int(q[0])) / 1000, float(after[b] - before[b])
class Tone:
    def __init__(z, **k): z.__dict__.update(k)
def steady(f, ok, tol=9.0):
    """frames whose pitch lies on a straight line through the frames around it (so bends pass, noise does not)"""
    n = len(f); out = np.zeros(n, bool); c = cents(f, np.median(f[ok]) if ok.any() else 1.0); i = np.nonzero(ok)[0]
    for q in i:
        j = i[(i >= q - 3) & (i <= q + 3)]
        if len(j) < 3: out[q] = len(i) <= 3; continue
        A = np.stack([np.ones(len(j)), j - q], 1); z = np.linalg.lstsq(A, c[j], rcond=None)[0]; e = np.abs(c[j] - A @ z); out[q] = np.median(e) < tol * .6 and abs(c[q] - z[0]) < tol
    return out
def read(H, note, cont, S=None, L=None):
    """list per string of tones: s, on, off, stop (s or None), src 'note' or 'found', sure, t (frame times), f (Hz per frame), sd (spread of the lines, cents), lev (dB of the lines in the channel), ann (the annotation), nx (next stroke)"""
    S = S or Spec(H); L = L or Spec(H, 2048, 240, 8192); T = len(S.t); end = len(H) / R12; out = [[] for _ in range(6)]; info = dict(onset=[], why={}); loud = max(20 * np.log10(np.percentile(S.M[s].max(1), 97) + 1e-9) for s in range(6)); FL = loud - 58
    for s in range(6):
        x = H[:, s]; hf = np.diff(x, prepend=x[:1]); e = rms(hf, 36, 12); N = [tuple(n) for n in note[s] if n[0] < end - .06]; ons = []
        for a, b, p in N: q, j = onset(e, a); ons.append(q if j > 6 else max(0, a - .012)); info['onset'].append((s, a, ons[-1], j))
        for k in range(1, len(ons)): ons[k] = max(ons[k], ons[k - 1] + .02)
        cp, cs, ctop = L.comb(s); C = cont[s]; tl = L.t; covered = np.zeros(T + 2, bool)
        for n, (a, b, p) in enumerate(N):
            on = ons[n]; nx = ons[n + 1] if n + 1 < len(N) else end; b = min(b, nx); i = np.arange(max(0, int(np.ceil((on + .03) / .01))), min(T, int((nx - .025) / .01)))
            if len(i) < 2: i = np.array([min(T - 1, int(round((on + min(.035, (nx - on) / 2)) / .01)))])
            t = S.t[i]; ann = t <= max(b, on + .06); ann[0] = True
            # where to look: the annotated contour, or a reading of the channel that fits its lines much better
            m = (C[:, 0] >= a + .02) & (C[:, 0] <= b) & (C[:, 1] > 0) if len(C) else np.zeros(0, bool); pc = float(np.median(C[m, 1])) if m.sum() > 3 else p; g = np.full(len(i), pc)
            if m.sum() > 3: c = np.interp(t, C[m, 0], C[m, 1]); g = np.where(np.abs(cents(c, pc)) < 180, c, pc)
            cand = [g]; j = np.nonzero((tl >= on + .05) & (tl <= max(b, on + .1)) & (cs > 8))[0]
            if len(j) >= 2: r = float(np.median(cp[j])); cand += [np.full(len(i), r)] if 25 < abs(cents(r, pc)) < 700 else []
            best = None
            for q, gg in enumerate(cand):
                k_, fr, am, ab, an, ok = S.lines(s, gg[ann], i[ann]); v = np.where(ok & (ab > -12), np.clip(an - 10, 0, 34), 0); mean = np.median((v * k_ ** -.5).sum(1)) - (0 if q == 0 else 12)
                if best is None or mean > best[0]: best = (mean, q)
            g = cand[best[1]].copy(); f0, sd, nl, lv = fit(s, S.lines(s, g[ann], i[ann]), g[ann], -12); good = (nl > 0) & (sd < 8); last = float(np.median(f0[good][:12])) if good.sum() >= 2 else float(np.median(g[ann])); g[:] = np.where(np.abs(cents(g, last)) < 260, g, last)
            if good.any(): g[ann] = np.where(good, f0, g[ann])
            # follow it: every frame looks where the last steady ones were
            F0 = np.zeros(len(i)); SD = np.zeros(len(i)); NL = np.zeros(len(i), int); LV = np.full(len(i), -99.); ONE = np.zeros(len(i), bool); cur = last
            for c0 in range(0, len(i), 12):
                j = np.arange(c0, min(len(i), c0 + 12)); gg = np.where(ann[j], g[j], cur); ln = S.lines(s, gg, i[j]); F0[j], SD[j], NL[j], LV[j] = fit(s, ln, gg, -12); k_, fr, am, ab, an, ok = ln; ONE[j] = (ok & (ab > 14) & (an > 22)).any(1); q = (NL[j] > 0) & (SD[j] < 6)
                if q.sum() >= 3: cur = float(np.median(F0[j][q][-6:]))
            fix = np.where(F0 > 0, F0, cur)[:, None] * np.arange(1, 9); AF = 10 * np.log10((S.at(s, np.minimum(fix, 4800), i) ** 2).sum(1) + 1e-14); clear = ((NL >= 2) | ONE) & (SD < 9) & (AF > FL)
            if clear.any(): clear &= steady(F0, clear)
            # how long: until it falls by 22 dB within a quarter of a second, or cannot be seen for 80 ms
            off = None; stop = None; w = np.nonzero(clear)[0]; early = len(w) > 0 and t[w[0]] - on < .13
            if early:
                lastc = w[0]
                for q in range(w[0], len(i)):
                    ref = AF[max(w[0], q - 25):q + 1].max()
                    if AF[q] < ref - 22: z = np.nonzero(AF[max(w[0], q - 25):q + 1] >= ref - 7)[0][-1] + max(w[0], q - 25); stop = float(t[z] + .01 * (AF[z] - (ref - 7)) / max(.5, AF[z] - AF[min(z + 1, len(i) - 1)])); off = stop + .02; info['why']['stopped'] = info['why'].get('stopped', 0) + 1; break
                    if clear[q]: lastc = q
                    elif q - lastc > 8: off = float(t[lastc] + .02); info['why']['faded'] = info['why'].get('faded', 0) + 1; break
                if off is None: last_seen = t[lastc]; off = nx if nx - last_seen < .09 else float(last_seen + .02); stop = nx if n + 1 < len(N) and off == nx else None; info['why']['next stroke' if stop else 'end'] = info['why'].get('next stroke' if stop else 'end', 0) + 1
                sel = w[t[w] <= (off if stop is None or stop == nx else stop - .025)]; sel = sel if len(sel) else w[:1]; dur = off - on; good = len(sel) >= 3 and dur > .06 and np.median(SD[sel]) < 7
                out[s].append(Tone(s=s, on=on, off=float(off), stop=stop, src='note', sure=bool(good), t=t[sel], f=F0[sel], sd=SD[sel], nl=NL[sel], lev=LV[sel], ann=(a, b, p), nx=nx)); covered[max(0, int(on * 100)):int(off * 100) + 1] = True
            else: info['why']['no clear tone'] = info['why'].get('no clear tone', 0) + 1; out[s].append(Tone(s=s, on=on, off=float(max(min(b, nx), on + .05)), stop=None, src='note', sure=False, t=t[:1], f=np.array([last]), sd=np.array([99.]), nl=np.array([0]), lev=np.array([-99.]), ann=(a, b, p), nx=nx))
        # tones the annotation does not have, or that go on after a stop
        cov = covered[np.minimum(T - 1, np.arange(len(tl)) * 2)]; g = (cs > 7) & ~cov; k = 0; atk = np.array(ons)
        while k < len(tl):
            if not g[k]: k += 1; continue
            q = k + 1
            while q < len(tl) and g[q] and abs(cents(cp[q], np.median(cp[k:q]))) < 60: q += 1
            if q - k >= 4:
                i = np.arange(k, q); p = float(np.median(cp[k:q])); f0, sd, nl, lv = fit(s, L.lines(s, p, i, tol=60), p, 6); u = nl > 0
                if u.sum() >= 4: p = float(np.median(f0[u])); ln = L.lines(s, p, i, tol=30); f0, sd, nl, lv = fit(s, ln, p, 6); u = (nl > 0) & (sd < 7) & (lv > FL)
                if u.sum() >= 4: u &= steady(f0, u, 6)
                if u.sum() >= 4 and np.median(np.abs(cents(f0[u], np.median(f0[u])))) < 8:
                    k_, fr, am, ab, an, ok = ln; two = np.mean((ok & (ab > 6) & (an > 16)).sum(1)[u] >= 2); hi = np.median(np.max(np.where(ok, np.minimum(ab, an), -99), 1)[u]); z = i[u]; long = tl[z[-1]] - tl[z[0]]; out[s].append(Tone(s=s, on=float(tl[z[0]] - .02), off=float(tl[z[-1]] + .02), stop=None, src='found', sure=bool((two > .6 or hi > 24) and u.sum() >= 6 and u.mean() > .6 and long >= .12), t=tl[z], f=f0[u], sd=sd[u], nl=nl[u], lev=lv[u], ann=None, nx=None, two=float(two), hi=float(hi)))
            k = q
        out[s].sort(key=lambda z: z.on)
    return out, info, S, L

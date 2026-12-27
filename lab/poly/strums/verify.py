"""verify.py <folder of the sets> <set ...> : reads the finished files like a scorer would and checks everything that can be checked: sizes, offsets, clock, scale, ranges; prints counts and shares"""
import sys, json, numpy as np
O = sys.argv[1]; np.set_printoptions(suppress=True, linewidth=170)
for name in sys.argv[2:]:
    J = json.load(open(f'{O}/{name}.json')); jobs = [l.split() for l in open(f'{O}/{name}.jobs')]; Z = np.load(f'{O}/{name}.npz'); pcm = np.memmap(f'{O}/{name}.f32', '<f4', 'r'); off = 0; bad = []; T_all = 0; must = cell = may = both = seen1 = shared = 0; lv = []; per = {}; nst = 0; loudest = []; peak = 0; lead = []; poly = []; mustlist = []; bodycol = 0; dn = []
    if [j['id'] for j in J] != [j[0] for j in jobs]: bad.append('order')
    for j, q in zip(J, jobs):
        i = q[0]; o, n = int(q[4]), int(q[5]); hz, le, se, ow, ma = [Z[f'{i}/{k}'] for k in ('hz', 'level', 'seen', 'own', 'may')]; T = int(np.ceil(n / 960)); y = np.array(pcm[o:o + n], float)
        if o != off or len(q) != 9 or q[1:4] != ['0', '1', '48000'] or ' ' in i: bad.append((i, 'job'))
        off += n
        for a, t in ((hz, 'float32'), (le, 'float32'), (se, 'int16'), (ow, 'int16'), (ma, 'float32')):
            if a.shape != (6, T) or str(a.dtype) != t or not np.isfinite(a).all(): bad.append((i, 'array', a.shape, str(a.dtype)))
        if (hz < 0).any() or (hz[hz > 0] < 70).any() or (hz > 1400).any() or (ow > se).any() or (se[hz == 0] > 0).any(): bad.append((i, 'range', float(hz[hz > 0].min()), float(hz.max()), int((ow > se).sum())))
        at = [v['at'] for v in j['voices']]
        if at != sorted(at) or any(not 0 <= v['at'] <= n / 48000 or v['stop'] is not None and v['stop'] < v['at'] - .001 for v in j['voices']): bad.append((i, 'voices'))
        for v in j['voices']:       # every stroke is followed by its tone in its row
            k = int(np.ceil(v['at'] / .02)) + 1
            if k + 1 < T and not (hz[v['q'], k:k + 3] > 0).any(): bad.append((i, 'silent voice', v))
        c = np.cumsum(np.concatenate([[0], y ** 2])); loudest.append(10 * np.log10((c[16384:] - c[:-16384]).max() / 16384)); peak = max(peak, np.abs(y).max()); on = hz > 0; T_all += T; cell += on.sum(); may += ((ma > 0) & ~on).sum(); nst += len(j['voices']); lead.append(j.get('lead', 0)); poly += list(on.sum(0)); bodycol += (Z[f'{i}/body'] > 0).any(0).sum()
        age = np.full((6, T), -1.0); t = np.arange(T) * .02
        for v in j['voices']: k = int(np.ceil(v['at'] / .02)); age[v['q'], k:] = t[k:] - v['at']
        top = np.where(on, le, -200).max(0); near = np.where(on, le > top - 30, False); m = on & (se >= 2) & (ow >= 1) & near & (age > .25); must += m.sum(); seen1 += (on & (se >= 1)).sum(); shared += (on & (se >= 1) & (ow == 0)).sum(); mustlist.append(m.sum() / 50); nw = Z[f'{i}/now']; dn.append(1200 * np.log2(nw[on & (nw > 0)] / hz[on & (nw > 0)]))
        # clock: the sound rises where strokes begin
        e = np.sqrt((c[480:] - c[:-480])[::480] / 480 + 1e-12); L = 20 * np.log10(e); d = L[1:] - L[:-1]; r = [max(d[max(0, int(a * 100) - 3):int(a * 100) + 4], default=0) for a in at if a > .1]; per.setdefault('rise', []).append(np.median(r) if r else 0)
    if off != len(pcm): bad.append('length of the sound')
    p = np.array(poly); dn = np.concatenate(dn); print(f"{name}: clips {len(J)}, {off/48000:.1f} s, strokes {nst}, faults {bad[:6]} ({len(bad)})\n  loudest 0.34 s {min(loudest):.2f} .. {max(loudest):.2f} dB, highest peak {peak:.2f}, quiet lead in {sum(x > 0 for x in lead)} clips, median rise at a stroke {np.median(per['rise']):.1f} dB\n  strings at once: " + ' '.join('%d: %.0f%%' % (x, 100 * np.mean(p == x)) for x in range(7)) + f"\n  string time {cell*.02:.0f} s, seen {100*seen1/cell:.0f}%, seen but every line shared {100*shared/cell:.0f}%, must be heard {must*.02:.0f} s ({100*must/cell:.0f}%), 'may' beside it {may*.02:.0f} s, body resonance stands out {100*bodycol/T_all:.0f}% of the time\n  pitch at the moment against pitch over the look: beyond 3 / 5 / 10 cents {100*np.mean(abs(dn)>3):.0f} / {100*np.mean(abs(dn)>5):.0f} / {100*np.mean(abs(dn)>10):.0f}%")

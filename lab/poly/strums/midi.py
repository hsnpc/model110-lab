"""small reader of standard midi files: read(path) -> list of tracks, each a list of (seconds, kind, channel, data...)"""
import struct
def varlen(b, p):
    v = 0
    while True:
        c = b[p]; p += 1; v = v << 7 | c & 127
        if not c & 128: return v, p
def read(path):
    b = open(path, 'rb').read(); assert b[:4] == b'MThd'; n, = struct.unpack('>I', b[4:8]); fmt, nt, div = struct.unpack('>HHH', b[8:14]); p = 8 + n; raw = []; tempi = []
    for tr in range(nt):
        if b[p:p + 4] != b'MTrk': break
        n, = struct.unpack('>I', b[p + 4:p + 8]); q = p + 8; end = q + n; p = end; t = 0; run = None; E = []
        while q < end:
            d, q = varlen(b, q); t += d; c = b[q]
            if c == 0xff:
                k = b[q + 1]; l, q = varlen(b, q + 2); x = b[q:q + l]; q += l
                if k == 0x51: tempi.append((t, int.from_bytes(x, 'big')))
                E.append((t, 'meta', k, x)); continue
            if c in (0xf0, 0xf7): l, q = varlen(b, q + 1); q += l; continue
            if c & 0x80: run = c; q += 1
            k = run >> 4; ch = run & 15
            if k in (0xc, 0xd): E.append((t, {0xc: 'prog', 0xd: 'press'}[k], ch, b[q])); q += 1
            else: E.append((t, {8: 'off', 9: 'on', 10: 'poly', 11: 'cc', 14: 'bend'}[k], ch, b[q], b[q + 1])); q += 2
        raw.append(E)
    tempi = sorted(tempi) or [(0, 500000)]
    if tempi[0][0] > 0: tempi.insert(0, (0, 500000))
    def sec(t):
        s = 0
        for i, (a, u) in enumerate(tempi):
            z = tempi[i + 1][0] if i + 1 < len(tempi) else t
            if t <= a: break
            s += (min(t, z) - a) * u / 1e6 / div
        return s
    return [[(sec(e[0]),) + e[1:] for e in E] for E in raw], fmt, div, tempi
def notes(path):
    """list of (track, channel, pitch, velocity, on, off)"""
    T, *_ = read(path); out = []
    for i, E in enumerate(T):
        open_ = {}
        for e in E:
            if e[1] == 'on' and e[4] > 0: open_.setdefault((e[2], e[3]), []).append((e[0], e[4]))
            elif e[1] == 'off' or e[1] == 'on':
                if open_.get((e[2], e[3])): a, v = open_[e[2], e[3]].pop(0); out.append((i, e[2], e[3], v, a, e[0]))
    return sorted(out, key=lambda x: x[4])
if __name__ == '__main__':
    import sys
    for f in sys.argv[1:]:
        T, fmt, div, tempi = read(f); N = notes(f); print(f, 'fmt', fmt, 'div', div, 'tempi', tempi[:3], 'tracks', len(T), 'notes', len(N))
        for i, E in enumerate(T): print('  track', i, [e for e in E if e[1] in ('meta', 'prog', 'cc')][:4], len([e for e in E if e[1] == 'on']), 'bends', len([e for e in E if e[1] == 'bend']))
        for x in N[:26]: print('   tr%d ch%d p%d v%d %.3f-%.3f' % x)

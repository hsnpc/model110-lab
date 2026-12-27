"""fetch_part.py list <file.zip> | get <file.zip> <out folder> <list of members>: reads single members of a big zip on Zenodo (record 3371780, GuitarSet, CC BY 4.0) with range requests, so that only what is needed is downloaded.
Run with python -I. Every member is checked against its CRC."""
import sys, struct, zlib, urllib.request, os, time, pathlib
import os as _o; BASE = 'https://zenodo.org/api/records/' + _o.environ.get('RECORD', '3371780') + '/files/%s/content'
def rng(url, a, b, tries=6):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}', 'User-Agent': 'python-urllib'})
            with urllib.request.urlopen(r, timeout=120) as u: d = u.read(); total = int(u.headers['Content-Range'].split('/')[1])
            return d, total
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(5 * (i + 1))
def directory(url):
    _, n = rng(url, 0, 0); tail, _ = rng(url, max(0, n - 70000), n - 1); at = tail.rfind(b'PK\x05\x06'); size, off = struct.unpack('<II', tail[at + 12:at + 20])
    if off == 0xffffffff or size == 0xffffffff:
        z = tail.rfind(b'PK\x06\x06'); size, off = struct.unpack('<QQ', tail[z + 40:z + 56])
    d, _ = rng(url, off, off + size - 1); out = []; p = 0
    while d[p:p + 4] == b'PK\x01\x02':
        meth, = struct.unpack('<H', d[p + 10:p + 12]); crc, cs, us, nl, xl, cl = struct.unpack('<IIIHHH', d[p + 16:p + 34]); lo, = struct.unpack('<I', d[p + 42:p + 46]); name = d[p + 46:p + 46 + nl].decode('utf-8', 'replace'); x = d[p + 46 + nl:p + 46 + nl + xl]; q = 0
        while q + 4 <= len(x):
            t, l = struct.unpack('<HH', x[q:q + 4])
            if t == 1:
                v = struct.unpack('<%dQ' % (l // 8), x[q + 4:q + 4 + l // 8 * 8]); v = list(v)
                if us == 0xffffffff: us = v.pop(0)
                if cs == 0xffffffff: cs = v.pop(0)
                if lo == 0xffffffff: lo = v.pop(0)
            q += 4 + l
        out.append((name, meth, crc, cs, us, lo)); p += 46 + nl + xl + cl
    return out
if __name__ == '__main__':
    url = BASE % sys.argv[2]; D = directory(url)
    if sys.argv[1] == 'list':
        for n, m, c, cs, us, lo in D: print(n, cs, us)
    else:
        out = pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True); want = set(open(sys.argv[4]).read().split()); got = 0
        for n, m, c, cs, us, lo in D:
            base = os.path.basename(n)
            if base not in want or n.startswith('__MACOSX'): continue
            to = out / base
            if to.exists() and to.stat().st_size == us: continue
            d, _ = rng(url, lo, lo + 30 + 400 + len(n) + cs); nl, xl = struct.unpack('<HH', d[26:30]); raw = d[30 + nl + xl:30 + nl + xl + cs]; body = zlib.decompress(raw, -15) if m == 8 else raw
            assert len(body) == us and zlib.crc32(body) & 0xffffffff == c, n
            to.write_bytes(body); got += len(d); time.sleep(1.1)
        print('downloaded', round(got / 1e6, 1), 'MB')

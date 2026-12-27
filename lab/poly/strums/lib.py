"""common tools: sound in, pictures out, spectra"""
import os, sys, zlib, struct, json, numpy as np
from math import gcd
SR = 48000; HOP = 960; W = 16384; NF = 32768; BN = SR / NF
def load(path):
    """samples x channels at 48 kHz, float64"""
    import soundfile as sf; from scipy.signal import resample_poly, firwin
    x, r = sf.read(path, dtype='float64', always_2d=True)
    if r != SR:
        g = gcd(r, SR); u, d = SR // g, r // g; m = max(u, d); h = firwin(2 * 32 * m + 1, 0.94 / m, window=('kaiser', 9.0)) ; x = resample_poly(x, u, d, axis=0, window=h)
    return x
def db(x, floor=1e-12): return 20 * np.log10(np.maximum(np.abs(x), floor))
def png(path, rgb):
    """rgb: h x w x 3 uint8"""
    h, w, _ = rgb.shape; raw = b''.join(b'\0' + rgb[y].tobytes() for y in range(h)); c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw, 6)) + c(b'IEND', b''))
FONT = {'0':'757','1':'262','2':'717'}
G5 = {  # 3x5 digits and a few signs
'0':'111101101101111','1':'010110010010111','2':'111001111100111','3':'111001111001111','4':'101101111001001','5':'111100111001111','6':'111100111101111','7':'111001010010010','8':'111101111101111','9':'111101111001111','.':'000000000000010','-':'000000111000000',' ':'000000000000000','k':'100101110101101','s':'011100010001110','E':'111100110100111','A':'010101111101101','D':'110101101101110','G':'011100101101011','B':'110101110101110','e':'000111111100111',':':'000010000010000','M':'101111111101101','R':'110101110101101','n':'000110101101101','o':'000111101101111','w':'000101101111010','x':'000101010101000'}
def text(im, x, y, s, col, z=2):
    for ch in str(s):
        g = G5.get(ch, G5[' '])
        for i, b in enumerate(g):
            if b == '1': r, c = divmod(i, 3); im[max(0, y + r * z):y + r * z + z, max(0, x + c * z):x + c * z + z] = col
        x += 4 * z
def line(im, x0, y0, x1, y1, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1)); xs = np.round(np.linspace(x0, x1, n + 1)).astype(int); ys = np.round(np.linspace(y0, y1, n + 1)).astype(int); ok = (xs >= 0) & (ys >= 0) & (xs < im.shape[1]) & (ys < im.shape[0]); im[ys[ok], xs[ok]] = col
COL = [(220, 40, 40), (230, 140, 0), (0, 150, 60), (0, 140, 200), (90, 60, 220), (200, 40, 180), (120, 120, 120)]

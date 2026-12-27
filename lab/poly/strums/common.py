"""Reader of the sets and of their sources, and the few measuring tools of the check."""
import os, sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR=48000; HOP=960; W=16384; P2=os.environ['STRUMS_OUT']; SRC=os.environ['STRUMS_SRC']      # set by build.py
cents=lambda a,b:1200*np.log2(np.asarray(a,float)/np.asarray(b,float))
def dB(x): return 20*np.log10(np.maximum(np.abs(x),1e-12))
class Set:
    def __init__(s,name):
        s.name=name; s.J=json.load(open(f'{P2}/{name}.json')); s.Z=np.load(f'{P2}/{name}.npz'); s.jobs=[l.split() for l in open(f'{P2}/{name}.jobs')]; s.pcm=np.memmap(f'{P2}/{name}.f32',dtype='<f4',mode='r'); s.ids=[j['id'] for j in s.J]; s._c={}
    def sound(s,c): o,n=int(s.jobs[c][4]),int(s.jobs[c][5]); return np.array(s.pcm[o:o+n],float)
    def arr(s,c,k): i=f'{s.ids[c]}/{k}'; return s.Z[i] if i in s.Z.files else None
    def all(s,c): return {k:s.arr(c,k) for k in ('hz','now','level','seen','own','may','body')}
def source(name,i):
    """paths of the microphone file and of the string channels of a clip"""
    if i.startswith('gs'): b=i[2:]; b=b.replace('Cs','C#').replace('Fs','F#') if os.path.exists(f'{SRC}/guitarset/mic/'+b.replace('Cs','C#').replace('Fs','F#')+'_comp_mic.wav') else b; return f'{SRC}/guitarset/mic/{b}_comp_mic.wav',f'{SRC}/guitarset/hex/{b}_comp_hex_cln.wav',f'{SRC}/guitarset/jams/{b}_comp.jams'
    p,b=i[4:6],i[7:]; return f'{SRC}/guitartechs/{p}/exo_{b}.mp3',None,f'{SRC}/guitartechs/{p}/midi_{b}.mid'
def read(p,sec=None):
    x,r=sf.read(p,dtype='float64',always_2d=True,frames=int(sec*sf.info(p).samplerate) if sec else -1)
    return x,r
def to48(x,r): return x if r==SR else resample_poly(x,160,147,axis=0)
def peaks(mag_db,lo,hi,floor_db):
    """local maxima of a spectrum in dB between bins lo and hi above floor_db: positions (parabola) and heights"""
    m=mag_db; k=np.arange(max(1,lo),min(len(m)-1,hi)); k=k[(m[k]>m[k-1])&(m[k]>=m[k+1])&(m[k]>floor_db)]; a,b,c=m[k-1],m[k],m[k+1]; d=.5*(a-c)/(a-2*b+c); return k+d,b-.25*(a-c)*d

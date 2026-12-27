"""Repair of one plain error: tones marked 'found' whose own string channel contradicts the pitch in the row (an octave low, or a higher harmonic of the tone that really sounds).   repair_found.py <set> [-v] [-write]
Every 'found' voice: its stretch in the row (hz within 60 cents of its first pitch), a look every 0.04 s from 0.12 s after its start; the look begins no earlier than the tone; per look a verdict from the lines of the string's channel, as in j_found.py. Contradicted in more than half of the looks, at least two: the stretch leaves the rows
(hz, now, seen, own = 0, level as in silent cells), its pitch goes into may in the same row, the pitch the lines do give goes into may in a free row, and the voice leaves the json. Strokes listed before the recording begins (at < lead) are set to its beginning. Nothing else is touched. pack.py makes the files anew without the repair."""
import sys,os,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from b_look import floor,R,w,NF,bn,win,OPEN
import collections
HERE=os.path.dirname(os.path.abspath(__file__)); name=sys.argv[1]; S=Set(name); CB=np.array([13.5,9.5,5.1,2.9,6.65,2.26])*1e-5; O=np.array(OPEN); new={k:S.Z[k] for k in S.Z.files}; J=S.J; tot=collections.Counter(); log=[]
def look(X,e,q,s0):
    n=int(min(w,max(.12*R,e-s0))); h_=np.hanning(n); Q=np.stack([dB(np.abs(np.fft.rfft(X[e-n:e,z]*h_,NF))*2/h_.sum()) for z in range(6)]); F=floor(Q[q][None],int(45/bn))[0]; p,h=peaks(Q[q],int(60/bn),int(5000/bn),-130); b=np.clip(np.rint(p).astype(int),1,len(F)-2); oth=np.delete(Q,q,0).max(0); u=(h-F[b]>12)&(h>h.max()-40 if len(h) else h>0)&(h-np.maximum(oth[b-1],np.maximum(oth[b],oth[b+1]))>-12); return p[u]*bn,h[u],w/n
def verdict(f,h,wide,hz,q):
    """what the lines say about the pitch hz: ('right',..), ('octave low', true pitch), ('harmonic of a deeper tone', true pitch), ('unclear', 0)"""
    if not len(f): return 'unclear',0
    on=lambda F:np.abs(f-F).min()<F*.0081+.8*wide; B=CB[q]*(hz/O[q])**2; have=[m for m in range(1,13) if hz*m<4900 and on(hz*m*np.sqrt(1+B*m*m))]; odd=[m for m in have if m%2]
    best=(0,1)
    for d in (2,3,4,5):
        g=hz/d
        if g<72 or g<O[q]*.93: continue
        b=CB[q]*(g/O[q])**2; own=[n for n in range(1,5*d) if n%d and on(g*n*np.sqrt(1+b*n*n))]; low=sum(n<d for n in own)
        if len(own)>=3 and low>=1 and len(own)>best[0]: best=(len(own),d)
    if best[0]>=3:
        g=hz/best[1]; b=CB[q]*(g/O[q])**2; v=[f[np.argmin(np.abs(f-g*n*np.sqrt(1+b*n*n)))]/(n*np.sqrt(1+b*n*n)) for n in range(1,9) if on(g*n*np.sqrt(1+b*n*n))]; return 'harmonic of a deeper tone',float(np.median(v))
    if len(have)>=2 and not odd: g=2*hz; b=CB[q]*(g/O[q])**2; v=[f[np.argmin(np.abs(f-g*n*np.sqrt(1+b*n*n)))]/(n*np.sqrt(1+b*n*n)) for n in range(1,7) if on(g*n*np.sqrt(1+b*n*n))]; return 'octave low',float(np.median(v)) if v else g
    return ('right',hz) if 1 in have or len(odd)>=2 else ('unclear',0)
for c,j in enumerate(J):
    V=[v for v in j['voices'] if v['src']=='found']
    if not V: continue
    i=S.ids[c]; A={k:new[f'{i}/{k}'].copy() for k in ('hz','now','level','seen','own','may')}; H=A['hz']; T=H.shape[1]; sil=A['level'][H==0]; sil=float(np.median(sil)) if len(sil) else -200.; x,r=read(source(name,j['id'])[1],32.5); X=resample_poly(x,1,4,axis=0)*10**(j['gain']/20); n1=int((j['lead']+.003)*R); X=np.concatenate([np.zeros((n1,6)),X,np.zeros((R,6))]); gone=[]
    for v in V:
        q=v['q']; a=int(np.ceil(v['at']/.02)); a+=next((d for d in range(0,6) if a+d<T and H[q,a+d]>0),0)
        if a>=T or H[q,a]<=0: tot['no stretch']+=1; continue
        nxt=min([int(z['at']/.02) for z in j['voices'] if z['q']==q and z['at']>v['at']+.001],default=T); b=a
        while b<min(T,nxt+1) and H[q,b]>0 and abs(cents(H[q,b],H[q,a]))<60: b+=1
        k0=[k for k in range(a+6,b,2)] or [b-1]; s0=int(v['at']*R); got=[verdict(*look(X,int(round((k*HOP+960)/SR*R)),q,s0),float(H[q,k]),q) for k in k0]; cnt=collections.Counter(g[0] for g in got); bad=cnt['octave low']+cnt['harmonic of a deeper tone']; must=int(((A['seen'][q,a:b]>=2)&(A['own'][q,a:b]>=1)).sum()); tot['stretches']+=1; tot['cells']+=b-a
        wrong=bad>len(got)/2 and bad>=2
        if wrong: true=float(np.median([g[1] for g in got if g[0] in('octave low','harmonic of a deeper tone')])); tot['wrong']+=1; tot['wrong cells']+=b-a; tot['wrong cells with seen 2 own 1']+=must; tot['wrong '+cnt.most_common(1)[0][0]]+=1; log.append((i,round(a*.02,2),round(b*.02,2),q,round(float(np.median(H[q,a:b])),1),round(true,1),dict(cnt),must))
        if wrong and '-write' in sys.argv:
            p=H[q,a:b].copy(); H[q,a:b]=0; A['now'][q,a:b]=0; A['seen'][q,a:b]=0; A['own'][q,a:b]=0; A['level'][q,a:b]=sil; m=A['may']; m[q,a:b]=np.where(m[q,a:b]>0,m[q,a:b],p); gone.append(v)
            for k in range(a,b):
                near=[z for z in range(6) if (H[z,k]>0 and abs(cents(H[z,k],true))<45) or (m[z,k]>0 and abs(cents(m[z,k],true))<45)]
                free=[z for z in range(6) if m[z,k]==0]; 
                if not near and free: m[free[0],k]=true; tot['true pitch into may, cells']+=1
                elif not near: tot['no room for the true pitch, cells']+=1
    if gone:
        for k,z in A.items(): new[f'{i}/{k}']=z
        j['voices']=[v for v in j['voices'] if v not in gone]
early=[(S.ids[c],v['q'],v['at']) for c,j in enumerate(J) for v in j['voices'] if v['at']<j['lead']]; tot['strokes before the recording begins']=len(early)
if '-write' in sys.argv:
    for j in J:
        for v in j['voices']: v['at']=max(v['at'],j['lead'])
print(name,dict(tot)); print('   earliest stroke before the lead ends, ms:',[round(1000*(a-1),1) for _,_,a in early] if name=='gsdev' else (round(1000*(min(a for *_,a in early)-1),1) if early else None))
if '-v' in sys.argv:
    for l in log: print('   ',l)
if '-write' in sys.argv and tot['wrong']:
    os.makedirs(f'{HERE}/before',exist_ok=True)
    S.Z.close(); np.savez_compressed(f'{P2}/{name}.new.npz',**new); json.dump(J,open(f'{P2}/{name}.new.json','w'))
    for e in ('npz','json'): os.replace(f'{P2}/{name}.new.{e}',f'{P2}/{name}.{e}')
    print('  written')

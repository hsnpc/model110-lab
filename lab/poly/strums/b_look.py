"""My own reading, every 0.1 s of every clip, of (1) the six string channels of GuitarSet and (2) the microphone. The truth is not opened here.   b_look.py <set> <part> <parts>
String channels, 11025 Hz, the look of a listener (0.3413 s, Hann, ends 20 ms after the moment): lines = local maxima 14 dB above the local floor; lines another channel has 12 dB stronger are bleed and leave;
pitch = the candidate (5 cents apart) that explains most of the lines with fewest holes; then f and B from a robust straight line of (f_k/k)^2 over k^2.
out: tmp/look_<set>_<c>.npz   pf,pb,pl,pn,pe,pq (6 x K), tail level pt, mic lines mf,mh,mp (K x 48)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
HERE=os.path.dirname(os.path.abspath(__file__)); R=11025; w=int(round(W/SR*R)); NF=16384; bn=R/NF; win=np.hanning(w); OPEN=[82.41,110.,146.83,196.,246.94,329.63]
def floor(M,hw):            # running median, on every 8th bin
    k=np.arange(0,M.shape[-1],8); P=np.pad(M,[(0,0)]*(M.ndim-1)+[(hw,hw)],mode='edge'); v=np.lib.stride_tricks.sliding_window_view(P,2*hw+1,axis=-1)[...,k,::4]; m=np.median(v,axis=-1); return np.stack([np.interp(np.arange(M.shape[-1]),k,r) for r in m.reshape(-1,m.shape[-1])]).reshape(M.shape)
def lines(M,F,q,above,lo,hi):
    p,h=peaks(M,int(lo/bn),int(hi/bn),-300); f=F[np.rint(p).astype(int)]; ok=h-f>above; return p[ok]*bn,h[ok],(h-f)[ok]
def fit(fr,a,s,cand):
    """best candidate, then the straight line"""
    if len(fr)<2: return None
    B0=CB[s]*(cand/OPEN[s])**2; n=np.maximum(1,np.rint(fr[None]/cand[:,None])); n=np.maximum(1,np.rint(fr[None]/(cand[:,None]*np.sqrt(1+B0[:,None]*n**2)))); pred=cand[:,None]*n*np.sqrt(1+B0[:,None]*n**2); d=np.abs(1200*np.log2(fr[None]/pred)); tol=9+900/fr[None]*.9; hit=(d<tol)&(n<=16); ex=(hit*a).sum(1)/a.sum()
    top=np.where(hit,n,0).max(1); top=np.minimum(top,8); have=np.stack([(hit&(n==k)).any(1) for k in range(1,9)],1); hole=np.array([(~have[i,:int(t)]).sum() for i,t in enumerate(top)]); sc=ex-.09*hole-.0006*(d*hit).sum(1)/np.maximum(1,hit.sum(1))
    i=int(np.argmax(sc)); f0=cand[i]; k=n[i]; u=hit[i]
    # one line per harmonic, the strongest
    K=[];F_=[];A=[]
    for kk in sorted(set(k[u])): z=np.nonzero(u&(k==kk))[0]; j=z[np.argmax(a[z])]; K.append(kk);F_.append(fr[j]);A.append(a[j])
    K=np.array(K,float);F_=np.array(F_);A=np.array(A); y=(F_/K)**2; wt=np.minimum(A,30)*K/ (y); B=CB[s]*(f0/OPEN[s])**2; free=len(K)>=5 and K.max()>=6
    ww=wt.copy()
    for _ in range(6):
        if free: X=np.stack([np.ones_like(K),K**2],1); c,_1,_2,_3=np.linalg.lstsq(X*ww[:,None],y*ww,rcond=None); g=np.sqrt(max(c[0],1)); b=c[1]/max(c[0],1); 
        if not free or not -2e-5<b<9e-4: b=B; g=np.sqrt((ww**2*y*(1+b*K**2)).sum()/(ww**2*(1+b*K**2)**2).sum())
        r=1200*np.log2(F_/(g*K*np.sqrt(1+b*K**2))); ww=wt/(1+(r/4)**2)
    return g,b if free else np.nan,len(K),float(np.sqrt((ww*r**2).sum()/ww.sum())),float(ex[i]),K,F_,int(hole[i])
CB=np.array([14.,10.,5.,3.,7.,3.])*1e-5       # rough stiffness of the open strings: only to number the lines
if __name__=='__main__':
    S=Set(sys.argv[1]); a,b=int(sys.argv[2]),int(sys.argv[3]); os.makedirs(HERE+'/tmp',exist_ok=True)
    for c in range(a,len(S.J),b):
        j=S.J[c]; mic,hexa,_=source(S.name,j['id']); y=S.sound(c); T=int(np.ceil(len(y)/HOP)); ks=np.arange(5,T,5); y11=resample_poly(y,147,640); D={}
        e=np.minimum(len(y11),np.rint((ks*HOP+960)/SR*R).astype(int)); look=lambda x,ln,wn,nf:np.fft.rfft(np.stack([np.concatenate([np.zeros(max(0,ln-q)),x[max(0,q-ln):q]]) for q in e])*wn,nf)
        # microphone: finer picture from the 48 kHz sound is not needed, 11 kHz holds everything below 5.2 kHz
        M=np.concatenate([dB(np.abs(np.fft.rfft(np.stack([np.concatenate([np.zeros(max(0,w-q)),y11[max(0,q-w):q]]) for q in e[i:i+64]])*win,NF))*2/win.sum()) for i in range(0,len(e),64)])
        F=floor(M,int(60/bn)); mf=np.zeros((len(ks),48),np.float32);mh=np.full((len(ks),48),-300,np.float32);mp=mh.copy()
        for q in range(len(ks)): f,h,p=lines(M[q],F[q],0,8,60,5000); o=np.argsort(-h)[:48]; mf[q,:len(o)],mh[q,:len(o)],mp[q,:len(o)]=f[o],h[o],p[o]
        D.update(ks=ks,mf=mf,mh=mh,mp=mp)
        if hexa:
            x,r=read(hexa,32.5); n1=int(round(j['lead']*R)); g=10**(j['gain']/20); X=resample_poly(x,1,4,axis=0)*g; X=np.concatenate([np.zeros((n1,6)),X])[:len(y11)]; X=np.concatenate([X,np.zeros((max(0,len(y11)-len(X)),6))])
            d=int(.003*R)     # the microphone hears a few ms later
            Q=np.stack([np.concatenate([dB(np.abs(np.fft.rfft(np.stack([np.concatenate([np.zeros(max(0,w-q)),X[max(0,q-w):q,s]]) for q in e[i:i+64]-d])*win,NF))*2/win.sum()) for i in range(0,len(e),64)]) for s in range(6)])  # 6 x K x bins
            wt=941; wh=np.hanning(wt); Qt=np.stack([np.concatenate([dB(np.abs(np.fft.rfft(np.stack([np.concatenate([np.zeros(max(0,wt-q)),X[max(0,q-wt):q,s]]) for q in e[i:i+64]-d])*wh,4096))*2/wh.sum()) for i in range(0,len(e),64)]) for s in range(6)])
            o=dict(pf=0,pb=np.nan,pl=-300,pn=0,pe=99,pq=0,pt=-300,ph=0,pz=0); o={k:np.full((6,len(ks)),v,np.float32) for k,v in o.items()}
            FL=np.stack([floor(Q[s],int(45/bn)) for s in range(6)])
            for s in range(6):
                cand=OPEN[s]*2**(np.arange(-300,2100,5)/1200); oth=np.max(np.delete(Q,s,0),0); oth=np.maximum(oth,np.maximum(np.roll(oth,1,1),np.roll(oth,-1,1)))
                for q in range(len(ks)):
                    f,h,p=lines(Q[s,q],FL[s,q],0,14,65,5000)
                    if not len(f): continue
                    k=h>h.max()-50; f,h,p=f[k],h[k],p[k]; bl=h-oth[q,np.clip(np.rint(f/bn).astype(int),0,Q.shape[2]-1)]; k=bl>-12; f,h,p,bl=f[k],h[k],p[k],bl[k]
                    if len(f)<2: continue
                    top=np.argsort(-h)[:24]; f,h,p,bl=f[top],h[top],p[top],bl[top]; z=fit(f,np.minimum(p,45)-8,s,cand)
                    if z is None: continue
                    g,b,n,er,ex,K,Fk,hole=z; idx=[int(np.argmin(np.abs(f-v))) for v in Fk]; o['pf'][s,q],o['pb'][s,q],o['pn'][s,q],o['pe'][s,q],o['pq'][s,q],o['ph'][s,q]=g,b,n,er,ex,hole; o['pl'][s,q]=10*np.log10((10**(h[idx]/10)).sum()); o['pz'][s,q]=np.median(bl[idx]); o['pt'][s,q]=10*np.log10(sum(10**(Qt[s,q,max(0,int(v/R*4096)-1):int(v/R*4096)+3].max()/10) for v in Fk))
            D.update(o)
        np.savez(f'{HERE}/tmp/look_{S.name}_{c}.npz',**D); print(S.name,c,len(ks),flush=True)

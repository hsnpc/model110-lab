"""What was shown against everything that sounds.

missed   % of the time of tones that must be heard (at least two clear lines, one of its own, not more than 30 dB below the loudest, older than
         0.25 s) in which nothing is shown within 45 cents of them
false    time of shown tones that are nowhere within 45 cents in the last 0.35 s, for 100 of the time of tones that can be seen; a second shown tone at one
         true tone is false too
cost     missed + false: the owner holds both equally bad
off      % of the time of rightly shown tones more than 10 cents beside the truth (while a string is turned: beside every pitch of the last quarter second)
first    ms from the last stroke of a string to the first shown tone within 15 cents of it, median
cannot   how often tones are shown that sound alone cannot tell (every line lies on a harmonic of another): neither missed nor false"""
import collections, json
import numpy as np

SR=48000; NEAR=45.0; ONE=40.0; lg=lambda x:1200*np.log2(x)
WORSE = dict(missed=1, false=1, cost=1, off=1, first=1, late=1, cannot=-1, room=1)
def read(p):
    """what an engine showed: {clip: (seconds heard, seconds of the centre, tones)}"""
    D={}
    for l in open(p):
        a=l.split()
        if len(a)<2: continue
        ti=[];tc=[];S=[]
        for z in a[1:]:
            h,_,b=z.partition(':'); x,_,y=h.partition('@'); ti.append(int(x)); tc.append(int(y)); S.append([] if b in ('-','') else [(float(q.split('~')[0]),float(q.split('~')[1]),q.endswith('~')) for q in b.split('/')])
        D[a[0]]=(np.array(ti)/SR,np.array(tc)/SR,S)
    return D


def truth(home, s):
    Z = np.load(home / f'{s}.npz')
    return json.load(open(home / f'{s}.json')), {k: Z[k] for k in Z.files}


def sounding(j, H, target, k):
    """A preset may say that a string sounds without saying how high. It is taken at the true pitch of that string, if it has or had one a moment ago."""
    q = int(np.argmin(np.abs(np.log(np.array(j['targets']) / target))))
    rows = [r for r, g in enumerate(j['group']) if g == j['group'][q]]
    for back in range(18):
        if (v := float(H[rows, max(0, k - back)].max())) > 0:
            return v
    return target


def clip(j,Z,d,detail=None):
    """seconds of everything for one clip"""
    ti,tc,S=d; i=j['id']; H=Z[i+'/hz']; L=np.where(H>0,Z[i+'/level'],-140.); s=Z[i+'/seen']; o=Z[i+'/own']; M=Z[i+'/may'] if i+'/may' in Z else None; m,T=H.shape; r=collections.Counter(); BO=Z[i+'/body'] if i+'/body' in Z else None; hum=j.get('hum') or []; dt=float(np.median(np.diff(ti))); K=np.clip(np.rint(ti/.02).astype(int),0,T-1); C=np.clip(np.rint(tc/.02).astype(int),0,T-1); lH=np.where(H>0,lg(np.maximum(H,1e-6)),-1e9); N=Z[i+'/now'] if i+'/now' in Z else H; lN=np.where(N>0,lg(np.maximum(N,1e-6)),-1e9); loud=L.max(0); err=[]; firsts=[]; turn=j['kind'] in ('turn','session','real')
    since=np.full((m,len(ti)),99.)
    for v in j['voices']:
        if v['q']<m: w=ti>=v['at']; since[v['q'],w]=ti[w]-v['at']
    if j['kind']=='room': w=ti>.7; r['room']=w.sum()*dt; r['roomlit']=sum(bool(S[n]) for n in np.nonzero(w)[0])*dt; r['roomtones']=sum(len(S[n]) for n in np.nonzero(w)[0])*dt; return r,err,firsts
    before={}
    for n in range(len(ti)):
        k=K[n]; b=max(0,k-5); q=np.nonzero(H[:,k]>0)[0]; q=q[np.argsort(lH[q,k])]; G=[]
        for x in q:
            if G and lH[x,k]-lH[G[-1][-1],k]<=ONE: G[-1].append(x)
            else: G.append([x])
        heard=[z if z[0]>0 else (sounding(j,H,-z[0],k),z[1],None) for z in S[n]]; h=np.array([lg(z[0]) for z in heard]); used=[None]*len(heard); lo=[min(lH[x,k] for x in g) for g in G]; hi=[max(lH[x,k] for x in g) for g in G]; places=[]
        for g in G:         # how many tones 25 cents or more apart this one true tone consists of (detuned strings)
            z=-1e9; c=0
            for x in g:
                if lH[x,k]-z>=25: c+=1; z=lH[x,k]
            places.append(c)
        # the nearest true tone of now
        for a in sorted(range(len(heard)),key=lambda a:min([max(l-h[a],h[a]-u,0) for l,u in zip(lo,hi)] or [1e9])):
            if G:
                dist=[max(l-h[a],h[a]-u,0) for l,u in zip(lo,hi)]; g=int(np.argmin(dist))
                if dist[g]<=NEAR: used[a]=g if used.count(g)<places[g] else 'double'
        for a in range(len(heard)):
            if used[a] is None:         # what stopped a moment ago may still be shown; what cannot be vouched for is neither
                kb=range(max(0,k-17),k+1); past=lH[:,kb.start:k+1]; near=np.abs(past-h[a]).min() if m else 1e9
                if near<=NEAR: used[a]='tail'
                elif M is not None and (np.abs(np.where(M[:,kb.start:k+1]>0,lg(np.maximum(M[:,kb.start:k+1],1e-6)),-1e9)-h[a]).min()<=NEAR): used[a]='may'
                elif ti[n]<=.35: used[a]='early'
        is_={}
        for g,x in enumerate(G):
            seen=min(s[x,k].max(),s[x,b].max()); own=min(o[x,k].max(),o[x,b].max()); lv=min((L[x,k]).max()-loud[k],(L[x,b]).max()-loud[b]); sc=since[x,n].min(); clear=seen>=2 and lv>=-30
            if clear: r['seen']+=dt
            if not clear or not .25<sc<90: continue
            got=g in used; is_[x[0]]=got; r['drops']+=own>=1 and before.get(x[0],False) and not got; r['must' if own>=1 else 'cannot']+=dt; r['found' if own>=1 else 'cannotshown']+=got*dt
            if detail is not None and own>=1 and not got: detail.append((ti[n],'miss',2**(lo[g]/1200),round(float(lv),1),int(seen),int(own),round(float(sc),2)))
        before=is_
        for a,u in enumerate(used):
            if u is None or u=='double':
                r['false']+=dt; r['double']+=(u=='double')*dt
                if BO is not None: b_=BO[:,max(0,k-17):k+1]; b_=b_[b_>0]; r['body']+=(len(b_)>0 and np.abs(lg(b_)-h[a]).min()<60)*dt      # the body of the guitar: false all the same, only counted apart
                if hum: r['hum']+=(min(abs(lg(z/heard[a][0])) for z in hum)<45)*dt
                if detail is not None: detail.append((ti[n],'false' if u is None else 'double',heard[a][0],heard[a][1],[round(2**(z/1200),1) for z in lo]))
            elif u in ('tail','may','early'): r[u]+=dt
            else:
                x=G[u]; kc=C[n]; best=1e9
                for back in ((0,) if not turn else (-6,-3,0,2,5,7,10,12) if j['kind']=='real' else (0,2,5,7,10,12)):
                    kb=min(T-1,max(0,kc-back)); z=[lN[y,kb] for y in x if N[y,kb]>0]
                    if z: best=min(best,max(min(z)-h[a],h[a]-max(z),0))
                if best<1e8 and since[x,n].min()>.12 and heard[a][2] is not None: r['shown']+=dt; r['off']+=(best>10)*dt; r['unsure']+=heard[a][2]*dt; r['offsure']+=(best>10 and not heard[a][2])*dt; err.append(best)
    last={}
    for v in j['voices']:
        if v.get('src')!='found': last[v['q']]=v       # a tone that rings along is no stroke
    for v in last.values():
        n0=int((v['at']+.3)/.02)
        if v['q']<m and n0<T and s[v['q'],n0]>=2 and o[v['q'],n0]>=1 and H[v['q'],n0]>0:
            z=lH[v['q'],n0]; w=[n for n in range(len(ti)) if v['at']<ti[n]<v['at']+1 and any(y[0]>0 and abs(lg(y[0])-z)<15 for y in S[n])]; firsts.append(1000*(ti[w[0]]-v['at']) if w else 1000.)
    return r,err,firsts
KEYS=('missed','false','cost')
def nums(r):
    d=lambda a,b:100*r[a]/max(1e-9,r[b]); return dict(missed=100-d('found','must'),false=d('false','seen'),cost=100-d('found','must')+d('false','seen'),dbl=d('double','seen'),off=d('off','shown'),offsure=100*r['offsure']/max(1e-9,r['shown']-r['unsure']),unsure=d('unsure','shown'),cannot=d('cannotshown','cannot'),may=d('may','seen'),drops=10*r['drops']/max(1e-9,r['must']),body=d('body','seen'),hum=d('hum','seen'))


def figures(r, first=()):
    d = lambda a, b: 100 * r[a] / max(1e-9, r[b])
    missed = max(0.0, 100 - d('found', 'must')) if r['must'] else 0.0
    x = dict(missed=missed, false=d('false', 'seen'), cost=missed + d('false', 'seen'), off=d('off', 'shown'))
    if len(first):
        x.update(first=float(np.median(first)), late=float(np.percentile(first, 90)))
    if r['cannot']:
        x['cannot'] = d('cannotshown', 'cannot')
    if r['room']:
        x['room'] = d('roomlit', 'room')
    return x


def score(home, name, shown, strings_only=False, parts=False):
    """figures of one set, by kind of clip if wanted. strings_only: only passages in which nothing sounds that a preset could not know: no strangers, no chords"""
    J, Z = truth(home, name)
    A = collections.defaultdict(lambda: [collections.Counter(), []])
    for j in J:
        if j['id'] not in shown or (strings_only and (j.get('rows') != j.get('strings') or j['kind'] in ('room', 'play'))):
            continue
        r, _, f = clip(j, Z, shown[j['id']])
        for g in ('all', j['kind']) if parts else ('all',):
            A[g][0].update(r)
            A[g][1].extend(f)
    return {g: figures(r, f) for g, (r, f) in A.items() if r['must'] + r['seen'] > 0}

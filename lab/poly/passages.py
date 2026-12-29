"""Passages with exact truth, made of single recorded notes: any two to eight notes on any instrument, anyhow detuned.

    python -m lab.poly make [set ...]          the recipes stand in SETS below

A set <name>: <name>.f32 (all clips one after another, 48 kHz), .jobs (a line for each clip: id strong mic rate offset count 1 n targets),
.json (what was done in each clip) and .npz (truth, every 20 ms, a row for each string and after them for each stranger):
hz (0: does not sound), level (dB, alone), seen (how many of its lines stand clear of everything else in a look of a third of a second; one line
far above everything counts as two), own (how many of those lie on no harmonic of another tone that sounds). Tones 40 cents apart or less are one.
The same seeds give the same bytes. How high each recorded note is was measured once, alone and in quiet, by the Mono engine of app 0.2.1, and is
kept in pitches.npz (sources.py); the engine under test is never asked.

Kinds: strum all strings | some two to four | solo one | add a softer one over ringing ones | turn a string is played again and turned while
the others ring | damp strings stopped by the hand | hush 16 s in which the hand stops some strings while others ring on, again and again | pick 16 s in which the strings are plucked
one after another, up, down or in any order, and all left to ring | cross the same, but now and then the hand stops one of them, the lowest above all, just as another is struck | room nothing is played | session 16 s of all that | play an accompaniment, chords that
change | peg one string turned by 25 to 700 cents at 15 to 400 cents a second | slide a note slid by one to seven semitones, now and then with
vibrato | tune one string after another tuned to a preset, 25 to 300 cents off at first.
Switches: strange (share of the clips in which notes sound that belong to no string: somebody else plays) | hands (pick and nail, thump of the
body, strokes on damped strings) | phone (quiet instrument, telephone, room) | bars (only bells, bars, tines, glasses: hardly any harmonics) |
hard (with hands: attacks up to 24 dB louder, as those of tines and bars are) | along (with bars: an upper partial may be a bundle of lines, and neighbours and the box ring along at places of their own) | knocks (something hits the telephone or the table, once or in a row, a metronome, typing) |
recorded (no made notes and no piano: every recorded instrument that is plucked or struck comes equally often; tubular bells and timpani, which
have several lines as strong as the one their pitch is written for, are left out) | waver (nearly every held note has vibrato) | cut (the first stroke is 0.3 to 1.5 s before the clip begins) | late (a hum begins in the middle) | tuned (every string within 1.5 cents of its note) | swell (notes that swell in) | fam (only these
families; high and low are made only this way) | owner (the owner's guitar and room among the sources; only on the owner's computer) | quick (made strings reckoned at 12 kHz: 5 to 9 times sooner).
Families: gtr bass uke mando | pairs unison and octave courses | oct all octaves | uni all the same note | near neighbouring semitones |
scale | harm on the harmonics of the lowest | rand anything"""
import json, types, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter, resample_poly, sosfilt
from .. import paths
from .sources import OUT as SOURCES

OUT = paths.DATA / 'poly/sets'
SR=48000; HOP=960
HOW=None; PCM=MI=None         # the recipe being made; its sounds
USUAL = dict(strum=120, some=130, solo=100, add=110, turn=70, damp=60, room=30)


def recipe(split, seed, scale=1.0, strange=0, late=0, swell=0, hands=False, phone=False, bars=False, cut=False, fam=(), owner=False, quick=False, tuned=False, hard=False, knocks=False, recorded=False, waver=False, along=False, sources=None, **kinds):
    return dict(hard=hard, knocks=knocks, recorded=recorded, waver=waver, along=along, split=split, seed=seed, strange=strange, late=late, swell=swell, hands=hands, phone=phone, bars=bars, cut=cut, fam=list(fam), owner=owner, quick=quick, tuned=tuned,
                sources=str(sources or SOURCES / ('teach' if split == 'teach' else 'open')), kinds=kinds or {k: int(round(v * scale)) for k, v in USUAL.items()})


# tunings whose strings lie on harmonics of each other more often than not
STACKED = ('gtr', 'gtr', 'gtr', 'gtr', 'uke', 'bass', 'mando', 'pairs', 'oct', 'oct', 'harm', 'harm', 'scale', 'scale', 'rand', 'near')
TWINS = ('oct', 'harm', 'harm', 'pairs', 'gtr', 'gtr', 'mando', 'uke')
SETS = dict(
    # open: to look at and to choose by
    sums=recipe('dev', 901, .5, strange=.25, swell=.05),
    sessions=recipe('dev', 902, strange=.25, session=30),
    plays=recipe('dev', 904, strange=.1, play=20),
    hands=recipe('dev', 905, strange=.1, hands=True, play=16, strum=40, some=30, session=8),
    bells=recipe('dev', 906, bars=True, hands=True, some=30, solo=25, strum=20, add=20, session=6),
    pegs=recipe('dev', 907, peg=24, slide=12, tune=6),
    middle=recipe('dev', 908, cut=True, session=10, strum=16, some=10, add=8),
    stopped=recipe('dev', 7301, strange=.05, fam=STACKED, hush=30),
    tuned=recipe('dev', 7601, strange=.05, tuned=True, strum=60, some=40, add=30, session=14, play=12, hush=8),
    picked=recipe('dev', 7801, strange=.05, fam=STACKED, pick=30),
    # other instruments, that nothing was taught with or chosen by
    new_sums=recipe('test', 7001, .7, strange=.25, swell=.05),
    new_sessions=recipe('test', 7002, strange=.25, session=40),
    new_plays=recipe('test', 7003, strange=.1, play=30),
    new_picked=recipe('test', 7802, strange=.05, fam=STACKED, pick=30),
    # to teach with
    t1=recipe('teach', 911, 1, strange=.3, swell=.05),
    t2=recipe('teach', 912, strange=.3, session=90),
    t3=recipe('teach', 913, .27, strange=.2, fam=('high', 'low')),
    t4=recipe('teach', 914, strange=.1, play=80),
    t5=recipe('teach', 915, strange=.1, phone=True, strum=70, some=50, solo=50, add=30, damp=20, turn=10, session=16, play=20),
    t6=recipe('teach', 916, strange=.05, hands=True, play=90),
    t7=recipe('teach', 917, strange=.1, hands=True, strum=120, some=90, solo=70, add=60, damp=50, turn=40, session=30),
    t8=recipe('teach', 918, strange=.05, hands=True, phone=True, play=50, strum=60, some=40, solo=40, session=15),
    t10=recipe('teach', 920, hands=True, peg=80, slide=40, tune=18),
    t11=recipe('teach', 921, hands=True, cut=True, session=26, strum=40, some=30, add=30),
    t12=recipe('teach', 922, hands=True, phone=True, peg=30, slide=16, tune=8),
    h1=recipe('teach', 7401, strange=.05, fam=STACKED, hush=70),
    h2=recipe('teach', 7402, strange=.05, hands=True, fam=STACKED, hush=50),
    h3=recipe('teach', 7403, hands=True, phone=True, fam=STACKED, hush=40),
    i1=recipe('teach', 7501, .45, strange=.1, tuned=True, quick=True),
    i2=recipe('teach', 7502, strange=.1, hands=True, tuned=True, quick=True, session=36, hush=18),
    i3=recipe('teach', 7503, strange=.05, hands=True, tuned=True, quick=True, play=36),
    w1=recipe('teach', 7701, strange=.05, fam=TWINS, quick=True, strum=60, some=190, add=40),
    w2=recipe('teach', 7702, strange=.05, hands=True, tuned=True, fam=TWINS, quick=True, strum=50, some=130, add=30),
    a1=recipe('teach', 7901, strange=.05, fam=STACKED, quick=True, pick=70),
    a2=recipe('teach', 7902, strange=.05, hands=True, fam=STACKED, quick=True, pick=60),
    a3=recipe('teach', 7903, hands=True, phone=True, fam=STACKED, quick=True, pick=50),
    a4=recipe('teach', 7904, strange=.05, fam=STACKED, quick=True, cross=60),
    a5=recipe('teach', 7905, hands=True, phone=True, fam=STACKED, quick=True, cross=50),
    b1=recipe('teach', 8101, strange=.1, bars=True, quick=True, strum=70, some=60, solo=50, add=50, damp=20, turn=10, session=24),
    b2=recipe('teach', 8102, strange=.1, bars=True, along=True, hands=True, hard=True, quick=True, strum=50, some=40, solo=30, add=30, session=16, pick=24, hush=12),
    b3=recipe('teach', 8103, bars=True, along=True, hands=True, hard=True, phone=True, quick=True, strum=40, some=30, session=12, pick=20),
    r1=recipe('teach', 8201, strange=.1, recorded=True, strum=60, some=50, solo=30, add=40, damp=20, session=24, pick=16, hush=12),
    r2=recipe('teach', 8202, strange=.05, recorded=True, hands=True, hard=True, phone=True, strum=50, some=40, add=20, session=16, pick=16, hush=10),
    # k1, k2: an ear that learned from these no longer heard single tines of a kalimba (docs/tried.md, 0.3.1-dev3)
    k1=recipe('teach', 8301, strange=.05, knocks=True, quick=True, strum=50, some=30, add=20, session=24, play=24, pick=16),
    k2=recipe('teach', 8302, hands=True, hard=True, phone=True, knocks=True, quick=True, strum=40, some=30, session=16, play=20, pick=12, hush=10),
    v1=recipe('teach', 8401, waver=True, quick=True, slide=90),
)
OPEN = [k for k, r in SETS.items() if r['split'] != 'teach']


def _start(r):
    """what a worker has to know of the recipe"""
    global HOW,SPLIT,SEED,SRC,SRM,TR,STRUNG,STRUCK,HELD,PIANO,GT,COVER
    HOW=types.SimpleNamespace(**r); SPLIT,SEED=HOW.split,HOW.seed; SRC=json.load(open(f'{HOW.sources}/src.json')); SRM=json.load(open(f'{HOW.sources}/srcm.json')) if HOW.owner else []
    TR=dict(np.load(f'{HOW.sources}/tracks.npz')); STRUNG,STRUCK,HELD,PIANO,GT=INSTRUMENTS[SPLIT]; COVER={}
    for j in SRC:
        if j['ok'] and j['split']==SPLIT: COVER.setdefault(j['inst'],[]).append(j['midi'])


def make_set(name, r=None, out=OUT):
    r = r or SETS[name]
    paths.need(f"{r['sources']}/tracks.npz", 'The single notes for passages (python -m lab.poly sources ' + ('teach' if r['split'] == 'teach' else 'open') + ')')
    out.mkdir(parents=True, exist_ok=True)
    todo, J, D, off = [(k, i) for k, c in r['kinds'].items() for i in range(c)], [], {}, 0
    with ProcessPoolExecutor(paths.JOBS, initializer=_start, initargs=(r,)) as ex, open(out / f'{name}.f32', 'wb') as pcm, open(out / f'{name}.jobs', 'w', newline='\n') as jobs:
        for info, b, d in ex.map(make, todo, chunksize=2):
            n = len(b) // 4
            pcm.write(b)
            jobs.write(f"{info['id']} {info['strong']} 1 48000 {off} {n} 1 {len(info['targets'])} " + ' '.join('%.4f' % t for t in info['targets']) + '\n')
            off += n
            J.append(info)
            D.update({info['id'] + '/' + k: v for k, v in d.items()})
    json.dump(J, open(out / f'{name}.json', 'w'))
    np.savez_compressed(out / f'{name}.npz', **D)
    print(f'{name}: {len(J)} clips, {off / SR:.0f} s')


# ---- how a clip is made ----

hz=lambda m:440*2**((np.asarray(m,float)-69)/12); db=lambda x:10**(x/20)
GUITAR=[[40,45,50,55,59,64]]*5+[[38,45,50,55,59,64],[39,44,49,54,58,63],[38,45,50,55,57,62],[38,43,50,55,59,62],[35,40,45,50,55,59,64],[38,45,50,54,57,62]]
INSTRUMENTS=dict(        # strings, struck things, held notes, pianos, guitars; sy: made here, nobody recorded it
    dev=(['eg','ig','kw','ha','cz'],['ka','ma','hg','kw','ha'],['po'],['kw','ha'],['eg','ig']),
    test=(['cg','uk','ba','fp','hc','dt','ss'],['mb','vi','gl','ch','fp'],['ro','ac'],['fp','hc'],['cg']),
    teach=(['ip','az','vz','bz','ps','sy','sy','sy','sy'],['xy','gk','tb','bf','ti','sy','sy','ip'],['wi','hm','bo'],['ip','sy'],['sy']))
def fits(inst,tun): return inst=='sy' or inst in COVER and all(min(abs(m-x) for x in COVER[inst])<=3 for m in tun)
def moved(t,inst):
    """the same notes so much higher or lower that this instrument has them: every place where that is so"""
    return [[m+k for m in t] for k in range(-60,61) if min(t)+k>=24 and max(t)+k<=105 and fits(inst,[m+k for m in t])]
def preset(g):
    """name, notes, instrument"""
    if HOW.recorded: only=sorted({*STRUNG,*STRUCK}-{'sy','tb','ti',*PIANO}); only=only[int(g.integers(len(only)))]
    for _ in range(4000):
        f=HOW.fam[int(g.integers(len(HOW.fam)))] if HOW.fam else ['gtr','mi','bass','uke','mando','pairs','oct','uni','near','scale','harm','rand'][int(g.choice(12,p=[.13,.09,.05,.05,.04,.06,.11,.07,.09,.11,.09,.11]))]; pool=STRUNG if g.random()<.6 else STRUCK if g.random()<.85 else HELD
        if HOW.bars: pool=[i for i in STRUCK if i not in ('kw','ha','ip','fp')]; f=f if f in ('oct','near','scale','harm','rand') else ['scale','rand','near','oct'][int(g.integers(4))]
        if f=='gtr': t=GUITAR[int(g.integers(len(GUITAR)))]; pool=GT if g.random()<.8 else PIANO
        elif f=='mi' and (SPLIT=='teach' or not HOW.owner): continue
        elif f=='mi': return f,[40,45,50,55,59,64],'mi'
        elif f=='bass': t=[[28,33,38,43],[26,33,38,43],[23,28,33,38,43]][int(g.integers(3))]; pool=['ba'] if SPLIT=='test' and g.random()<.7 else PIANO+(['cz'] if SPLIT=='dev' else [])
        elif f=='uke': t=[[67,60,64,69],[67,60,64,69],[55,60,64,69]][int(g.integers(3))]; pool=['uk'] if SPLIT=='test' and g.random()<.7 else GT+PIANO
        elif f=='mando': t=[55,55,62,62,69,69,76,76]; pool=PIANO+GT
        elif f=='pairs': c=[[40,45,50,55],[36,43,50,57],[45,50,55,59],[60,64,67,72]][int(g.integers(4))]; t=[]; [t.extend([m,m+int(g.choice([0,12]))]) for m in c[:int(g.integers(2,5))]]
        elif f=='oct': n=int(g.integers(2,9)); r=int(g.integers(24,36)); lo=int(g.integers(0,max(1,8-n+1))); t=[r+12*(lo+k) for k in range(n)]
        elif f=='uni': t=[int(g.integers(33,85))]*int(g.integers(2,9))
        elif f=='near': n=int(g.integers(3,9)); r=int(g.integers(33,84)); t=[r+k for k in range(n)]
        elif f=='scale': n=int(g.integers(5,9)); r=int(g.integers(45,80)); s=[[0,2,4,5,7,9,11,12],[0,2,4,7,9,12,14,16],[0,3,5,7,10,12,15,17],[0,2,3,5,7,8,10,12]][int(g.integers(4))]; t=[r+k for k in s[:n]]; pool=STRUCK if g.random()<.75 and not HOW.bars else pool
        elif f=='harm': r=int(g.integers(28,60)); s=[0,12,19,24,28,31,34,36]; n=int(g.integers(3,9)); k=sorted({0,*[int(x) for x in g.choice(8,n)]}); t=[r+s[x] for x in k]
        elif f in ('high','low'): a,b=(84,109) if f=='high' else (12,36); n=int(g.integers(2,9)); r=int(g.integers(a,b-n)); t=[r+k for k in range(n)] if g.random()<.3 else [int(x) for x in g.choice(np.arange(a,b),n,replace=False)]; t=sorted(t) if g.random()<.7 else t; t=t if g.random()<.6 else sorted(t[:3]+[int(x) for x in g.integers(30,90,int(g.integers(1,4)))])
        else: t=[int(x) for x in g.integers(26,94,int(g.integers(2,9)))]
        if len(t)<2 or min(t)<(12 if f=='low' else 24) or max(t)>(108 if f=='high' else 105): continue
        if f=='rand' and g.random()<.5: t=sorted(t)
        if HOW.recorded:
            t=moved(t,only)
            if t: return f,t[int(g.integers(len(t)))],only
            continue
        ok=[i for i in pool if fits(i,t)]
        if ok: return f,t,ok[int(g.integers(len(ok)))]
    raise SystemExit('no preset')
def load():
    global PCM,MI
    if PCM is None: PCM=np.memmap(f'{HOW.sources}/raw.f32','<f4','r'); MI=np.load(f'{HOW.sources}/mine.npz') if HOW.owner else None
def cubic(x,p):
    k=p.astype(int); ok=(k>=1)&(k+2<len(x)); y=np.zeros(len(p)); k=k[ok]; f=p[ok]-k; a,b,c,d=x[k-1],x[k],x[k+1],x[k+2]; y[ok]=b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a))); return y
# strings, bars and tines that nobody recorded: one instrument per clip, its notes alike but not the same
MAKER={}
def maker(g):
    if HOW.bars:        # one partial that lasts, others that are no harmonics and mostly die sooner
        k=int(g.integers(0,5)); r=[1.0]+sorted(float(g.uniform(1.6,12)) for _ in range(k)); r=[(1,),(1,2.76,5.40,8.93),(1,4.0,9.9),(1,5.8,14.),(1,2.0,3.01,4.17),tuple(r),tuple(r),tuple(r)][int(g.integers(8))]
        M=dict(bar=True,ratios=r,stiff=1e-5,bass=0,at=.3,slope=0,rough=g.uniform(0,8),life=10**g.uniform(-.6,.6),k0=20,bend=0,twin=g.random()<.3,click=g.uniform(0,.5) if g.random()<.5 else 0,node=g.standard_normal(40)*g.uniform(0,5))
        if HOW.along: M.update(bundle=int(g.integers(2,6)) if g.random()<.5 else 1,along=[(90*10**g.uniform(0,1.25),g.uniform(-38,-14),10**g.uniform(-.8,.4)) for _ in range(int(g.integers(2,13)))] if g.random()<.7 else [])
        return M
    bar=g.random()<.25; return dict(bar=bar,ratios=[(1,2.76,5.40,8.93),(1,4.0,9.9,17),(1,6.3,17.5),(1,2.0,3.01,4.17,5.43),(1,3.0,6.2),(1,)][int(g.integers(6))],stiff=10**g.uniform(-5.2,-3.4),bass=g.uniform(0,2.2),at=g.uniform(.03,.5),slope=g.uniform(2,9) if g.random()<.2 else g.uniform(0,1.7),rough=g.uniform(0,8),life=g.uniform(.3,4),k0=g.uniform(4,40),bend=g.uniform(0,.006) if g.random()<.3 else 0,twin=g.random()<.5,click=g.uniform(0,.5) if g.random()<.5 else 0,node=g.standard_normal(40)*g.uniform(0,7))
def made_quick(g,hz0,n,sp):
    """as made(), at a quarter of the rate: nothing of these notes lies above 5600 Hz"""
    M=MAKER; R=SR//4; n4=(n+3)//4; t=np.arange(n4)/R; sp=np.broadcast_to(sp,(n,))[::4][:n4]; at=np.clip(M['at']+g.uniform(-.03,.03),.02,.5); life=M['life']*g.uniform(.7,1.4)*(110/hz0)**g.uniform(.1,.5); y=np.zeros(n4); B=0 if M['bar'] else min(3e-3,M['stiff']*(np.clip(hz0/200,.05,20))**(M['bass']-1)); P=[(r*(1+g.uniform(-.01,.01) if r>1 else 1),(r**-g.uniform(0,1.5)) if r>1 else 1,life/(r**g.uniform(.4,1.4))) for r in M['ratios']] if M['bar'] else [(k*np.sqrt((1+B*k*k)/(1+B)),abs(np.sin(np.pi*k*at))*k**-M['slope'],life/(1+(k/M['k0'])**2)) for k in range(1,70)]
    pb=np.cumsum((1+M['bend']*np.exp(-t/.08))*sp)/R
    if M.get('bundle',1)>1: P=P[:1]+[(r*(1+g.uniform(-.035,.035)),s*10**(g.uniform(-14,0)/20),d*g.uniform(.5,1.6)) for r,s,d in P[1:] for _ in range(M['bundle'])]
    for r,s,d in P:
        f=r*hz0
        if f>5600: break
        q=np.clip(6*np.log2(max(f,20)/20),0,38.99); i=int(q); s*=10**((M['node'][i]+(q-i)*(M['node'][i+1]-M['node'][i])+M['rough']*g.standard_normal())/20); m=int(min(n4,max(.05,9*d)*R)); e=np.exp(-t[:m]/d)*np.minimum(1,t[:m]/.003); x=np.sin(2*np.pi*f*pb[:m]+g.uniform(0,6.28))
        if M['twin']: a=g.uniform(0,.8); x=x+a*np.sin(2*np.pi*(f+g.uniform(-1.5,1.5))*pb[:m]+g.uniform(0,6.28))
        y[:m]+=s*e*x
    for f,l,d in M.get('along',[]): m=int(min(n4,max(.05,9*d)*R)); y[:m]+=10**((l+g.uniform(-8,8))/20)*np.sin(2*np.pi*f*t[:m]+g.uniform(0,6.28))*np.exp(-t[:m]/d)*np.minimum(1,t[:m]/.004)
    y=resample_poly(y,4,1)[:n]; y=np.pad(y,(0,n-len(y)))
    if M['click']: m=min(n,int(.03*SR)); y[:m]+=M['click']*np.abs(y[:int(.1*SR)]).max()*g.standard_normal(m)*np.exp(-np.arange(m)/SR/.006)
    return y/(np.sqrt(np.mean(y[960:9600]**2))+1e-12)
def made(g,hz0,n,sp):
    """n samples of one note, sp: how the pitch moves"""
    if HOW.quick: return made_quick(g,hz0,n,sp)
    M=MAKER; t=np.arange(n)/SR; ph=np.cumsum(np.broadcast_to(sp,(n,)))/SR; at=np.clip(M['at']+g.uniform(-.03,.03),.02,.5); life=M['life']*g.uniform(.7,1.4)*(110/hz0)**g.uniform(.1,.5); y=np.zeros(n); B=0 if M['bar'] else min(3e-3,M['stiff']*(np.clip(hz0/200,.05,20))**(M['bass']-1)); P=[(r*(1+g.uniform(-.01,.01) if r>1 else 1),(r**-g.uniform(0,1.5)) if r>1 else 1,life/(r**g.uniform(.4,1.4))) for r in M['ratios']] if M['bar'] else [(k*np.sqrt((1+B*k*k)/(1+B)),abs(np.sin(np.pi*k*at))*k**-M['slope'],life/(1+(k/M['k0'])**2)) for k in range(1,70)]
    b=1+M['bend']*np.exp(-t/.08); pb=np.cumsum(b*np.broadcast_to(sp,(n,)))/SR if M['bend'] else ph
    for r,s,d in P:
        f=r*hz0
        if f>5600: break
        q=np.clip(6*np.log2(max(f,20)/20),0,38.99); i=int(q); s*=10**((M['node'][i]+(q-i)*(M['node'][i+1]-M['node'][i])+M['rough']*g.standard_normal())/20); m=int(min(n,max(.05,9*d)*SR)); e=np.exp(-t[:m]/d)*np.minimum(1,t[:m]/.003); x=np.sin(2*np.pi*f*pb[:m]+g.uniform(0,6.28))
        if M['twin']: a=g.uniform(0,.8); x=x+a*np.sin(2*np.pi*(f+g.uniform(-1.5,1.5))*pb[:m]+g.uniform(0,6.28))
        y[:m]+=s*e*x
    if M['click']: m=int(.03*SR); y[:m]+=M['click']*np.abs(y[:int(.1*SR)]).max()*g.standard_normal(m)*np.exp(-t[:m]/.006)
    return y/(np.sqrt(np.mean(y[960:9600]**2))+1e-12)
class Voice:
    """one string from one stroke to its end"""
    def __init__(s,g,inst,midi,target,cents,n,at,gain,curve=None,stop=None,fade=.05):
        if inst=='sy':
            a=int(at*SR); t=np.arange(n-a)/SR; c=cents+(curve(t+at) if curve else 0); sp=2**(np.broadcast_to(c,t.shape)/1200); s.y=np.zeros(n); s.y[a:]=made(g,target,n-a,sp)*gain
            if stop is not None: q=int(stop*SR); f=int(fade*SR); s.y[q:q+f]*=np.linspace(1,0,len(s.y[q:q+f])); s.y[q+f:]=0
            G=np.arange(0,n,HOP)/SR; k=np.clip(((G-at)*SR).astype(int),0,len(sp)-1); s.hz=np.where(G>=at+.005,target*sp[k]*(1+MAKER['bend']*np.exp(-np.maximum(0,G-at)/.08)),0.0); s.at=at; s.stop=stop
            if stop is not None: s.hz[G>stop+fade]=0
            s.info=dict(src='made',at=round(at,4),stop=stop,cents=round(float(cents),1)); return
        load(); mi=inst=='mi'; pool=[(('srcm' if mi else 'src'),i,j) for i,j in enumerate(SRM if mi else SRC) if j['ok'] and j['inst']==inst and j['split']==SPLIT and abs(j['midi']-midi)<=(0 if mi else 3)]
        w=np.array([.5**abs(q[2]['midi']-midi) for q in pool]); nm,i,j=pool[g.choice(len(pool),p=w/w.sum())]
        x=np.concatenate([np.array(PCM[j['off']:j['off']+j['n']],float) if nm=='src' else MI[f'p{i}'].astype(float),np.zeros(4)]); base=j['cents']+(1200*np.log2(j['hz']/440)-100*(j['midi']-69) if 'hz' in j else 0)
        if nm=='srcm': x=x/np.sqrt(np.mean(x[j['lead']+960:j['lead']+9600]**2))
        shift=1200*np.log2(target/hz(j['midi']))+cents-base; a=int(at*SR); t=np.arange(n-a)/SR; c=shift+(curve(t+at) if curve else 0); sp=2**(np.broadcast_to(c,t.shape)/1200); p=np.concatenate([[0],np.cumsum(sp[:-1])]); st=max(0,j['lead']-240); s.y=np.zeros(n); s.y[a:]=cubic(x,p+st)*gain
        if stop is not None: q=int(stop*SR); f=int(fade*SR); s.y[q:q+f]*=np.linspace(1,0,len(s.y[q:q+f])); s.y[q+f:]=0
        T=TR[f'{nm}{i}']; G=np.arange(0,n,HOP)/SR; k=np.clip(((G-at)*SR).astype(int),0,len(p)-1); s.hz=np.where(G>=at+.005,np.interp((p[k]+st-j['lead'])/SR,T[0],T[1])*sp[k],0.0); s.at=at; s.stop=stop
        if stop is not None: s.hz[G>stop+fade]=0
        s.info=dict(src=j.get('id',f"mine{j.get('file')}_{j.get('string')}"),at=round(at,4),stop=stop,cents=round(float(cents),1))
def noise(g,n,kind):
    load()
    if kind=='mine' and not HOW.owner: kind='air'
    if kind=='white': return g.standard_normal(n)
    if kind=='mine': r=MI[f"room{int(g.integers(1,3) if SPLIT=='dev' else g.integers(3,5))}"].astype(float); r=np.tile(r,1+n//len(r))[:n]; return r/np.sqrt(np.mean(r**2))
    if kind=='air': b=sosfilt(butter(1,g.uniform(150,900),fs=SR,output='sos'),g.standard_normal(n))+.05*g.standard_normal(n); return b/np.sqrt(np.mean(b**2))
    if kind=='hum':
        f=g.choice([50,60,33.35,g.uniform(20,125)]); t=np.arange(n)/SR; b=.5*g.standard_normal(n)*.05
        for k in range(1,14): b+=db(g.uniform(-24,0))*np.sin(2*np.pi*f*k*t+g.uniform(0,6.28))*(1+.1*np.sin(2*np.pi*g.uniform(.1,3)*t))
        return b/np.sqrt(np.mean(b**2))
    if kind=='taps':
        o=np.zeros(n); t=0
        while t<n:
            L=int(g.uniform(.05,.25)*SR); lo=g.uniform(80,600); b=sosfilt(butter(2,[lo,min(lo*g.uniform(2.5,9),9000)],'bandpass',fs=SR,output='sos'),g.standard_normal(L)); b*=np.minimum(1,np.arange(L)/(g.uniform(.004,.05)*SR))*np.exp(-np.arange(L)/(g.uniform(.03,.15)*SR)); b*=db(g.uniform(-14,0))/np.sqrt(np.mean(b**2)+1e-20); k=min(L,n-t); o[t:t+k]+=b[:k]; t+=int(g.uniform(.08,.42)*SR)
        return o/np.sqrt(np.mean(o**2)+1e-20)+.02*g.standard_normal(n)
    if kind=='voice':
        o=np.zeros(n); t=0; base=g.choice([115,130,190,220])
        while t<n:
            L=int(g.uniform(.12,.32)*SR); f=base*2**(np.cumsum(g.standard_normal(L)*.0006)+g.uniform(-.25,.25)+np.linspace(0,g.uniform(-.2,.1),L)); ph=np.cumsum(f)/SR*2*np.pi; F1,F2,F3=g.uniform(300,800),g.uniform(900,2200),g.uniform(2300,3000); s=np.zeros(L)
            for k in range(1,26): q=k*f.mean(); s+=sum(a/(1+((q-c)/w)**2) for a,c,w in ((1,F1,90),(.5,F2,130),(.25,F3,180)))*np.sin(k*ph+g.uniform(0,6.28))
            s*=np.minimum(1,np.minimum(np.arange(L),L-1-np.arange(L))/(.025*SR)); s*=db(g.uniform(-8,0))/np.sqrt(np.mean(s**2)+1e-20); k=min(L,n-t); o[t:t+k]+=s[:k]; t+=L+int(g.choice([.02,.06,.25],p=[.5,.35,.15])*SR)
        return o/np.sqrt(np.mean(o**2)+1e-20)+.02*g.standard_normal(n)
def knocks(g,n):
    """What hits something beside the instrument, as the microphone gets it: a finger on the telephone, something put down, a door, typing, the ticks or beeps of a metronome. Once, a few times or in a row."""
    def sound():
        L=int(.5*SR); t=np.arange(L)/SR; y=np.zeros(L); e=g.random()
        if e<.15: f=400*10**g.uniform(0,.9); d=g.uniform(.01,.06); y=np.sin(2*np.pi*f*t)*(t<d)*np.minimum(1,np.maximum(0,d-t)/.003)
        else:
            if e<.85:
                for _ in range(int(g.integers(1,8))): y+=g.uniform(.1,1)*np.sin(2*np.pi*50*10**g.uniform(0,1.9)*t+g.uniform(0,6.28))*np.minimum(1,t/.0008)*np.exp(-t/10**g.uniform(-2.6,-1))
            if e<.6 or e>.85: lo=100*10**g.uniform(0,1.3); b=sosfilt(butter(2,[lo,min(lo*g.uniform(2,20),11000)],'bandpass',fs=SR,output='sos'),g.standard_normal(L)); y+=g.uniform(.2,1.2)*b/(np.abs(b[:480]).max()+1e-12)*np.minimum(1,t/.0003)*np.exp(-t/10**g.uniform(-3,-1.5))
        return y/(np.abs(y).max()+1e-12)
    o=np.zeros(n); T=n/SR; r=g.random(); t=g.uniform(0,1); one=sound() if r>.35 else None; every=g.uniform(.3,1.1); loud=g.uniform(-32,4) if r<.6 else g.uniform(-38,-10)      # a few at any time | one sound in a row | typing
    while t<T-.05:
        y=(sound() if one is None or r>.85 else one)*db(loud+g.uniform(-3,3)); a=int(t*SR); k=min(len(y),n-a); o[a:a+k]+=y[:k]; t+=g.exponential(3)+.05 if r<.6 else every*g.uniform(.99,1.01) if r<.85 else g.uniform(.07,.35)
    return o
def eq(g,n):
    f=np.fft.rfftfreq(n,1/SR)+1e-3; fc=30*10**g.uniform(0,.85); o=g.uniform(.7,3); d=g.uniform(-4,4)*np.clip(np.log2(f/500),-3,3)-10*np.log10(1+(fc/f)**(2*o))
    for _ in range(3): c=100*10**g.uniform(0,1.6); d+=g.uniform(-8,8)*np.exp(-(np.log2(f/c)/.35)**2)
    return 10**(d/20)
BODY=[]
def body(g):
    """the tones of a body (a guitar's air and top), the same ones at every stroke of a clip: hertz, seconds, dB"""
    m=[]
    if g.random()<.75: f=85*10**g.uniform(0,.2); m.append((f,g.uniform(10,45)/np.pi/f,g.uniform(-22,-1)))
    if g.random()<.6: f=160*10**g.uniform(0,.22); m.append((f,g.uniform(10,50)/np.pi/f,g.uniform(-26,-5)))
    for _ in range(int(g.integers(0,4))): f=70*10**g.uniform(0,1.0); m.append((f,g.uniform(8,45)/np.pi/f,g.uniform(-30,-9)))
    return m
def struck(g,n,at,hard):
    """noise of the pick and thump of the body at one stroke"""
    y=np.zeros(n); a=int(at*SR); L=min(n-a,int(.5*SR))
    if L<200: return y
    t=np.arange(L)/SR; lo=300*10**g.uniform(0,.9); b=sosfilt(butter(2,[lo,min(lo*g.uniform(2,9),11000)],'bandpass',fs=SR,output='sos'),g.standard_normal(L))*np.minimum(1,t/.0008)*np.exp(-t/g.uniform(.002,.014)); y[a:a+L]+=b/(np.sqrt(np.mean(b[:2400]**2))+1e-12)*db(g.uniform(-34,-10)+hard)
    L=min(n-a,int(1.2*SR)); t=np.arange(L)/SR
    for f,life,loud in BODY: d=np.sin(2*np.pi*f*t+g.uniform(0,6.28))*np.minimum(1,t/.004)*np.exp(-t/life); y[a:a+L]+=1.4*d*db(loud+.6*hard+g.uniform(-4,4))
    return y
def muted(g,n,at,pitches):
    """a stroke over strings that a hand lies on"""
    y=struck(g,n,at,g.uniform(4,14)); a=int(at*SR)
    for i,f0 in enumerate(pitches):
        s0=a+int(i*g.uniform(.001,.012)*SR); L=min(n-s0,int(.4*SR))
        if L<200: continue
        t=np.arange(L)/SR; tau_=g.uniform(.008,.045); f0=f0*2**(g.uniform(-60,60)/1200)*(1 if g.random()<.5 else g.uniform(.9,2.2)); r=db(g.uniform(-14,0))
        for k in range(1,14):
            if k*f0>6000: break
            y[s0:s0+L]+=r*k**-g.uniform(.3,1.3)*np.sin(2*np.pi*k*f0*(1+g.uniform(-.004,.004))*t+g.uniform(0,6.28))*np.minimum(1,t/.0015)*np.exp(-t*(1+.25*k)/tau_)*.7
    return y
def make(job,fix=None):
    """fix: what is not drawn but given (sittings.py): what=(family,notes,instrument), a4, det (cents of every string), level and floor (dB), noise and its kind nk, eq (seeds), useeq, gap (seconds before the end at which the hand stops everything);
    end is written into it: where the pegs stand at last"""
    kind,idx=job; g=np.random.default_rng([SEED,dict(strum=1,some=2,solo=3,add=4,turn=5,damp=6,room=7,session=8,play=9,peg=10,slide=11,tune=12,hush=13,pick=14,cross=15)[kind],idx]); fam,tun,inst=preset(g)
    while kind in ('turn','session','play','peg','tune','hush','pick','cross') and inst in('mi','po','ro','ac','wi','hm','bo'): fam,tun,inst=preset(g)
    if fix: fam,tun,inst=fix['what']
    if inst=='sy': MAKER.clear(); MAKER.update(maker(np.random.default_rng(fix['eq']) if fix else g))
    a4=fix['a4'] if fix else 440 if g.random()<.7 else g.uniform(432,445); tg=hz(tun)*a4/440; m=len(tg); dur=dict(strum=3.4,some=3.2,solo=3.0,add=4.0,turn=4.6,damp=4.0,room=5.0,session=16.0,play=16.0,peg=8.0,slide=5.0,tune=26.0,hush=16.0,pick=16.0,cross=16.0)[kind]; dur={'peg':16.0,'tune':32.0}.get(kind,dur) if fix else dur        # given noise goes round in 16 s
    n=int(dur*SR); V=[]; how=['near','mid','far','shift'][int(g.choice(4,p=[.3,.4,.2,.1]))]; common=g.uniform(-60,60) if how=='shift' else 0; so=np.unique(np.round(tg,3)); room=[]
    for q in range(m): i=int(np.argmin(np.abs(so-tg[q]))); lo=-600 if i==0 else .5*1200*np.log2(so[i-1]/so[i]); hi=600 if i==len(so)-1 else .5*1200*np.log2(so[i+1]/so[i]); room.append((min(-5,lo+18),max(5,hi-18)))
    det=[float(np.clip(common+g.uniform(-1,1)*dict(near=6,mid=25,far=50,shift=14)[how],*room[q])) for q in range(m)]
    if HOW.tuned: det=[float(g.uniform(-1.5,1.5)) for _ in range(m)]
    if inst=='mi': det=[float(1200*np.log2({40:82.87,45:109.48,50:147.05,55:195.66,59:246.98,64:329.40}[tun[q]]/tg[q])+g.uniform(-12,12)) for q in range(m)]
    if fix and fix['det'] is not None: det=list(fix['det'])
    quiet=fix['gap'] if fix else 0
    lev=lambda q,x=5:db(g.uniform(-x,x)); r=g.random(); order=np.argsort(tg,kind='stable') if r<.6 else np.argsort(-tg,kind='stable') if r<.8 else g.permutation(m); gap=g.uniform(.001,.035) if g.random()<.85 else g.uniform(.05,.16); t0=g.uniform(.6,.85); note=''; stops={}; s=np.argsort(tg,kind='stable')
    def strum(who,at,spread=5):
        for k,q in enumerate([int(q) for q in order if q in who]): V.append((q,Voice(g,inst,tun[q],tg[q],det[q],n,at+k*gap*g.uniform(.7,1.3),lev(q,spread),stop=stops.get(q))))
    if kind=='strum': strum(range(m),t0,5 if g.random()<.7 else 9)
    if kind=='some': k=int(g.integers(2,min(5,m+1))) if m>2 else 1; who={int(s[0]),*[int(q) for q in g.choice(m,k-1,replace=False)]} if g.random()<.5 else {int(q) for q in g.choice(m,k,replace=False)}; strum(who,t0,8)
    if kind=='solo': strum([int(s[0]) if g.random()<.35 else int(g.integers(m))],t0)
    if kind=='add':
        k=int(g.integers(1,max(2,min(4,m)))); low={int(s[0]),*[int(q) for q in g.choice(m,k-1,replace=False)]} if g.random()<.6 else {int(q) for q in g.choice(m,k,replace=False)}; strum(low,t0); up=[q for q in range(m) if q not in low] or [int(s[-1])]; at=t0+gap*k+g.uniform(.45,1.2)
        for q in g.permutation(up)[:1 if g.random()<.7 else 2]: q=int(q); soft=g.uniform(-18,0); V.append((q,Voice(g,inst,tun[q],tg[q],det[q],n,at,db(soft)))); at+=g.uniform(.01,.03); note+=f'{q} at {soft:.0f} dB '
        if set(up)<=low:
            for q,v in V[:-1]:
                if q==V[-1][0]: z=int(V[-1][1].at*SR); v.y[z:]=0
    if kind=='turn':
        j=int(g.integers(m)); t1=t0+gap*m+g.uniform(.6,1.1); stops[j]=t1-.004; strum(range(m) if g.random()<.5 else {j,*[int(q) for q in g.choice(m,min(m,3),replace=False)]},t0); a=t1+g.uniform(.15,.5); d=g.uniform(.3,1.2); move=float(g.choice([-1,1])*g.uniform(8,50)); move=float(np.clip(det[j]+move,*room[j])-det[j]); cu=lambda t:move*((v:=np.clip((t-a)/d,0,1))**2*(3-2*v)); V.append((j,Voice(g,inst,tun[j],tg[j],det[j],n,t1,lev(j),curve=cu))); note=f'{j} turned {move:.0f} c from {a:.2f} in {d:.2f} s'
    if kind=='damp':
        r=g.random(); who=set(range(m)) if r<.4 else {int(q) for q in g.choice(m,1 if r<.7 or m<3 else 2,replace=False)}; t1=t0+gap*m+g.uniform(.5,1.0); stops={q:t1+g.uniform(0,.04) for q in who}; strum(range(m),t0); note=f'damped {sorted(who)}'
    if kind=='play':
        # accompaniment: chords that change, on up to six strings, struck together or one by one; a string struck again or fingered anew gives up its old tone
        while m<3 or m>6 or inst=='mi': fam,tun,inst=preset(g); MAKER.clear() if inst=='sy' else None; MAKER.update(maker(g)) if inst=='sy' else None; tg=hz(tun)*a4/440; m=len(tg); room=[(-40,40)]*m
        while inst in ('po','ro','ac','wi','hm','bo'): inst=str(g.choice([i for i in STRUNG+PIANO if fits(i,tun)] or ['sy' if SPLIT=='teach' else PIANO[0]]))
        so=np.unique(np.round(tg,3)); s=np.argsort(tg,kind='stable'); wide=1.5 if HOW.tuned else g.uniform(2,14); base=[g.uniform(-wide,wide) for _ in range(m)]; det=base; hold={}; plan=[]; chucks=[]; funk=HOW.hands and g.random()<.45
        def stop(q,t,fade):
            v=hold.pop(q,None)
            if v is not None: v['stop']=max(t,v['t']+.02); v['fade']=fade
        def play(q,t,gain,x): stop(q,t-.004,.015); hold[q]=dict(q=q,t=t,gain=gain,x=x,stop=None,fade=.05); plan.append(hold[q])
        def chord():
            lo=int(g.integers(0,8)); return {int(q):int(0 if g.random()<.15 else lo+g.integers(0,4)) for q in range(m) if g.random()<.82} or {int(s[-1]):lo}
        t=t0; step=g.uniform(.13,.62); how2=['strum','bass','picked','line'][int(g.choice(4,p=[.45,.2,.25,.1]))]; note=how2+f' every {step:.2f} s '; k=0; now=chord(); left=int(g.integers(2,9)); legato=g.random()<.35; short=g.uniform(.06,.2) if g.random()<.2 else 0
        while t<dur-.5:
            if left==0:
                new=chord(); left=int(g.integers(2,9))
                for q in list(hold):
                    if q not in new or (new[q]!=now.get(q) and not legato): stop(q,t-g.uniform(.01,.09),g.uniform(.02,.07))
                now=new
            if funk and g.random()<.3:
                [stop(int(q),t-.01,g.uniform(.01,.04)) for q in list(hold)]; chucks.append(t); t+=step*float(g.choice([.5,1])); continue
            left-=1; acc=lev(0,5 if not HOW.hands else 8); who=[q for q in s if int(q) in now]; e=g.random()
            if how2=='strum' and e<.8 or how2=='bass' and k%2 and e<.9:
                w=who if g.random()<.6 else who[-int(g.integers(1,len(who)+1)):]; w=w if (k%2==0 or g.random()<.4) else w[::-1]; d=g.uniform(.001,.028)
                for i,q in enumerate(w): play(int(q),t+i*d*g.uniform(.7,1.3),acc*lev(0,4),now[int(q)])
            elif how2=='bass' and not k%2: play(int(who[0]),t,acc,now[int(who[0])])
            elif how2=='picked': q=int(who[k%len(who)] if g.random()<.7 else who[int(g.integers(len(who)))]); play(q,t,acc,now[q])
            elif how2=='line': q=int(who[-1]); play(q,t,acc,now[q]+int(g.integers(-2,5)))
            elif e>.93: [stop(int(q),t,.04) for q in list(hold)]
            if short: [stop(int(q),t+short+.03,.03) for q in list(hold)]
            k+=1; t+=step*float(g.choice([.5,1,1,1,2],p=[.12,.3,.2,.2,.18])) if g.random()<.6 else step
        for e in plan:       # only as long as it sounds: hundreds of strokes
            z=int(np.clip(tun[e['q']]+e['x'],24,100)); z=z if fits(inst,[z]) else min(COVER[inst],key=lambda c:abs(c-z)); V.append((e['q'],Voice(g,inst,z,float(hz(z)*a4/440),base[e['q']]+g.uniform(-3,3)*(.2 if HOW.tuned else 1),n if e['stop'] is None else min(n,int((e['stop']+e['fade']+.04)*SR)),e['t'],e['gain'],stop=e['stop'],fade=e['fade'])))
    def stop(q,t,fade,soft=False):         # a string struck again or held by the hand; soft: a finger that touches it lightly, it dies away in this time (by 60 dB)
        for o,v in V:
            if o==q and v.stop is None: z=int(t*SR); f=int(fade*SR); x=len(v.y[z:z+f]); v.y[z:z+f]*=10**(-3*np.arange(x)/f) if soft else np.linspace(1,0,x); v.y[z+f:]=0; v.hz[np.arange(len(v.hz))*HOP/SR>t+fade]=0; v.stop=round(t,4); v.info['stop']=v.stop
    if kind in ('peg','slide','tune'):
        def turned(t,c,goal,till):
            """a peg turned from c to goal cents, in one go or in steps: where it stands at any time, and when that is done"""
            K=[]; c0=c; soft=g.random()<.6; step=g.uniform(25,250); rest=g.uniform(.05,.8)
            while abs(goal-c)>1 and t<till: x=float(np.clip(goal-c,-step*g.uniform(.6,1.4),step*g.uniform(.6,1.4))); d=abs(x)/min(400,max(abs(x)/3.0,15*(400/15)**g.random())); K.append((t,d,x)); c+=x; t+=d+rest*g.uniform(.3,1.7)
            return (lambda z:c0+sum(x*((v:=np.clip((np.asarray(z,float)-a)/d,0,1))**2*(3-2*v) if soft else np.clip((np.asarray(z,float)-a)/d,0,1)) for a,d,x in K)),t
        def pluck(q,t,cu,gain): stop(q,t-.004,.02); V.append((q,Voice(g,inst,tun[q],tg[q],0.0,n,t,gain,curve=cu)))
        def away(most): return float(g.choice([-1,1],p=[.75,.25])*25*(most/25)**g.random())
    if kind=='peg':
        j=int(g.integers(m)); c0=away(700); alone=g.random()<.45; t=t0; cu,_=turned(t0+g.uniform(.2,1.2),c0,float(g.uniform(-20,20)),dur-.4); note=f'{j} from {c0:.0f} c'+(' alone' if alone else '')
        if not alone: strum({int(q) for q in g.permutation([q for q in range(m) if q!=j])[:int(g.integers(1,m))]},t0); t+=gap*m+g.uniform(.1,.9)
        while t<dur-.5: pluck(j,t,cu,lev(j)); t+=g.uniform(.5,2.4)
    if kind=='slide':
        if g.random()<.5: inst=str(g.choice([i for i in HELD if fits(i,tun)] or [inst]))
        j=int(g.integers(m)); a=t0+g.uniform(.3,1.2); d=g.uniform(.15,2.0); x=float(g.choice([-1,1])*g.uniform(100,700)); w,f0=(g.uniform(8,50),g.uniform(4,7)) if g.random()<(.9 if HOW.waver else .4) else (0,1); x=0 if w and g.random()<.6 else x; note=f'{j} slid {x:.0f} c in {d:.2f} s, vibrato {w:.0f} c'
        if g.random()<.4 and inst!='mi': strum({int(q) for q in g.permutation([q for q in range(m) if q!=j])[:int(g.integers(1,4))]},t0)
        pluck(j,t0+(0 if g.random()<.6 else .2),lambda z:x*((v:=np.clip((z-a)/d,0,1))**2*(3-2*v))+w*np.sin(2*np.pi*f0*(z-t0))*np.clip((z-t0)/.4,0,1),lev(j))
    if kind=='tune':
        t=t0; end=[None]*m
        for q in ([int(q) for q in s] if g.random()<.8 else [int(q) for q in g.permutation(m)]):
            if t>dur-3: break
            goal=float(g.uniform(-3,3)); mid=goal+float(g.uniform(-25,25)) if g.random()<.6 else goal; c0=away(300); one,b=turned(t+g.uniform(.4,1.2),c0,mid,dur-1.5); two,b=turned(b+.2,mid,goal,dur-1); cu=end[q]=lambda z,one=one,two=two,mid=mid:one(z)+two(z)-mid; b+=g.uniform(.3,1); note+=f'{q} from {c0:.0f} c  '
            while t<min(b,dur-.6): pluck(q,t,cu,lev(q,3)); t+=g.uniform(.7,1.8)
            if g.random()<.5: stop(q,t-.05,.05)
        if t<dur-1.5: [pluck(q,t+.2+.012*k,end[q],lev(q,3)) for k,q in enumerate(range(m)) if end[q]]
    if kind=='session':
        def play(q,t,gain,cu=None): stop(q,t-.004,.02); V.append((q,Voice(g,inst,tun[q],tg[q],det[q],n,t,gain,curve=cu)))
        t=t0; run=[int(q) for q in (s if g.random()<.7 else s[::-1])]; k=0; first=True
        while t<dur-1.2-quiet:
            e=g.random()
            if first and e<.6 or e<.14: [play(q,t+x*gap*g.uniform(.7,1.3),lev(q)) for x,q in enumerate(int(q) for q in order)]; t+=gap*m+g.uniform(.8,3)
            elif e<.72: q=run[k%m] if g.random()<.8 else int(g.integers(m)); k+=1; play(q,t,lev(q,8)); t+=g.uniform(.35,2.2)
            elif e<.86:
                q=int(g.integers(m)); a=t+g.uniform(.15,.6); d=g.uniform(.4,2.2); move=float(np.clip(det[q]+float(g.choice([-1,1])*g.uniform(10,80)),*np.clip(room[q],-62,62))-det[q]); play(q,t,lev(q),lambda x,a=a,d=d,move=move:move*((v:=np.clip((x-a)/d,0,1))**2*(3-2*v))); t=a+d+g.uniform(.2,1); det[q]+=move; note+=f'{q} turned {move:.0f} c from {a:.2f} in {d:.2f} s '; play(q,t,lev(q)) if g.random()<.3 and t<dur-1.2 else None; t+=g.uniform(.3,1)
            else: [stop(int(q),t+g.uniform(0,.04),.05) for q in (range(m) if g.random()<.4 else g.choice(m,int(g.integers(1,m)),replace=False))]; t+=g.uniform(.3,1.2)
            first=False
    if kind=='hush':            # the hand stops some of the strings, the others ring on; or one is struck alone after all were stopped
        t=t0; up=[int(q) for q in s]
        while t<dur-1.2:
            e=g.random(); who=up if e<.45 else sorted((int(q) for q in g.choice(m,int(g.integers(1,m)),replace=False)),key=up.index) if e<.65 else [up[0] if g.random()<.4 else up[int(g.integers(m))]]
            for x,q in enumerate(who if g.random()<.8 else who[::-1]): a=t+x*gap*g.uniform(.7,1.3); stop(q,a-.004,.02); V.append((q,Voice(g,inst,tun[q],tg[q],det[q],n,a,lev(q))))
            t+=gap*len(who)+g.uniform(.35,2.2); on=[q for q in up if any(o==q and v.stop is None for o,v in V)]; e=g.random(); k=int(g.integers(1,len(on))) if len(on)>1 else 0
            off=[] if e<.12 else on if e<.27 or not k else on[k:] if e<.67 else on[:k] if e<.77 else [q for q in on if q!=on[0]] if e<.87 else [int(q) for q in g.choice(on,k,replace=False)]
            for q in off: soft=bool(g.random()<.5); stop(q,t+g.uniform(0,.04),.06*10**g.uniform(0,1) if soft else g.uniform(.02,.08),soft)
            t+=g.uniform(.6,4) if len(off)<len(on) else g.uniform(.2,1.2)
    if kind in ('pick','cross'):            # one string after another, and all of them ring on; or one of them is stopped just as another is struck
        t=t0; up=[int(q) for q in s]; beat=g.uniform(.17,.95); note=f'every {beat:.2f} s'
        while t<dur-1.2:
            e=g.random(); who=up if e<.45 else up[::-1] if e<.6 else [up[0]]+[int(q) for q in g.permutation(up[1:])] if e<.85 else [int(q) for q in g.permutation(m)]
            for q in who:
                if t<dur-.6:
                    on=[p for p in up if p!=q and any(o==p and v.stop is None for o,v in V)] if kind=='cross' else []
                    if on and g.random()<.16: stop(on[0] if g.random()<.6 else on[int(g.integers(len(on)))],t-g.uniform(0,.06),g.uniform(.02,.08))
                    stop(q,t-.004,.02); V.append((q,Voice(g,inst,tun[q],tg[q],det[q],n,t,lev(q,6))))
                t+=beat*g.uniform(.9,1.1)
            e=g.random(); t+=0 if e<.4 else g.uniform(.5,3)
            if e>.85: [stop(q,t-.1+g.uniform(0,.04),.05) for q in up]
    if fix:
        fix['end']=list(det)
        if quiet: [stop(int(q),dur-quiet+g.uniform(0,.04),.06) for q in range(m)]
    X=[]
    if g.random()<HOW.strange:
        lo,hi=max(26,min(tun)-14),min(96,max(tun)+16); t=t0 if g.random()<.5 else g.uniform(.6,dur-1)
        for _ in range(int(g.integers(1,4)) if kind!='session' else int(g.integers(3,9))):
            for _ in range(60):
                x=int(g.integers(lo,hi)); f0=float(hz(x)*a4/440*2**(g.uniform(-40,40)/1200))
                if min(abs(1200*np.log2(f0/z)) for z in tg)>150 and fits(inst if inst!='mi' else 'kw',[x]): break
            else: continue
            v=Voice(g,inst if inst!='mi' or SPLIT!='dev' else 'kw',x,f0,0.0,n,t,lev(0,9)); X.append(v); note+=f'stranger {f0:.1f} Hz at {t:.2f} '; t+=g.uniform(0,.04) if g.random()<.5 else g.uniform(.3,1.5)
            if t>dur-.8: break
    K=['white','air','hum','mine'] if kind!='room' else ['mine','hum','air','taps','voice','white']; nk='mine' if inst=='mi' and kind!='room' else K[int(g.integers(len(K)))] if kind!='room' else K[idx%6]
    if fix: nk=fix['nk']; N=fix['noise'][:n]
    else: N=noise(g,n,nk)
    if g.random()<HOW.late: h=noise(g,n,'hum'); z=int(g.uniform(.2,.8)*n); h[:z]=0; q=int(g.uniform(.02,.5)*SR); h[z:z+q]*=np.linspace(0,1,len(h[z:z+q])); N=N+h*db(g.uniform(-6,16)); note+='late hum '
    if g.random()<HOW.swell:
        for q,v in V: z=int(v.at*SR); k=int(g.uniform(.05,.6)*SR); v.y[z:z+k]*=np.linspace(0,1,len(v.y[z:z+k]))**2
        note+='swells '
    top=max([np.sqrt(np.mean(v.y[int(v.at*SR)+960:int(v.at*SR)+9600]**2)) for _,v in V],default=1); HAND=np.zeros(n)
    if HOW.hands and kind!='room':
        BODY[:]=body(g); hit=g.uniform(0,24) if HOW.hard and g.random()<.75 else 0
        on=sorted(v.at for _,v in V); on=[t_ for i,t_ in enumerate(on) if i==0 or t_-on[i-1]>.03]; HAND+=sum((struck(g,n,t_,hit+g.uniform(-6,4)) for t_ in on if g.random()<.85),np.zeros(n)); HAND+=sum((muted(g,n,t_,[float(z) for z in tg[:int(g.integers(3,7))]]) for t_ in (chucks if kind=='play' else ([g.uniform(t0+.8,dur-.4)] if g.random()<.25 else []))),np.zeros(n)); HAND*=top
    level=g.uniform(-38,-22) if inst!='mi' else g.uniform(-42,-35); level,snr=(fix['level'],fix['level']-fix['floor']) if fix else (level,g.uniform(34,52) if nk=='white' else g.uniform(16,40))
    if HOW.phone and kind!='room' and inst!='mi': nk='mine'; N=noise(g,n,nk); snr=g.uniform(8,26)       # a quiet instrument, a telephone, a room
    if inst=='mi': snr=level+55
    if kind=='room': level=g.uniform(-60,-34); top=1; snr=0
    ear=np.random.default_rng(fix['eq']) if fix else g; H=(eq(ear,n)/(1+(g.uniform(90,320)/(np.fft.rfftfreq(n,1/SR)+1e-3))**2)**g.uniform(.5,1.2) if HOW.phone else eq(ear,n)) if ((fix['useeq'] if fix else g.random()<.6) or HOW.phone) and inst!='mi' else None; f=lambda x:np.fft.irfft(np.fft.rfft(x)*H,n) if H is not None else x
    U=m; m=U+len(X); WHO=V+[(U+i,v) for i,v in enumerate(X)]; Y=np.zeros((m,n))
    for q,v in WHO: Y[q,:len(v.y)]+=v.y
    for q in range(m): Y[q]=f(Y[q])*db(level)/top
    N=N*db(level-snr)+f(HAND)*db(level)/top
    if HOW.knocks and kind!='room': N=N+knocks(g,n); note+='knocks '
    if HOW.knocks or HOW.hard: cut=(Y.sum(0)+N).clip(-1,1)-(Y.sum(0)+N); N=N+cut        # what a microphone cuts off hides tones like any other noise
    mix=Y.sum(0)+N; G=np.arange(0,n,HOP); T=len(G); Z=np.zeros((m,T)); S=np.zeros((m,T),np.int16); OW=np.zeros((m,T),np.int16); c=np.cumsum(np.concatenate([np.zeros((m,1)),Y**2],1),1); cn=np.sqrt(np.mean(N**2)); a,b=np.maximum(0,G-960),np.minimum(n,G+960); L=10*np.log10((c[:,b]-c[:,a])/(b-a)+1e-14)
    for q,v in WHO: on=np.flatnonzero(v.hz>0); Z[q][on]=v.hz[on]
    for q in range(m): Z[q][L[q]<max(-120,level-62)]=0        # far below everything: silent
    W=16384; w=np.hanning(W); bn=SR/32768; F=int(5200/bn)
    for k in range(0,T,5):
        e=min(n,G[k]+960); s0=e-W
        if s0<0: continue
        R=np.fft.rfft(mix[s0:e]*w,32768)[:F]; nz=np.abs(np.fft.rfft(N[s0:e]*w,32768)[:F]); z=F//24; nn=np.repeat(np.median(nz[:24*z].reshape(24,z),1),z); nn=np.concatenate([nn,np.full(F-len(nn),nn[-1])]); big=np.abs(R).max()
        # what lies within 40 cents is one tone to the ear: together against the rest
        up=sorted((float(Z[q,k]),q) for q in range(m) if Z[q,k]>0); grp={}; heads=[]
        for i,(z,q) in enumerate(up):
            if i==0 or 1200*np.log2(z/up[i-1][0])>40: heads.append(q)
            grp[q]=heads[-1]
        for h in heads:
            mem=[q for q in grp if grp[q]==h]
            A=np.fft.rfft(sum(Y[q,s0:e] for q in mem)*w,32768)[:F]; M=np.abs(A); rest=np.abs(R-A); pk=np.nonzero((M[1:-1]>M[:-2])&(M[1:-1]>=M[2:])&(M[1:-1]>1.4*rest[1:-1])&(M[1:-1]>4*nn[1:-1])&(M[1:-1]>.006*big))[0]+1; pk=pk[np.argsort(-M[pk])]; keep=[]
            for x in pk:
                if all(abs(x-y)>12 for y in keep): keep.append(x)
                if len(keep)>=12: break
            others=np.array([Z[q,k] for q in grp if grp[q]!=h]); fr=np.array(keep)*bn; free=np.ones(len(keep),bool)
            for o in others: hh=np.maximum(1,np.round(fr/o)); free&=np.abs(fr-hh*o)>np.maximum(4.0,fr*.0058)
            cnt=len(keep); own=int(free.sum())
            if cnt==1 and M[keep[0]]>4*rest[keep[0]] and M[keep[0]]>15*nn[keep[0]]: cnt=2
            if own==1 and M[keep[int(np.argmax(free))]]>4*rest[keep[int(np.argmax(free))]] and M[keep[int(np.argmax(free))]]>15*nn[keep[int(np.argmax(free))]]: own=2
            for q in mem:
                if Z[q,k]>0: S[q,k:k+5]=cnt; OW[q,k:k+5]=own
    if HOW.cut and V:       # listening begins in the middle
        k=int((min(v.at for _,v in V)+g.uniform(.3,1.5))*SR)//HOP; mix=mix[k*HOP:]; Z,S,OW,L=(x[:,k:] for x in (Z,S,OW,L)); c=k*HOP/SR; WHO=[(q,v) for q,v in WHO if v.stop is None or v.stop>c+.02]; note+=f'cut {c:.2f} '
        for _,v in WHO: v.info.update(src='found' if v.at<c else v.info['src'],at=round(v.at-c,4),stop=None if v.stop is None else round(v.stop-c,4))
    strong=int(g.random()<.5); i=f'{kind}_{fam}_{inst}_{idx}'; info=dict(id=i,kind=kind,family=fam,inst=inst,tuning=[int(x) for x in tun],targets=[round(float(x),4) for x in tg],strings=U,rows=m,group=[int(np.nonzero(np.abs(1200*np.log2(tg/tg[q]))<1)[0][0]) for q in range(U)],how=how,noise=nk,snr=round(float(snr),1),level=round(float(level),1),room=round(20*np.log10(cn+1e-9),1),strong=strong,note=note,voices=[dict(q=int(q),**v.info) for q,v in WHO])
    return info,mix.clip(-1,1).astype('<f4').tobytes(),dict(hz=Z.astype(np.float32),level=L.astype(np.float32),seen=S,own=OW)

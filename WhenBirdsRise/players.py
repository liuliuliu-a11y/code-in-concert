"""Small acoustic ensemble player. Original CC0 recordings, each articulated independently.
The recording at an attack and the one under a legato slur have different entry points.
The movement keeps the timing of the score, without hard quantisation.
"""
from functools import lru_cache
from collections import defaultdict, Counter
from pathlib import Path
import json, math, re, zlib, random
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import gaussian_filter1d
import soxr
from conductor import NAMES,ROOT,BUILD,SR,PAN,GM,clamp
from inspect_bank import SUS, DRUM
def db(x):return 10**(x/20.)
def rms(y):return float(np.sqrt(np.mean(np.square(y,dtype='f'),dtype='d')))
def filt(y,freq,mode='highpass',order=2):
    sos=signal.butter(order,freq,btype=mode,fs=SR,output='sos')
    return signal.sosfilt(sos,y,axis=0).astype('f')
def band(y,freq,q,d):
    a=10**(d/40);w=2*np.pi*freq/SR;al=np.sin(w)/(2*q);c=-2*np.cos(w)
    return signal.lfilter([1+al*a,c,1-al*a],[1+al/a,c,1-al/a],y,axis=0).astype('f')

BANKS={'cl':'cla','fl':'flt','cb':'db','vn':'vl','va':'va','vc':'cello','sv':'solo','hn':'hrn','hp':'hpn',
       'gl':'glk','fr':'frame','cy':'cym','bd':'big','sh':'shk','tb':'tamb'}
SHORT={'sv':'svs','cl':'clt','fl':'fls','vn':'vs','va':'vas','vc':'csp','cb':'dpz'}
PIZZ={'vn':'vpz','cb':'dpz','vc':'cpz'}
WIDTH={'cl':.20,'fl':.16,'vc':.47,'cb':.18,'va':.42,'vn':.54,'hn':.21,'sv':.26,'hp':.45,'gl':.34,
       'cy':.76,'bd':.44,'tb':.24,'sh':.24,'fr':.21}
HP={'cl':100,'fl':178,'hn':70,'cb':28,'vc':49,'va':92,'vn':131,'hp':50,'gl':250,'bd':24,
     'cy':173,'fr':58,'tb':230,'sh':390,'sv':135}
# Relative level at the same written dynamic. Short strokes use transient-aware scaling.
BAL={'cla':-.42,'clt':.18,'flt':-2.84,'fln':-2.,'flx':-3.32,'fls':-.9,'cello':.62,'va':-.98,'vl':-1.57,'vt':-1.0,'db':1.83,
     'hpn':.95,'hrn':.1,'glk':-1.1,'cpz':2.45,'dpz':3.72,'vpz':1.9,'vas':1.3,'csp':2.52,'vs':.82,'solo':-1.1,'svs':.7,
     'frame':2.96,'cym':-.5,'shk':-.58,'big':5.36,'tamb':-.52}
FILTER={'cl':[(1330,.95,-1.65),(3560,1.,-1.75)],'fl':[(2580,1.,-1.2),(6200,.8,-1.2)],'vc':[(237,1.,-1.6),(840,1.,.95)],
 'vn':[(2830,1.15,-2.82),(610,.6,.58)],'va':[(291,.95,-1.3)],'hp':[(197,1.,-1.6),(3050,.7,.6)],'cb':[(165,1.,-2.)],
 'hn':[(371,.8,-1.25)],'sv':[(3400,.92,-1.96)],'gl':[(4700,.67,-1.22)],'fr':[(503,.72,-2.2)],'bd':[(112,.85,-1.8)]}

def make_catalog():
    ins=json.loads((ROOT/'tmp/diagnose.json').read_text('utf8'))
    rows=[]
    for obj in ins:
        x=obj.copy(); typ=x['id']
        if typ not in DRUM:
            # The original VSCO instruments use two different octave conventions.
            if typ in ['hpn','solo','glk']:
                x['root']-=12 if typ in ['hpn','solo'] else (12 if x['best']==x['root']-12 else 0)
                x['cents']=x['octcents']
            if typ=='cla' and x['root']>=90:continue
            if typ=='cello' and x['root']==40 and x['v']==1:continue
            if typ=='vl' and x['root']==59:continue
            if typ=='dpz' and abs(x['cents'])>38:continue
            # Mistuning larger than half a semitone is an outlier, not vibrato.
            if abs(x['cents'])>46:continue
        rows.append(x)
    (ROOT/'catalog.json').write_text(json.dumps(rows,indent=1),'utf8')
    print('catalog',len(rows))
def read_catalog():
    library=defaultdict(list)
    for entry in json.loads((ROOT/'catalog.json').read_text('utf8')):
        library[entry['id']].append(entry)
    return library

def pick(n,group,table,counters):
    arr=table[group]
    if group in DRUM:
        a=n.art; v=n.v
        if group=='frame':
            flag={'L':'HDrumL_Hit_','H':'HDrumS_Hit_','x':'HDrumL_HitMuted','X':'HDrumS_HitMuted'}[a]
            layer=2 if v<85 else 3
            arr=[r for r in arr if flag in r['file'] and r['v']==layer]
        if group=='cym':
            tag='cresc_1.5s' if a=='w' else 'cresc_2s' if a=='W' else ('hit_f1' if v>=96 else 'hit_mp1' if v>=78 else 'hit_pp1')
            arr=[r for r in arr if tag in r['file']]
        if group=='big':
            layer=2 if v<62 else 3 if v<80 else 5 if v<102 else 7
            arr=[r for r in arr if r['v']==layer]
        if group=='tamb':
            arr=[r for r in arr if ('Roll' if a=='r' else 'Hit') in r['file'] and r['v']==(1 if v<80 else 2)]
        if group=='shk':
            typ=('Low' if v<81 else 'High')+'Faster_'+('Down' if a=='S' else 'Up')
            arr=[r for r in arr if typ in r['file']]
        assert arr,(group,a,v)
        select=(group,a,v//24)
    else:
        v=n.v
        level=1 if v<78 else 2
        if group in ('db','cello','dpz'):level=1 if v<80 else 3
        if group=='hrn':level=1 if v<62 else 2 if v<88 else 3
        if group=='glk':level=1 if v<91 else 2
        if group=='cla':level=1 if v<73 else 2
        if group=='solo':level=1 if v<88 else 2
        # Prefer authentic pitch to a distant velocity layer.
        cost=lambda r:abs(r['root']-n.p)+.27*abs(level-r['v'])
        m=min(cost(r) for r in arr)
        arr=[r for r in arr if abs(cost(r)-m)<.001]
        select=(group,arr[0]['root'],level)
    idx=counters[select]%len(arr);counters[select]+=1
    return arr[idx]

@lru_cache(maxsize=200)
def audiofile(name):
    y,fs=sf.read(ROOT/'assets'/name,always_2d=True,dtype='float32')
    if y.shape[1]==1:y=np.repeat(y,2,axis=1)
    if fs!=SR:y=soxr.resample(y,fs,SR,quality='HQ')
    return y

def expressive_sample(y,u):
    # Four-point interpolation of an inertial pitch transition and tuning drift.
    i=u.astype('i');f=(u-i).astype('f')[:,None]
    a=y[i-1];b=y[i];c=y[i+1];d=y[i+2]
    return b+.5*f*((c-a)+f*((2*a-5*b+4*c-d)+f*(3*b-3*c+d-a)))
def audio_bus(y,w):
    # Keep a stable centre image even for out-of-phase close-mic stereo pairs.
    mid=.5*(y[:,0]+y[:,1]);side=.5*(y[:,0]-y[:,1])
    a=rms(mid);b=rms(side)
    if a<.83*b:mid=.84*y[:,0]+.16*y[:,1];a=rms(mid)
    side=side*WIDTH[w]*min(1.,a/max(b,1e-7))
    return np.column_stack([mid+side,mid-side]).astype('f')

def legato(n,r,group,tune,prev,rng):
    # True sustaining waveforms. Release timing is much shorter at an internal slur.
    y=audiofile(r['file'])
    strings=group in ('cello','va','vl','solo','db','vt')
    a=n.sec; joined=n.link and prev is not None
    ramp= .127 if strings else .081 if group=='hrn' else .059
    if joined:ramp=.087 if strings else .044
    ramp=min(a*.46,ramp)
    pre=ramp*.52
    tail=(.058 if strings else .028) if n.thru else min(a*.47,.206 if strings else .117)
    if '>' in n.shape and not n.thru:tail+=.068
    # Find a stable portion of a long bow, so a pp attack never lags the beat.
    begin=r['on']
    if strings:
        begin=max(begin+.028,min(r['a2']*.79,begin+.42))
    else:begin=max(begin*.72,begin-.045)
    if joined:begin=max(r['a2']+.065,begin+.17)+rng.uniform(.06,.413)
    if a<.28:begin=max(r['a2']+.03,begin)
    total=pre+a+tail
    begin=min(begin,r['sec']-total*tune-.19)
    begin=max(.004,begin)
    span=min(round(total*SR),int((len(y)-12-begin*SR)/tune*.993))
    if span<1:raise RuntimeError(r['file'])
    time=np.arange(span,dtype='f')/SR
    cents=np.full(span,rng.uniform(-1.4,1.35),dtype='f')
    if joined:
        dist=clamp(prev.p-n.p,-5,5)
        curve=(20.5 if strings else 11.0)*dist
        cents+=curve*np.exp(-time/(.026 if strings else .012))
    else:cents-=rng.uniform(3.2,10.8)*np.exp(-time/.046)
    if group in ('cla','hrn','fln'):
        cents+=np.sin((2*math.pi*rng.uniform(4.6,5.26))*time+rng.uniform(0,6))*(2.1 if group=='cla' else 3.9)*np.clip((time-.108)*3.2,0.,1.)
    u=begin*SR+np.cumsum(tune*np.exp2(cents/1200.),dtype='d')
    u=np.clip(u,2,len(y)-3.1)
    out=expressive_sample(y,u)
    out=audio_bus(out,n.who)
    # Retain bow grain, reed noise and vibrato while evening only slow level drift.
    div=240; pad=(-len(out))%div
    env=np.sqrt(np.mean(np.pad(out,((0,pad),(0,0)),mode='edge').reshape(-1,div,2)**2,axis=(1,2)))
    env=gaussian_filter1d(env,6.4,mode='nearest')
    amt=np.maximum(.30*np.percentile(env,68),env)
    out*=np.interp(time,(np.arange(len(env))+.5)*div/SR,(np.maximum(amt,1e-6)/np.median(amt))**-.56)[:,None]
    ref=max(1.e-6,rms(out))
    # Phrase pressure. Leave a little air between repeated tongued notes.
    ratio=np.clip(time/max(.045,total),0.,1.)
    env=np.sin(math.pi*.5*np.minimum(1.,time/ramp))**1.42
    env*=np.sin(math.pi*.5*np.clip((len(time)/SR-time)/max(.006,tail*1.33),0.,1.))**1.48
    contour=np.sin(np.pi*ratio)*(.094 if joined else .153)
    if '<' in n.shape:contour+=.53*(ratio-.46)
    if '>' in n.shape:contour+=.65*(.31-ratio)
    if '!' in n.shape:contour+=.163*np.exp(-time/.125)
    if a>1.0 and '>' not in n.shape:contour-=.11*np.clip((ratio-.60)*2.5,0,1)
    out*=((1.+contour)*env/ref)[:,None]
    return out,pre

def plucked(n,r,group,tune,rng):
    percussive=group in DRUM
    roll=n.art in ('w','W','r')
    y=audiofile(r['file'])
    if percussive:
        tune=1. if roll else rng.uniform(.971,1.03)
    before=.011 if percussive or group in ('hpn','glk','cpz','dpz','vpz') else .028
    t0=max(0,r['on']-before*tune)
    pre=min(before,r['on']/tune)
    if roll:
        t0=0.;pre=0.
        if group=='cym':
            # Match the apex of the real crescendo to the following downbeat.
            tune=clamp(r['peak']/max(.25,n.sec),.70,1.35)
    if group=='hpn':
        span=min(4.5,max(.43,n.sec)+(1.7 if n.p<=65 else 1.01))
        if n.b>=92:span=min(5.75,n.sec+2.1)
    elif group=='glk':span=2.8
    elif group in ('cpz','dpz','vpz'):span=min(2.1,n.sec+.53)
    elif group in ('csp','vs','vas','clt','fls','svs'):span=min(.82,n.sec+.21)
    elif group=='cym':span=6.2
    elif group=='big':span=3.1
    else:span=n.sec+.28 if roll else .87
    length=round((span+pre)*tune*SR)
    a=max(0,round(t0*SR))
    part=y[a:a+length]
    out=soxr.resample(part,SR,SR/tune,quality='HQ') if abs(tune-1)>.00001 else part.copy()
    out=audio_bus(out,n.who)
    time=np.arange(len(out),dtype='f')/SR
    ref_t=.075 if group not in ('hpn','glk','cpz','dpz','big') else .156
    win=max(1,int(ref_t*SR))
    power=np.mean(out**2,axis=1,dtype='d')
    cs=np.cumsum(np.r_[0.,power])
    ref=max(.00001,math.sqrt(np.max(cs[win:]-cs[:-win])/win)) if len(out)>win else max(.00001,rms(out))
    f_in=.0021 if not roll else .069
    f_out=min(len(out)/SR*.44,.61 if group in ('hpn','cy','glk','big','cym') else .219 if group in ('dpz','cpz') else .086)
    envelope=np.sin(np.minimum(time/f_in,1.)*np.pi*.5)**2
    envelope*=np.sin(np.minimum((len(out)/SR-time)/f_out,1.)*np.pi*.5)**2
    if group in ('csp','vs','vas','clt','fls','svs'):
        envelope*=np.exp(-np.maximum(0,time-max(n.sec,.117))/.062)
    if group=='hpn' and n.b<92:
        envelope*=np.exp(-np.maximum(0,time-n.sec-.097)/(.78 if n.p<63 else .59))
    if group in ('cpz','dpz','vpz'):
        envelope*=np.exp(-np.maximum(0,time-n.sec)/.21)
    out*=(envelope/ref)[:,None]
    return out,pre

def track(sc,w,table,begin=0,end=None,manifest=None):
    if end is None:end=sc.clock.total
    frames=round((end-begin)*SR)
    music=np.zeros((frames,2),'f');counters=Counter()
    prev=None
    for i,n in enumerate(sc.ev):
        if n.who!=w:continue
        group=BANKS[w]
        if n.art=='short':group=SHORT[w]
        if n.art=='pizz':group=PIZZ[w]
        if n.art=='trem':group='vt'
        if group=='flt' and n.sec>1.02 and n.v>74 and 'flx' in table:group='flx'
        if group=='flt' and n.sec<.38 and 'fln' in table:group='fln'
        r=pick(n,group,table,counters)
        if manifest is not None:manifest.append((i,r['file']))
        if n.t+n.sec+5<begin or n.t>end+.3:prev=n;continue
        rng=random.Random(40491+i*71)
        tuning=.0 if group in DRUM else r['cents']*.88
        tune=1. if group in DRUM else 2**((n.p-r['root']-tuning*.01)/12)
        if group in SUS:signal2d,pre=legato(n,r,group,tune,prev,rng)
        else:signal2d,pre=plucked(n,r,group,tune,rng)
        prev=n
        offset=round((n.t-begin-pre)*SR)
        left=max(0,offset);right=min(frames,offset+len(signal2d))
        if left>=right:continue
        # Perceived equalisation for high treble and low strings.
        colour=-max(0,n.p-76)*.125 if w in GM else 0.
        if w=='vc' and n.p<50:colour-=.74
        if w=='cb' and n.p<37:colour+=.77
        if w=='cl' and n.p<62:colour+=.67
        if w=='fl' and n.p>84:colour-=.75
        if 12<=n.b<19 and w in ('cl','fl'):
            colour-=1.9 if n.x<3.5 else .58
        if w=='vn' and n.p>=79:colour-=.68
        if w=='cl' and n.b==0 and n.x==0:colour-=.69
        if w=='hn' and n.b in (40,41,42,43):colour+=.82
        vol=.062*db((n.v-78)*.182+n.gain+BAL[group]+colour)
        music[left:right]+=signal2d[left-offset:right-offset]*vol
    music=filt(music,HP[w])
    for eq in FILTER.get(w,[]):music=band(music,*eq)
    # Equal-power panning after per-instrument width alignment.
    angle=(1+PAN[w])*np.pi/4
    music*=np.array([math.cos(angle),math.sin(angle)],'f')*math.sqrt(2)
    return music
if __name__=='__main__':make_catalog()

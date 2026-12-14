"""Stereo grand. Key release, damper lift and room decay use distinct clocks."""
import json, math, os, shutil, subprocess
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal
from score import ROOT, BUILD
from fetch import name, BANK, LAYERS

RATE=48000
def db(x):return 10**(x/20)
def rms(a):return np.sqrt(np.mean(a*a))
def tone(x,hz,kind,order=2):
    return signal.sosfilt(signal.butter(order,hz,fs=RATE,btype=kind,output='sos'),x,axis=0).astype('f')

@lru_cache(maxsize=110)
def sample(key,layer):
    p=round(key/3)*3
    a,fs=sf.read(BANK/name(p,layer),dtype='float32',always_2d=True)
    assert fs==RATE and a.shape[1]==2
    # Preserve ~3 ms of the hammer before the leading edge.
    lead=np.flatnonzero(np.max(abs(a[:6500]),axis=1)>.028*np.max(abs(a[:16500])))
    a=a[max(0,int(lead[0])-150):] if len(lead) else a
    if key!=p:
        ratio=Fraction(2**((p-key)/12)).limit_denominator(500)
        a=signal.resample_poly(a,ratio.numerator,ratio.denominator,axis=0)
    a[:128]*=np.linspace(0,1,128)[:,None]
    a[-2000:]*=np.linspace(1,0,2000)[:,None]
    # Standardize the first part of the decay; velocity controls both colour and level.
    a*=.09/rms(a[:15840])
    return a

def render_keys(notes,pedal,size):
    out=np.zeros((size,2),dtype='f')
    lifts=[t for t,on in pedal if not on]+[size/RATE]
    for i,n in enumerate(notes):
        v,m,t=n.v,n.m,n.t
        layer=LAYERS[np.argmin(abs(np.array([30,41,50,61,77,94,111])-v))]
        start=round(t*RATE)
        stop=next(z for z in lifts if z>=n.up-.008)
        restrike=next((p.t for p in notes[i+1:] if p.m==m),1000)
        if m>=84: stop=min(t+3.9,size/RATE)
        stop=min(stop,restrike+.025)
        tau=.099+.107*np.clip((74-m)/46,0.,1.)
        if restrike<=stop:tau=.095
        src=sample(m,layer)
        cut=min(size-start,len(src),int((stop-t+tau*8)*RATE))
        amp=(v/65)**1.58
        # balance low close-mic resonance against the singing upper register
        amp*=db(np.interp(m,[28,40,52,60,74,88],[-2.1,-1.3,-.7,0,1.05,.3]))
        if n.hand==0 and n.bar not in (54,55):amp*=.88
        window=np.arange(cut,dtype='f')/RATE
        env=np.exp(-np.maximum(0,window-(stop-t))/tau)*amp
        out[start:start+cut]+=src[:cut]*env[:,None]
    out=tone(out,31,'highpass')
    # Reduce the low-frequency side signal, keep high strings in stereo.
    mid=out.mean(axis=1)
    side=(out[:,0]-out[:,1])*.5
    side=.80*side-.38*tone(side,134,'lowpass')
    out[:,0]=mid+side;out[:,1]=mid-side
    out=.77*out+.23*tone(out,4200,'lowpass')
    # A light touch of tape saturation, no lookahead or resynchronization.
    peak=np.max(abs(out)); print('Piano before trim',round(float(peak),3),flush=True)
    return np.tanh(out*(1.30/peak)).astype('f')

def room(dry):
    """Decorrelated room pair. Direct arrivals are handled by the close microphones."""
    rng=np.random.default_rng(1704)
    wet=np.zeros_like(dry)
    for c in (0,1):
        tim=np.arange(int(3.8*RATE))/RATE
        r=rng.normal(0,1,len(tim))
        r=tone(tone(r,170,'highpass'),7500,'lowpass')
        h=(.79*r*np.exp(-tim*6.91/2.65)+.43*tone(r,2100,'lowpass')*np.exp(-tim*6.91/3.35))
        h*=np.clip((tim-.028-c*.002)/.052,0,1)
        h/=np.linalg.norm(h)
        for delay,level in [(21,.42),(29,.31),(47,-.26),(63,.19),(84,.14)]:
            h[int((delay+rng.uniform(-4,4))*.001*RATE)]+=level
        wet[:,c]=signal.oaconvolve(.70*dry[:,c]+.30*dry[:,1-c],h.astype('f'))[:len(dry)]
    wet*=.226*rms(dry)/rms(wet)
    return wet

def render(data,local=False):
    frames=int(round(RATE*data[3]))
    dry=render_keys(data[0],data[2],frames)
    wet=room(dry)
    for a in (dry,wet):a[-int(RATE*1.48):]*=(.5+.5*np.cos(np.linspace(0,math.pi,int(1.48*RATE))))[:,None]
    for fn,x in [('keys',dry),('hall',wet)]:sf.write(BUILD/(fn+'.wav'),x,RATE,subtype='PCM_24')
    mixed=BUILD/'BorrowedHands.wav'
    route=Path(os.getenv('ANYAUDIO_CLI','tools/anyaudio.mjs'))
    opt=dict(tracks=[dict(path='build/keys.wav',role='music'),dict(path='build/hall.wav',role='ambience')],
             sampleRate=RATE,output='build/BorrowedHands.wav',masterPeakDb=-1.65,ducking=False,durationSec=data[3])
    (BUILD/'mix.json').write_text(json.dumps(opt,indent=2),encoding='utf8')
    if not local and route.is_file() and shutil.which('node'):
        subprocess.run(['node',str(route),'mix','--workspace',str(ROOT),'--input','build/mix.json','--overwrite'],cwd=ROOT,check=True)
    else:
        print('Standalone PCM summation and peak trim')
        x=dry+wet
        sf.write(mixed,x*db(-1.65)/np.max(abs(x)),RATE,subtype='PCM_16')
    print(sf.info(mixed),flush=True)
    assert sf.info(mixed).frames==frames
    return mixed

if __name__=='__main__':
    from score import make
    render(make())


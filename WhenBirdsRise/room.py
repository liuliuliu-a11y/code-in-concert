"""A shared early reflection field and a diffuse hall for all the players."""
import numpy as np, soundfile as sf
from scipy import signal
from players import SR,db,rms,filt,band
SEND={'cl':.81,'fl':.92,'vc':.82,'vn':.89,'va':.93,'cb':.63,'hp':.84,'sv':.88,'hn':1.13,'gl':1.09,'fr':.68,'sh':.51,'cy':.81,'bd':.78,'tb':.61}
def hall(bus,ratio=.301):
    # A different stage-side reflection path for each microphone. Maintain early stereo cues,
    # slightly longer low-mid decay and progressively more high-frequency air absorption.
    dry=bus
    n=int(3.28*SR)
    tm=np.arange(n)/SR
    wet=np.zeros_like(bus)
    rng=np.random.default_rng(8719)
    for ch in (0,1):
        a=.63*bus[:,ch]+.37*bus[:,1-ch]
        noise=rng.normal(0,1,n)
        noise=filt(noise,132)
        hi=filt(noise,8200,'lowpass')
        mid=filt(noise,2810,'lowpass')
        h=(.58*hi*np.exp(-tm*6.91/1.48)+.81*mid*np.exp(-tm*6.91/2.55))
        h*=np.clip((tm-.02-ch*.003)/.048,0,1)
        h/=np.linalg.norm(h)
        for delay,g in [(15,.42),(23,-.28),(32,.29),(42,.21),(57,-.21),(65,.16),(87,.14)]:
            h[round((delay+rng.uniform(-3.3,3.3))*SR/1000.)]+=g
        wet[:,ch]=signal.oaconvolve(a,h.astype('f'),mode='full')[:len(bus)]
    wet=band(filt(wet,99),357,.92,-1.51)
    wet*=ratio*rms(dry)/max(rms(wet),1e-7)
    return wet
def ambience(d):
    bus=sum(x*SEND[w] for w,x in d.items())
    return hall(bus)
if __name__=='__main__':
    from conductor import ROOT
    path=ROOT/'tmp/rehearse'
    d={f.stem:sf.read(f,dtype='float32')[0] for f in path.glob('*.wav')}
    wet=ambience(d);z=sum(d.values())+wet
    z=z*.87/np.max(abs(z))
    sf.write(ROOT/'tmp/try.wav',z,SR,subtype='PCM_24')

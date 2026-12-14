"""Short term and sectional quality checks for the repertoire."""
import json,sys,subprocess
from pathlib import Path
import soundfile as sf, numpy as np
from scipy import signal
import pyloudnorm as pyln
from conductor import ROOT,BUILD,Time,PLAN,SR

def db(x):return 20*np.log10(np.maximum(x,1e-10))
def run(fn):
    (ROOT/'tmp').mkdir(exist_ok=True)
    x,sr=sf.read(fn,dtype='float32')
    clock=Time()
    meter=pyln.Meter(sr)
    results=[]
    def measure(name,start,stop):
        seg=x[round(start*sr):round(stop*sr)]
        peak=round(float(db(abs(seg).max())),2)
        pk_time=float(start+np.argmax(abs(seg).max(axis=1))/sr)
        corr=np.corrcoef(seg.T)[0,1]
        mono=seg.mean(axis=1)
        monochange=db(np.sqrt(np.mean(mono**2)/np.mean(seg**2)))
        freq,power=signal.welch(mono,sr,nperseg=8192)
        def band(l,h):
            return float(round(10*np.log10((power[(freq>l)&(freq<=h)].sum()+1.e-13)/power.sum()),1))
        comp=[band(l,h) for l,h in [(0,55),(55,125),(125,300),(300,650),(650,1400),(1400,3500),(3500,7900),(7900,20000)]]
        obj=dict(name=name,start=round(start,3),end=round(stop,3),lufs=round(float(meter.integrated_loudness(seg)),2),
             peak=peak,peakTime=round(pk_time,3),correlation=round(float(corr),3),mono=round(float(monochange),2),bins=comp)
        print(name,'LUFS',obj['lufs'],'peak',peak,'at',obj['peakTime'],'corr',obj['correlation'],'mono',obj['mono'],comp,flush=True)
        results.append(obj)
    for i,(b,name,*_) in enumerate(PLAN):
        measure(name,clock.time(b),clock.time(PLAN[i+1][0]) if i+1<len(PLAN) else len(x)/sr)
    measure('total',0,len(x)/sr)
    (ROOT/'tmp'/(Path(fn).stem+'_levels.json')).write_text(json.dumps(results,indent=1,ensure_ascii=False),'utf8')
if __name__=='__main__':run(sys.argv[1])

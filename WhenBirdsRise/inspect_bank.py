"""Audit tuning and attack delay of each CC0 source. Read only, local."""
from pathlib import Path
import re, json, argparse, math
from collections import defaultdict, Counter
import numpy as np
import soundfile as sf
from scipy.signal import find_peaks
from concurrent.futures import ThreadPoolExecutor
from acquire import ROOT, ASSETS
DRUM={'frame','big','shk','cym','tamb'}
SUS={'cla','flt','fln','flx','solo','hrn','va','vl','db','cello','vt'}
def pitch(n):
    return 'C D EF G A B'.index(n[0])+n.count('#')-n.count('b')+12*(int(n[-1])+1)
def describe(row):
    filename=ASSETS/row['file']; key=row['id'];name=filename.stem
    if not filename.is_file():return None
    info=sf.info(filename); sr=info.samplerate
    audio,rate=sf.read(filename,frames=round(3.6*sr),dtype='float32',always_2d=True)
    total=info.frames/sr
    size=round(sr/200)
    energy=np.mean(audio[:len(audio)//size*size].reshape(-1,size,info.channels)**2,axis=(1,2))**.5
    ref=np.percentile(energy,71) if key in SUS else energy.max()
    peak=energy.max(); a0=int(np.argmax(energy>.10*ref))/200
    a1=int(np.argmax(energy>.46*ref))/200
    a2=int(np.argmax(energy>.83*ref))/200
    p0=int(np.argmax(energy))/200
    vel=re.search(r'_v(\d+)',name)
    layer=int(vel[1]) if vel else (1 if ('_p.' in filename.name or 'soft_' in name) else 2)
    d={'id':key,'file':row['file'],'v':layer,'rr':int(rr[1]) if (rr:=re.search(r'rr([0-9])',name,re.I)) else 1,
       'sec':round(total,5),'a0':a0,'on':a1,'a2':a2,'peak':p0,'rms':round(float(20*np.log10(max(ref,1e-8))),1)}
    if key in DRUM:return d
    m=re.search(r'_([A-G]#?[0-9])(?:_|$)',name)
    assert m,name
    expect=pitch(m[1])+12
    st=int(sr*(a1+.085)) if key in SUS else int(sr*max(0,a0-.016))
    segment=audio[st:st+int(sr*(2.2 if key in SUS else .77))]
    count=1<<(max(16384,len(segment)*3)-1).bit_length()
    amp=np.sqrt(np.sum(abs(np.fft.rfft(segment*np.hanning(len(segment))[:,None],axis=0,n=count))**2,axis=1))
    ids,_=find_peaks(amp,distance=max(1,int(count/sr*21)))
    ids=ids[amp[ids]>amp.max()*.017]
    ids=ids[np.argsort(amp[ids])[::-1]][:26]
    peaks=np.array(ids*sr/count)
    pk=amp[ids]/amp.max()
    fund=440*2**((expect-69)/12)
    # Look for a joint fit across the harmonics. Do not assume the fundamental is strongest.
    def match(base):
        ks=np.arange(1,11)
        distances=np.linspace(-80,80,321)
        f=base*2**(distances[:,None]/1200)*ks[None,:]
        strength=np.interp(f.flatten()*count/sr,np.arange(len(amp)),amp).reshape(f.shape)/amp.max()
        good=np.sum(strength/ks[None,:]**.53,axis=1)
        best=int(np.argmax(good))
        return round(float(good[best]),3),float(distances[best])
    choices=[match(fund*x) for x in (.5,1,2)]
    d['root']=expect
    d['cents']=choices[1][1]
    d['match']=choices[1][0]
    d['best']=expect+12*(int(np.argmax([a[0] for a in choices]))-1)
    d['octcents']=choices[(d['best']-expect)//12+1][1]
    d['dom']=round(float(69+12*np.log2(peaks[0]/440)),1)
    return d

if __name__=='__main__':
    rows=json.loads((ROOT/'bank.json').read_text('utf8'))
    out=ROOT/'tmp/diagnose.json'
    out.parent.mkdir(exist_ok=True)
    cache={a['file']:a for a in json.loads(out.read_text('utf8'))} if out.exists() else {}
    def audit(r):
        return cache[r['file']] if r['file'] in cache else describe(r)
    with ThreadPoolExecutor(max_workers=5) as pool:
        records=[x for x in pool.map(audit,rows) if x]
    out.write_text(json.dumps(records,indent=1),'utf8')
    print('Analyzed',len(records))
    for key in dict.fromkeys(v['id'] for v in records):
        r=[v for v in records if v['id']==key]
        if key in DRUM:continue
        wrong=[x for x in r if abs(x['octcents'])>37 or x['root']!=x['best'] or x['match']<.15]
        print(key,len(r),'pitch',min(x['root'] for x in r),max(x['root'] for x in r),
          'med.cents',np.median([v['cents'] for v in r]), 'octave offsets',dict(Counter(v['best']-v['root'] for v in r)),
          'attack ms',int(1000*np.median([v['on'] for v in r])),'flag',len(wrong))
        for v in wrong[:3]:print(' ',v['file'],v['root'],v['dom'],v['best'],v['cents'],v['octcents'])

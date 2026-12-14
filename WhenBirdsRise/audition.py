from music import make
from players import *
from room import ambience
import time
from concurrent.futures import ThreadPoolExecutor
import sys
import pyloudnorm as pyln

def play(path,start,stop):
    sc=make()
    a=max(0,sc.clock.time(start)-.66)
    z=min(sc.clock.total,sc.clock.time(stop)+1.83) if stop<len(sc.clock.sign) else sc.clock.total
    folder=ROOT/'tmp'/path
    folder.mkdir(parents=True,exist_ok=True)
    table=read_catalog()
    def render(w):
        if not any(n.who==w and a-4<n.t<z+.2 for n in sc.ev):return w,None
        y=track(sc,w,table,a,z)
        if np.max(abs(y))>1.e-5:
            sf.write(folder/(w+'.wav'),y,SR,subtype='FLOAT')
            return w,y
        return w,None
    with ThreadPoolExecutor(max_workers=4) as pool:
        stems={w:y for w,y in pool.map(render,list(NAMES)) if y is not None}
    wet=ambience(stems)
    y=sum(stems.values())+wet
    level=pyln.Meter(SR).integrated_loudness(y)
    factor=min(.838/np.max(abs(y)),db(-16.8-level))
    sf.write(ROOT/'tmp'/(path+'.wav'),y*factor,SR,subtype='PCM_24')
    print(start,stop,a,z,round(level+20*np.log10(factor),1),'LUFS')
    print({w:round(20*np.log10(rms(v)*factor),1) for w,v in stems.items()})
if __name__=='__main__':play(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))

"""Render, place and print the shared hall, mix at float resolution, export aligned stems.
python master.py --portable uses the same summing order with numpy on a single machine.
"""
from pathlib import Path
import sys, json, shutil, argparse, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
import pyloudnorm as pyln
from conductor import ROOT,BUILD,NAMES,SR,PLAN,ENG
from players import db, rms, filt, band, track, read_catalog
from music import make
from room import hall,SEND

POST=BUILD/'session'
FILES=BUILD/'delivery'
STEMS=FILES/'stems'
CHANNELS=['cl','fl','hp','vc','sv','vn','va','cb','hn','gl','fr','sh','tb','bd','cy']
TITLE='群鸟起飞时'
def ffmpeg():
    if shutil.which('ffmpeg'):return 'ffmpeg'
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def print_faders(score,use_existing=None):
    library=read_catalog()
    frames=round(score.clock.total*SR)
    bus=np.zeros((frames,2),'f')
    if use_existing:
        assert all(sf.info(use_existing/(who+'.wav')).frames==frames for who in CHANNELS)
    def instrument(w):
        manifest=[]
        if use_existing:
            x=sf.read(use_existing/(w+'.wav'),dtype='float32')[0]
        else:
            x=track(score,w,library,manifest=manifest)
        assert len(x)==frames and np.isfinite(x).all() and np.max(abs(x))>.00001,w
        sf.write(POST/(w+'.wav'),x,SR,subtype='FLOAT')
        return w,x,manifest
    manifest=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for w,x,source in pool.map(instrument,CHANNELS):
            bus+=x*SEND[w];manifest.extend(source)
            print(w,'ready',round(20*np.log10(rms(x)),1),flush=True)
    if manifest:
        (BUILD/'recordings.json').write_text(json.dumps(sorted(manifest),indent=1),'utf8')
    wet=hall(bus)
    sf.write(POST/'hall.wav',wet,SR,subtype='FLOAT')
def sum_mix(portable):
    order=CHANNELS+['hall']
    vendor=Path(os.environ.get('ANYAUDIO_VENDOR','vendor/any-audio'))
    if not portable and (vendor/'src/audio/mix.js').is_file() and shutil.which('node'):
        cmd=['node',str(ROOT/'sum.mjs'),str(vendor),str(POST),*order]
        subprocess.run(cmd,cwd=ROOT,check=True)
        return 'AnyAudio'
    out=0
    for w in order:out=out+sf.read(POST/(w+'.wav'),dtype='float32')[0]
    sf.write(POST/'bus.wav',out,SR,subtype='FLOAT')
    return 'numpy'
def equalize(x):
    # This is linear. The same transform is applied to every stem.
    x=band(x,103,.81,1.13)
    x=band(x,396,.87,-.61)
    x=band(x,2980,1.1,-.56)
    side=.5*(x[:,0]-x[:,1])
    x[:,0]+=.084*side;x[:,1]-=.084*side
    return x
def ride(c):
    marks=[(0,1.84),(3,1.29),(4,1.05),(10,.88),(12,.25),(18,-.14),(19,.19),(20,1.06),(24,.94),
           (30,.92),(32,.28),(38,.03),(43,.24),(46,.06),(52,-.04),(54,.03),(55,.27),
           (56,1.17),(60,1.46),(64,1.02),(68,.54),(72,.0),(79,-.03),(81,-.13),(85,-.25),(88,-.33),
           (90,.24),(92,1.5),(95,1.43),(98,1.25)]
    times=[round(c.time(b)*SR) for b,_ in marks]
    g=np.interp(np.arange(round(c.total*SR)),times,[db(v) for b,v in marks]).astype('f')
    g[-SR*2:]*=(.5+.5*np.cos(np.linspace(0,np.pi,SR*2)))
    return g
def peak_blocks(x,window=96):
    # True-peak estimate in 2 ms bins with 4x oversampling and overlapping chunks.
    out=[]
    for start in range(0,len(x),SR*5):
        end=min(len(x),start+5*SR)
        left=max(0,start-48);right=min(len(x),end+48)
        y=signal.resample_poly(x[left:right],4,1,axis=0)
        y=abs(y[(start-left)*4:(end-left)*4]).max(axis=1)
        y=np.pad(y,(0,(-len(y))%(window*4)))
        out.append(y.reshape(-1,window*4).max(axis=1))
    return np.concatenate(out)
def attenuate(x,dbtp=-1.65,loud=-16.45):
    meter=pyln.Meter(SR)
    ref=meter.integrated_loudness(x)
    values=peak_blocks(x)
    request=loud-ref
    # If isolated attacks are too loud, keep them intact by backing off the target.
    gain=min(request, dbtp+1.86-20*np.log10(max(values)))
    min_db=np.minimum(0,dbtp-20*np.log10(np.maximum(values,1e-8))-gain)
    held=maximum_filter1d(-min_db,size=31,origin=8,mode='nearest')
    gr=gaussian_filter1d(held,sigma=3.22,mode='nearest')
    gr=np.maximum(gr,-min_db)
    g=db(gain-np.interp(np.arange(len(x)),np.arange(len(gr))*96+48,gr))
    print('Bus gain %.2f dB, peak control %.2f dB, affecting %.2f%% of 2ms blocks'%(gain,gr.max(),100*np.mean(gr>.05)),flush=True)
    return g.astype('f')
def int24(y):
    return np.rint(y*8388608.).astype(np.int32)
def save24(path,m):
    assert m.min()>=-8388608 and m.max()<8388608,path
    sf.write(path,m<<8,SR,subtype='PCM_24')
def deliver(score,engine):
    c=score.clock
    bus=sf.read(POST/'bus.wav',dtype='float32')[0]
    bus=equalize(bus)
    fader=ride(c)
    bus*=fader[:,None]
    limiter=attenuate(bus)
    bus*=limiter[:,None];fader*=limiter
    level=float(pyln.Meter(SR).integrated_loudness(bus))
    print('Master LUFS %.2f / %.2f sample peak'%(level,20*np.log10(abs(bus).max())),flush=True)
    # Dither the master once. The shared return carries sub-LSB rounding differences,
    # so a unity-gain sum of the distributed 24-bit files is sample-exact.
    rng=np.random.default_rng(7719)
    noise=rng.random(bus.shape,dtype='f')-rng.random(bus.shape,dtype='f')
    noise*=np.minimum(1.,np.abs(bus)*1.e6)
    master=int24(bus+noise/8388608.)
    save24(FILES/'Birds.wav',master)
    save24(FILES/'Birds.flac',master)
    balance=master.copy()
    for i,w in enumerate(CHANNELS):
        src=sf.read(POST/(w+'.wav'),dtype='float32')[0]
        printed=int24(equalize(src)*fader[:,None])
        save24(STEMS/f'{i+1:02}_{NAMES[w]}.wav',printed)
        balance-=printed
    hall_bus=equalize(sf.read(POST/'hall.wav',dtype='float32')[0])*fader[:,None]
    assert np.max(abs(int24(hall_bus)-balance))<=28
    save24(STEMS/'16_音乐厅混响.wav',balance)
    for a,z in [('When_the_Birds_Rise.mid','Birds.mid'),('events.csv','events.csv'),('performance.json','performance.json')]:
        shutil.copy2(BUILD/a,FILES/z)
    (BUILD/'mix-report.json').write_text(json.dumps(dict(engine=engine,lufs=level,frames=len(master),seconds=c.total,sampleRate=SR,depth=24),indent=1),'utf8')
def mp3():
    cmd=[ffmpeg(),'-hide_banner','-v','error','-y','-i',str(FILES/'Birds.wav')]
    art=ROOT/'cover.png'
    if art.exists():
        cmd+=['-i',str(art),'-map','0:a:0','-map','1:v:0','-c:v','copy','-disposition:v:0','attached_pic','-metadata:s:v:0','title=Cover','-metadata:s:v:0','comment=Cover (front)']
    cmd+=['-c:a','libmp3lame','-b:a','320k','-ar','48000','-id3v2_version','3',
       '-metadata','title='+TITLE,'-metadata','artist=Codex','-metadata','album=When the Birds Rise',
       '-metadata','composer=Codex','-metadata','genre=Instrumental','-metadata','comment=Original score | Versilian Studios VSCO 2 CE and VCSL, CC0 recordings, edited and performed digitally.',
       str(FILES/'Birds.mp3')]
    subprocess.run(cmd,check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--portable',action='store_true',help='Print with the included 32-bit stereo mixer')
    p.add_argument('--remix',action='store_true',help='Reuse existing raw stems for the master pass')
    p.add_argument('--mp3',action='store_true',help='Encode the existing WAV only')
    a=p.parse_args()
    if a.mp3:mp3();sys.exit()
    for path in (POST,FILES,STEMS):path.mkdir(parents=True,exist_ok=True)
    s=make();s.save()
    if not a.remix:print_faders(s)
    engine=sum_mix(a.portable)
    deliver(s,engine)
    mp3()
    print('Finished',FILES,flush=True)

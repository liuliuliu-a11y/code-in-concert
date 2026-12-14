"""Assemble an offline multitrack listening desk. Pure file://, no server.
Stereo FLAC blocks contain the original 24-bit PCM with zero padding only on the meter.
"""
import numpy as np, json, base64, sys, io, csv
import soundfile as sf
from pathlib import Path
from contextlib import ExitStack
from concurrent.futures import ThreadPoolExecutor
from conductor import ROOT,SR,NAMES,ENG,GM
from master import FILES,CHANNELS,STEMS
from cues import sections
SECONDS=8
HERE=FILES/'listening'
CACHE=HERE/'audio'

def make_data():
    doc=json.loads((FILES/'performance.json').read_text('utf8'))
    duration=doc['duration']
    n=round(duration*SR)
    assert n%1600==0
    total=np.zeros(n,np.float32)
    ticks=[]
    levels=[]
    for i,path in enumerate(sorted(STEMS.glob('*.wav'))):
        with sf.SoundFile(path) as file:
            assert (file.samplerate,file.frames,file.channels)==(SR,n,2)
            step=SR//30
            data=file.read(dtype='float32')
            a=np.mean(np.square(data.reshape(-1,step*2)),axis=1)
            db=10*np.log10(a+1e-12)
            # A 30 Hz peak/rms display range from -61 to -13 dBFS.
            amp=np.clip((db+61.)/48.,0.,1.)
            levels.append(base64.b64encode(np.uint8(amp*255)).decode('ascii'))
            total+=data.mean(axis=1)
    peak=np.max(abs(total.reshape(-1,1600)),axis=1)
    env=np.maximum.reduceat(peak,np.arange(0,len(peak),5))
    env=[round(float(x),4) for x in (env/peak.max())**.65]
    channels=[]
    for i,key in enumerate(CHANNELS+['hall']):
        row=[(round(n['t'],5), round(n['sec'],5), n['p'], n['v'], n['pitch'] if key in GM else '') for n in doc['notes'] if n['who']==key]
        channels.append(dict(name=NAMES.get(key,'音乐厅混响'),abbr=key,en=ENG.get(key,'Room'),notes=row,level=levels[i]))
    blocks=[round(b['start'],6) for b in doc['bars']]
    return dict(cues=list(sections()),bars=blocks,tracks=channels,env=env,duration=duration,sr=SR,chunk=SECONDS)

def pack(x):
    if not np.any(x):return None
    mem=io.BytesIO()
    sf.write(mem,x,SR,subtype='PCM_24',format='FLAC')
    assert np.array_equal(sf.read(io.BytesIO(mem.getvalue()),dtype='int32')[0],x)
    return base64.b64encode(mem.getvalue()).decode('ascii')
def encode():
    CACHE.mkdir(parents=True,exist_ok=True)
    with ExitStack() as gs,ThreadPoolExecutor(max_workers=5) as pool:
        stems=[gs.enter_context(sf.SoundFile(p)) for p in sorted(STEMS.glob('*.wav'))]
        assert len(stems)==16
        length=SECONDS*SR
        for i,first in enumerate(range(0,stems[0].frames,length)):
            pcm=[f.read(length,dtype='int32') for f in stems]
            coded=list(pool.map(pack,pcm))
            tmpfile=CACHE/f'{i:02}.tmp'
            tmpfile.write_text('window.concertBlock('+str(i)+','+json.dumps(coded,separators=(',',':'))+');','ascii')
            tmpfile.replace(CACHE/f'{i:02}.js')
            if i%5==0:print('Offline audio',i,flush=True)
    print('All chunks lossless',sum(f.stat().st_size for f in CACHE.glob('*.js')),flush=True)
def build(repack=True):
    HERE.mkdir(parents=True,exist_ok=True)
    if repack:encode()
    data=make_data()
    template=(ROOT/'desk.html').read_text('utf-8-sig')
    cover=base64.b64encode((ROOT/'cover.png').read_bytes()).decode('ascii')
    assert template.count('%%MUSIC%%')==template.count('%%COVER%%')==1
    (HERE/'合奏厅.html').write_text(template.replace('%%PLAYER%%',(ROOT/'desk.js').read_text('utf-8-sig')).replace('%%MUSIC%%',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('%%COVER%%',cover),'utf8')
    print(HERE,flush=True)
if __name__=='__main__':
    if '--audio' in sys.argv:encode()
    else:build('--page' not in sys.argv)

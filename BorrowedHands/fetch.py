"""Optional rebuild of the bundled piano bank. Each resulting asset is audio only.
Alexander Holm, Salamander Grand Piano V3, CC BY 3.0. See CREDITS.md.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
from zipfile import ZipFile, is_zipfile
import io, time
import soundfile as sf
import numpy as np

HERE = Path(__file__).resolve().parent
BANK = HERE / 'assets' / 'piano'
URL = 'https://raw.githubusercontent.com/sfzinstruments/SalamanderGrandPiano/master/Samples/'
LAYERS = [2,4,6,8,10,12,14]
def name(m,v):
    return ['C','D#','F#','A'][m%12//3]+str(m//12-1)+'v'+str(v)+'.flac'

def get(n):
    out = BANK / n
    if out.is_file(): return
    for attempt in range(4):
        try:
            if packed:
                data=packed.read(lookup[n])
            else:
                with urlopen(URL+quote(n),timeout=32) as f: data=f.read()
            x, sr = sf.read(io.BytesIO(data),frames=48000*8,dtype='float32',always_2d=True)
            assert sr==48000 and x.shape[1]==2 and len(x)>sr
            x[-3600:]*=np.linspace(1,0,3600)[:,None]
            sf.write(out,x,sr,subtype='PCM_16')
            return
        except Exception as e:
            if attempt==3:
                print('ERROR',n,repr(e),flush=True); return
            time.sleep(1.6+attempt)
if __name__=='__main__':
    BANK.mkdir(parents=True,exist_ok=True)
    archive = HERE/'tmp/salamander.zip'
    packed=ZipFile(archive) if is_zipfile(archive) else None
    if packed: lookup={p.split('/')[-1]:p for p in packed.namelist() if '/Samples/' in p}
    need=[name(m,v) for m in range(30,91,3) for v in LAYERS]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i,_ in enumerate(pool.map(get,need)):
            if i%14==13: print(i+1,'/',len(need),flush=True)
    missing=[n for n in need if not (BANK/n).is_file()]
    print('missing',missing)
    if missing: raise SystemExit(1)


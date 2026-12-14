"""Retrieve the CC0 raw Versilian recordings listed in bank.json.
For a rebuild, the selected FLACs in assets/ suffice. Network is not part of rendering.
"""
from pathlib import Path
import json, hashlib, io, urllib.request, urllib.parse, time, concurrent.futures as cf, sys, re
import numpy as np
import soundfile as sf
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
REPOS={'vsco':'VSCO-2-CE','vcsl':'VCSL'}
FOLDERS={
 'cla':'Woodwinds/Clarinet/susLong','flt':'Woodwinds/Flute/susvib','clt':'Woodwinds/Clarinet/stac','fls':'Woodwinds/Flute/stac',
 'cello':'Strings/Cello Section/susvib','vl':'Strings/Violin Section/susVib',
 'hpn':'Strings/Harp','hrn':'Brass/F Horn/sus','va':'Strings/Viola Section/susvib',
 'db':'Strings/Solo Contrabass/SusNV','cpz':'Strings/Cello Section/pizzT','dpz':'Strings/Solo Contrabass/Pizz',
 'csp':'Strings/Cello Section/spic','vas':'Strings/Viola Section/spic','vs':'Strings/Violin Section/Spic','vpz':'Strings/Violin Section/Pizz',
 'frame':'Membranophones/Struck Membranophones/Frame Drum','big':'Membranophones/Struck Membranophones/Bass Drum 1',
 'glk':'Idiophones/Struck Idiophones/Glockenspiel','cym':'Idiophones/Struck Idiophones/Suspended Cymbal 1',
 'shk':'Idiophones/Struck Idiophones/Shaker, Small','tamb':'Idiophones/Struck Idiophones/Tambourine 1',
 'svs':'Strings/Solo Violin/spic','solo':'Strings/Solo Violin/Arco Vib','fln':'Woodwinds/Flute/susNV','flx':'Woodwinds/Flute/expvib','vt':'Strings/Violin Section/Trem',
}
def make_index():
    repo={i:json.loads((ROOT/'tmp'/f'{i}-tree.json').read_text('utf8')) for i in REPOS}
    bank=[]
    for key,folder in FOLDERS.items():
        which='vcsl' if folder.startswith(('Membr','Idio')) else 'vsco'
        for entry in repo[which]['tree']:
            path=entry['path']
            if not path.lower().endswith('.wav') or path.rsplit('/',1)[0]!=folder:continue
            filename=path.split('/')[-1]
            if key=='svs' and not re.search(r'_[A-G]#?[34]_',filename):continue
            if key=='cym' and not ('cresc_' in filename or re.search(r'hit_(mp|pp|f)1',filename)):continue
            if key=='shk' and not 'Faster' in filename:continue
            if key=='hpn' and re.search(r'[A-G]7_',filename):continue
            if key=='glk' and 'loud' in filename:continue
            if key in ['clt','fls','cla'] and re.search(r'_v3_',filename):continue
            if key in ['hrn'] and re.search(r'_[A-G]#?[01]_',filename):continue
            if key=='db' and ('v2_' in filename or 'rr2_' in filename):continue
            bank.append({'id':key,'lib':which,'rev':repo[which]['sha'],'src':path,'bytes':entry['size'],'hash':entry['sha'],'file':key+'/'+filename[:-4]+'.flac'})
    (ROOT/'bank.json').write_text(json.dumps(bank,ensure_ascii=False,indent=1),'utf8')
    return bank
def fetch(row):
    target=ASSETS/row['file']
    target.parent.mkdir(exist_ok=True,parents=True)
    if target.is_file():return
    remote='https://raw.githubusercontent.com/sgossner/'+REPOS[row['lib']]+'/'
    for i in range(4):
        try:
            rev=row['rev'] if i%2==0 else 'master'
            url=remote+rev+'/'+urllib.parse.quote(row['src'])
            with urllib.request.urlopen(url,timeout=42) as resp: buf=resp.read()
            git_digest=hashlib.sha1(f'blob {len(buf)}\0'.encode()+buf).hexdigest()
            if git_digest!=row['hash']:raise IOError(f"Corrupt or changed file. expected {row['bytes']}, got {len(buf)} bytes")
            data,rate=sf.read(io.BytesIO(buf),always_2d=True,dtype='float32')
            assert np.isfinite(data).all() and len(data)>0 and data.shape[1]<=2
            # retain the actual source resolution, no processing in the download step
            subtype='PCM_16' if sf.info(io.BytesIO(buf)).subtype=='PCM_16' else 'PCM_24'
            sf.write(target.with_suffix('.part'),data,rate,format='FLAC',subtype=subtype)
            target.with_suffix('.part').replace(target)
            return
        except Exception as err:
            if i==3:return str(target.name)+' '+str(err)
            time.sleep(1+i)
if __name__=='__main__':
    bank=make_index() if '--index' in sys.argv else json.loads((ROOT/'bank.json').read_text('utf8'))
    print(len(bank),'files', round(sum(r['bytes'] for r in bank)/1e6,1),'MB')
    with cf.ThreadPoolExecutor(max_workers=7) as ex:
        for i,err in enumerate(ex.map(fetch,bank),1):
            if err:print('ERROR',err,flush=True)
            if i%25==0:print(f'{i} / {len(bank)}',flush=True)
    missing=[r['file'] for r in bank if not (ASSETS/r['file']).is_file()]
    print('missing',len(missing),missing[:10])
    if missing:raise SystemExit(1)


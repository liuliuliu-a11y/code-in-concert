"""Full decode, sample-accurate stem test, MIDI note/timing audit and MP3 check.
No network or external assets needed. Optional argument: output root.
"""
from pathlib import Path
import json, sys, subprocess
from collections import defaultdict
from contextlib import ExitStack
import numpy as np, soundfile as sf, mido
from master import FILES, ffmpeg
from conductor import SR, BUILD

def check(d=FILES):
    score=json.loads((d/'performance.json').read_text('utf8'))
    n=round(score['duration']*SR)
    print('frames / seconds',n,n/SR,flush=True)
    tracks=sorted((d/'stems').glob('*.wav'))
    assert len(tracks)==16
    peaks=np.zeros(len(tracks));peak=0;frames=0;maxerr=0
    with ExitStack() as stack:
        master=stack.enter_context(sf.SoundFile(d/'Birds.wav'))
        lossless=stack.enter_context(sf.SoundFile(d/'Birds.flac'))
        stems=[stack.enter_context(sf.SoundFile(path)) for path in tracks]
        for f in [master,lossless,*stems]:
            assert (f.frames,f.samplerate,f.channels,f.subtype)==(n,SR,2,'PCM_24')
        for wav in master.blocks(blocksize=SR*2,dtype='int32'):
            length=len(wav)
            loss=lossless.read(length,dtype='int32')
            assert np.array_equal(wav,loss)
            acc=np.zeros(wav.shape,dtype='int64')
            for j,f in enumerate(stems):
                a=f.read(length,dtype='int32')
                peaks[j]=max(peaks[j],np.max(abs(a)))
                acc+=a
            maxerr=max(maxerr,int(np.max(np.abs(wav.astype('int64')-acc))))
            peak=max(peak,int(abs(wav).max()))
            frames+=length
    print('Lossless OK, stems',len(stems),'residual',maxerr,'PCM dBFS',20*np.log10(peak/2147483648.),flush=True)
    assert maxerr==0 and min(peaks)>0 and frames==n
    f=mido.MidiFile(d/'Birds.mid'); elapsed=0; notes=[];events=defaultdict(int)
    for m in f:
        elapsed+=m.time
        if m.type not in ('note_on','note_off'):continue
        if m.type=='note_on' and m.velocity>0:notes.append((elapsed,m.note));events[(m.channel,m.note)]+=1
        else:events[(m.channel,m.note)]-=1
    assert all(k==0 for k in events.values())
    assert abs(score['duration']-elapsed)<.004,(elapsed,score['duration'])
    ref=sorted((n['t'],n['p']) for n in score['notes'])
    assert len(ref)==len(notes)
    # Compare by pitch to allow simultaneous attacks to change order on the tick grid.
    ideal=defaultdict(list);actual=defaultdict(list)
    for t,m in ref:ideal[m].append(t)
    for t,m in notes:actual[m].append(t)
    terr=max(abs(t-y) for m,row in ideal.items() for t,y in zip(row,actual[m],strict=True))
    print('MIDI',len(notes),'events, maximum error',terr*1000,'ms',flush=True)
    assert terr<.0025
    decoded=np.frombuffer(subprocess.check_output([ffmpeg(),'-v','error','-xerror','-i',str(d/'Birds.mp3'),'-map','0:a:0','-f','f32le','-ar','48000','-ac','2','pipe:1']),'<f4').reshape(-1,2)
    pcm,sr=sf.read(d/'Birds.wav',dtype='float32')
    assert abs(len(pcm)-len(decoded))<1440 and np.isfinite(decoded).all()
    corr=[]
    for s in range(0,len(pcm)-2*SR,SR*2):
        a=pcm[s:s+SR*2];b=decoded[s:s+SR*2]
        if np.max(abs(a))>.005:corr.append(np.corrcoef(a.ravel(),b.ravel())[0,1])
    print('MP3',len(decoded),'frames, min two-second correlation',min(corr),'peak',abs(decoded).max(),flush=True)
    assert min(corr)>.96 and abs(decoded).max()<1
    print('PASS',flush=True)
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else FILES)

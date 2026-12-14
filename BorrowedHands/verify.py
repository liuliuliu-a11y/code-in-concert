"""Decode the whole export. Compare the encoded notes against the score and PCM timeline."""
import json, math, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import mido
from render import ffmpeg
from gesture import key_x, black
from score import BUILD
def check():
    rec=json.loads((BUILD/'performance.json').read_text('utf8'))
    dur=rec['seconds']
    movie=BUILD/'BorrowedHands.mp4'
    pcm,sr=sf.read(BUILD/'BorrowedHands.wav',dtype='float32')
    assert sr==48000 and len(pcm)==round(dur*sr)
    midi=mido.MidiFile(BUILD/'BorrowedHands.mid')
    now=0;hits=[]
    for msg in midi:
        now+=msg.time
        if msg.type=='note_on' and msg.velocity>0:hits.append((now,msg.note))
    assert len(hits)==len(rec['notes'])
    errors=[abs(t-z['t']) for (t,m),z in zip(hits,rec['notes'])]
    print('MIDI count / duration / max time error',len(hits),now,max(errors))
    assert max(errors)<.002
    for ext in ('mp4','mp3'):
        cmd=[ffmpeg(),'-v','error','-xerror','-i',str(movie.with_suffix('.'+ext)),'-map','0:a:0','-f','f32le','-ar','48000','-ac','2','pipe:1']
        decoded=np.frombuffer(subprocess.check_output(cmd),'<f4').reshape(-1,2)
        length=min(len(decoded),len(pcm))
        assert abs(len(pcm)-len(decoded))<2400
        corr=[]
        for t in [1,19,51,82,100,131,155,165]:
            sl=slice(t*sr,int((t+3)*sr))
            corr.append(float(np.corrcoef(pcm[sl].ravel(),decoded[sl].ravel())[0,1]))
        print(ext,'audio length',len(decoded)/sr,'min correlation',min(corr),'max amplitude',np.max(abs(decoded)))
        assert min(corr)>.965
    # Convert the decoded keyboard region to RGB. Check each struck key near its sounding edge.
    cues={}
    for n in rec['notes']:
        f=round((n['t']+.038)*30)
        cues.setdefault(f,[]).append(n)
    w,h=830,130
    cmd=[ffmpeg(),'-v','error','-xerror','-i',str(movie),'-map','0:v:0',
         '-vf',f'scale=1920:1080,crop={w}:{h}:88:362','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    good=0;errors=[];frame=0
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as child:
        while True:
            pixels=child.stdout.read(w*h*3)
            if not pixels:break
            if frame in cues:
                screen=np.frombuffer(pixels,dtype=np.uint8).reshape(h,w,3)
                for n in cues[frame]:
                    m=n['m'];x=round(18+(key_x(m)-key_x(21)+.5)*794/52)
                    y=(410 if black(m) else 455)-362
                    r,g,b=screen[y-4:y+4,x-2:x+2].mean((0,1))
                    if (r-b)*(1 if n['hand'] else -1)>36:good+=1
                    else:errors.append([frame,m,round(r),round(g),round(b)])
            frame+=1
        assert child.wait()==0
    print('frame count',frame,'matched key colour',good,'of',len(rec['notes']),'exceptions',errors[:15])
    assert frame==round(dur*30)
    assert good==len(rec['notes'])
    print('PCM amplitude dBFS',20*math.log10(float(np.max(abs(pcm)))))
    print('PASS')
if __name__=='__main__':check()


"""Decode the entire MP4, check every frame and compare AAC with the PCM master."""
from pathlib import Path
import json,subprocess,sys,shutil
import soundfile as sf
import numpy as np
from master import FILES,ffmpeg
from story import FPS,T,SR,CUTS
def audit(mp4=FILES/'Birds.mp4',wav=FILES/'Birds.wav'):
    if shutil.which('ffprobe'):
        v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,start_time,width,height,r_frame_rate,nb_frames,duration:chapter=start_time,end_time','-of','json',str(mp4)]))
        pict,sound=v['streams'][:2]
        assert abs(float(pict['start_time']))<.001 and abs(float(sound['start_time']))<.001
        assert pict['r_frame_rate']==f'{FPS}/1' and int(pict['nb_frames'])==round(T*FPS)
        assert len(v['chapters'])==13
        assert max(abs(float(m['duration'])-T) for m in [pict,sound])<.002
        print(pict,sound,len(v['chapters']),'chapters',flush=True)
    start=[ffmpeg(),'-v','error','-nostdin','-xerror','-i',str(mp4)]
    audio=np.frombuffer(subprocess.check_output(start+['-vn','-map','0:a:0','-f','f32le','-ar',str(SR),'-ac','2','pipe:1']),'<f4').reshape(-1,2)
    orig=sf.read(wav,dtype='float32')[0]
    assert 0<=len(audio)-len(orig)<1025 and np.isfinite(audio).all()
    assert abs(audio).max()<1
    corr=[]
    for k in range(0,len(orig),SR):
        a=orig[k:k+SR].ravel()
        if abs(a).max()<.003:continue
        b=audio[k:min(len(orig),k+SR)].ravel()
        corr.append(np.corrcoef(a,b)[0,1])
    print('AAC',len(audio),'frames',len(corr),'active intervals. Lowest correlation',min(corr),'peak dBFS',20*np.log10(abs(audio).max()),flush=True)
    assert min(corr)>.959
    # Decode each display frame with the original cadence. Reject black frames in
    # the interior, aborted exports, prolonged freezes or wrong last fade.
    with subprocess.Popen(start+['-map','0:v:0','-an','-vf','scale=160:90:flags=area,format=gray','-vsync','0','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE,bufsize=8*1024**2) as p:
        n=160*90;means=[];move=[];prev=None
        while True:
            payload=p.stdout.read(n)
            if not payload:break
            assert len(payload)==n
            a=np.frombuffer(payload,'u1').astype('f')
            means.append(a.mean())
            if prev is not None:move.append(abs(prev-a).mean())
            prev=a
        assert p.wait()==0
    assert len(means)==round(T*FPS)
    assert min(means[FPS:-FPS*2])>12
    assert means[0]<5 and means[-1]<5
    motion=np.convolve(move,np.ones(FPS)/FPS,'valid')
    assert min(motion[FPS:-FPS*2])>.003
    print('Decoded',len(means),'frames. Minimum interior luma / one-second motion',min(means[FPS:-FPS*2]),min(motion[FPS:-FPS*2]),'head/tail',means[0],means[-1],flush=True)
    print('PASS',flush=True)
if __name__=='__main__':audit(*[Path(a) for a in sys.argv[1:]])

"""Render and encode the complete concert or an exact excerpt. The master file stays unchanged."""
from story import *
from master import ffmpeg
from pathlib import Path
import time,subprocess,sys,shutil
import soundfile as sf
def machine():
    probe=[ffmpeg(),'-v','error','-f','lavfi','-i','color=size=640x360','-frames:v','1','-c:v','h264_nvenc','-f','null','-']
    return 'h264_nvenc' if subprocess.run(probe,capture_output=True).returncode==0 else 'libx264'
def render(width=1920,encoder='auto',clip=None):
    from theatre import Theatre
    setlist()
    if encoder=='auto':encoder=machine()
    a,seconds=clip or (0,T)
    if a<0 or seconds<=0 or a+seconds>T+.0001:raise ValueError('Preview must lie within the music')
    frames=round(seconds*FPS)
    src=FILES/'Birds.wav'
    assert sf.info(src).frames==round(T*SR) and sf.info(src).samplerate==SR
    scene=Theatre(width)
    target=(BUILD/'excerpt.mp4') if clip else (FILES/'Birds.mp4')
    tmp=target.with_suffix('.part.mp4')
    v=['-c:v',encoder]
    if encoder=='h264_nvenc':
        v+=['-preset','p6','-tune','hq','-rc','vbr','-cq','19','-b:v','0','-maxrate','28M','-bufsize','56M','-spatial_aq','1','-aq-strength','7','-rc-lookahead','24']
    else:
        v+=['-crf','17','-preset','fast']
    chapter_in=[] if clip else ['-f','ffmetadata','-i',str(BUILD/'chapters.txt')]
    chapter_out=[] if clip else ['-map_chapters','2']
    cmd=[ffmpeg(),'-hide_banner','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{scene.size[0]}x{scene.size[1]}','-framerate',str(FPS),'-i','pipe:0',
       '-ss',str(a),'-t',str(frames/FPS),'-i',str(src),*chapter_in,'-map','0:v:0','-map','1:a:0',*chapter_out,
       '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
       *v,'-g',str(2*FPS),'-c:a','aac','-ar',str(SR),'-b:a','320k','-movflags','+faststart',
       '-metadata','title=群鸟起飞时 · When the Birds Rise','-metadata','artist=Codex','-metadata','composer=Codex',
       '-metadata','comment=Original digital performance. Instruments sampled by Versilian Studios, VSCO 2 CE and VCSL, CC0. Illustrated with OpenAI. https://github.com/liuliuliu-a11y/code-in-concert',str(tmp)]
    start=time.perf_counter()
    print(encoder,frames,'frames',flush=True)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=8*1024**2) as p:
        try:
            for i in range(frames):
                p.stdin.write(scene.pixels(a+i/FPS))
                if i%600==39 or i+1==frames:
                    rate=(i+1)/(time.perf_counter()-start)
                    print(f'{i+1} / {frames} frames at {rate:.2f} fps',flush=True)
        finally:p.stdin.close()
        if p.wait()!=0:raise RuntimeError('FFmpeg could not write the film')
    tmp.replace(target)
    print(target,target.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--encoder',choices=['auto','h264_nvenc','libx264'],default='auto')
    p.add_argument('--preview',nargs=2,type=float)
    args=p.parse_args()
    render(args.width,args.encoder,args.preview)

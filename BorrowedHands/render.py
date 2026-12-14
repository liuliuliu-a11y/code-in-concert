"""Rebuild the complete recital. Run python render.py --help for switches."""
import argparse, os, shutil, subprocess, time
from pathlib import Path
from score import ROOT, BUILD, make, export
from gesture import Player
import sound
import soundfile as sf

FPS=30
def ffmpeg():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def encode(data,width=1920,encoder='auto',clip=None):
    from recital import Recital
    scene=Recital(data,width)
    path=BUILD/('test.mp4' if clip else 'BorrowedHands.mp4')
    start,duration=clip if clip else (0,data[3])
    count=round(duration*FPS)
    if encoder=='auto':
        check=subprocess.run([ffmpeg(),'-loglevel','error','-f','lavfi','-i','color=size=640x360','-frames:v','1','-c:v','h264_nvenc','-f','null','-'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        encoder='h264_nvenc' if check.returncode==0 else 'libx264'
    args=['-c:v',encoder]+(['-preset','p6','-tune','hq','-rc','vbr','-cq','17','-b:v','0','-maxrate','34M','-bufsize','64M','-spatial_aq','1','-aq-strength','7'] if encoder=='h264_nvenc' else ['-preset','fast','-crf','17'])
    tmp=path.with_suffix('.part.mp4')
    cmd=[ffmpeg(),'-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{scene.width}x{scene.height}','-framerate',str(FPS),'-i','pipe:0','-ss',str(start),'-t',str(duration),'-i',str(BUILD/'BorrowedHands.wav'),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',*args,'-g','60','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-metadata','title=借来的手 · Borrowed Hands','-metadata','artist=Codex','-metadata','comment=Piano samples: Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ https://sfzinstruments.github.io/pianos/salamander/ | edited samples, original composition',str(tmp)]
    print(encoder, count, 'frames',flush=True); begin=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2**23) as proc:
        try:
            for n in range(count):
                proc.stdin.write(scene.frame(start+n/FPS))
                if n%300==29 or n==count-1:print(f'{n+1}/{count}  {(n+1)/(time.monotonic()-begin):.1f} fps',flush=True)
        finally:proc.stdin.close()
        if proc.wait():raise RuntimeError('Video encoding failed')
    tmp.replace(path)
    print(path)
    return path

CREDIT='Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ https://sfzinstruments.github.io/pianos/salamander/ | Edited samples, original composition'
def mp3():
    # Front cover is the unaltered artwork used in the film.
    subprocess.run([ffmpeg(),'-loglevel','error','-y','-i',str(BUILD/'BorrowedHands.wav'),
        '-i',str(ROOT/'assets/portrait.png'),'-map','0:a:0','-map','1:v:0',
        '-c:a','libmp3lame','-b:a','320k','-c:v','copy','-disposition:v:0','attached_pic',
        '-metadata','title=借来的手','-metadata','artist=Codex','-metadata','album=Borrowed Hands',
        '-metadata','comment='+CREDIT,'-metadata:s:v','title=Album cover',
        '-metadata:s:v','comment=Cover (front)','-id3v2_version','3',str(BUILD/'BorrowedHands.mp3')],check=True)

def main():
    parser=argparse.ArgumentParser(description='Borrowed Hands / original solo piano')
    parser.add_argument('--width',type=int,default=1920,choices=[640,960,1280,1920,2560,3840])
    parser.add_argument('--encoder',choices=['auto','h264_nvenc','libx264'],default='auto')
    parser.add_argument('--audio-only',action='store_true',help='Compose, play and mix without opening OpenGL')
    parser.add_argument('--reuse-wav',action='store_true',help='Keep the existing build/BorrowedHands.wav for a graphics-only change')
    parser.add_argument('--portable',action='store_true',help='Use the included stereo mixer on any computer')
    parser.add_argument('--preview',nargs=2,type=float,metavar=('START','LENGTH'))
    args=parser.parse_args()
    data=make()
    Player(data[0]) # resolves finger numbers and key lifts
    export(*data)
    if not args.reuse_wav:sound.render(data,local=args.portable)
    info=sf.info(BUILD/'BorrowedHands.wav')
    assert info.channels==2 and info.samplerate==48000 and info.frames==round(data[3]*48000)
    if not args.preview:mp3()
    if not args.audio_only:
        if args.preview:
            a,b=args.preview
            if a<0 or b<=0 or a+b>data[3]+1e-4:parser.error('Preview must lie within the piece.')
        encode(data,width=args.width,encoder=args.encoder,clip=args.preview)
if __name__=='__main__':main()

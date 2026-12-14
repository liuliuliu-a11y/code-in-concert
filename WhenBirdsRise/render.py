"""Rebuild, play, check and package the instrumental concert from its score."""
from pathlib import Path
import sys, argparse, subprocess
from conductor import ROOT,BUILD,SR
from master import FILES
import cues
import verify
def main():
    cli=argparse.ArgumentParser(description='When the Birds Rise / 群鸟起飞时')
    cli.add_argument('--portable',action='store_true',help='Use the self-contained float mixer')
    cli.add_argument('--reuse-audio',action='store_true',help='Keep the previous audio including all stems')
    cli.add_argument('--audio-only',action='store_true',help='Stop after full music and multitrack export')
    cli.add_argument('--no-desk',action='store_true',help='Omit the offline Web Audio desk')
    cli.add_argument('--width',type=int,choices=(640,960,1280,1920,2560,3840),default=1920)
    cli.add_argument('--preview',nargs=2,type=float,metavar=('OFFSET','SECONDS'))
    cli.add_argument('--encoder',default='auto',choices=('auto','h264_nvenc','libx264'))
    cli.add_argument('--check',action='store_true',help='Check the entire sound and complete film')
    args=cli.parse_args()
    if args.preview and args.audio_only:cli.error('--preview requires video')
    if not args.reuse_audio:
        subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'master.py')]+(['--portable'] if args.portable else []),check=True,cwd=ROOT)
    elif not (FILES/'Birds.wav').exists():cli.error('Render once before --reuse-audio')
    cues.save()
    if args.check:verify.check()
    if not args.audio_only:
        from movie import render
        render(args.width,args.encoder,args.preview)
        if args.check and not args.preview:
            from audit_movie import audit
            audit()
    if not (args.audio_only or args.no_desk or args.preview):
        import player
        player.build()
    print('Output',FILES)
if __name__=='__main__':main()

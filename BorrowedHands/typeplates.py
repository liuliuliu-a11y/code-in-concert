"""Standalone typography layers for the title and closing dedication.
Run once on Windows if changing the lettering. Both layers ship with the source.
"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
A=Path(__file__).resolve().parent/'assets'
W=Path('C:/Windows/Fonts')
def plate(close):
    im=Image.new('RGBA',(3840,2160),(0,0,0,0)); draw=ImageDraw.Draw(im)
    def letters(y,txt,font,sz,delta,color,x=503):
        f=ImageFont.truetype(str(W/font),sz*2)
        widths=[draw.textlength(c,font=f) for c in txt]
        at=x*2-(sum(widths)+(len(widths)-1)*delta*2)*.5
        for w,c in zip(widths,txt):
            draw.text((at+w*.5,y*2),c,font=f,fill=color,anchor='mm')
            at+=w+2*delta
    gold='#edc383'; pearl='#fff0cd'
    def knot(y):
        x=503
        for i in (-1,1):
            draw.line(((x+19*i)*2,y*2,(x+121*i)*2,y*2),fill=gold,width=2)
        for a in range(4):
            pts=[]
            for dx,dy in ((-2.4,0),(0,-14),(2.4,0)):
                b=math.pi*a*.5
                pts.append((2*(x+dx*math.cos(b)+dy*math.sin(b)),2*(y+dx*math.sin(b)-dy*math.cos(b))))
            draw.polygon(pts,fill=gold)
    if not close:
        letters(177,'PIANO SOLO','georgia.ttf',19,7,gold)
        letters(287,'借来的手','STXINGKA.TTF',124,19,pearl)
        letters(394,'BORROWED HANDS','georgia.ttf',25,8,gold)
        knot(461)
    else:
        knot(151)
        letters(256,'最后一个音，','STKAITI.TTF',53,6,pearl,534)
        letters(347,'我想和你一起听完。','STKAITI.TTF',53,6,pearl,534)
        letters(449,'CODEX','georgia.ttf',20,7,gold)
        letters(991,'Piano samples   ·   Salamander Grand Piano V3   /   Alexander Holm   /   CC BY 3.0','georgia.ttf',18,1,'#f2dfbf',960)
    im.save(A/('outro.png' if close else 'intro.png'))
if __name__=='__main__':plate(False);plate(True)


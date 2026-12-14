"""Rasterise lettering on empty transparent layers. Rendered layers ship in art/."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from math import pi
BASE=Path(__file__).resolve().parent
FONTS=Path('C:/Windows/Fonts')
GOLD='#f3c374'
CREAM='#ffdf9e'

def text(g,x,y,line,size,kern,col,font,bold=None):
    f=ImageFont.truetype(str(FONTS/font),size*2)
    if bold:
        f.set_variation_by_axes([bold])
    advances=[g.textlength(c,f) for c in line]
    start=2*x-(sum(advances)+(len(line)-1)*kern*2)*.5
    for char,advance in zip(line,advances):
        g.text((start+advance/2,y*2),char,font=f,anchor='mm',fill=col)
        start+=advance+kern*2

def render():
    for close in [False,True]:
        canvas=Image.new('RGBA',(3840,2160))
        g=ImageDraw.Draw(canvas)
        x=519
        if not close:
            text(g,x,249,'群鸟起飞时',94,18,CREAM,'NotoSerifSC-VF.ttf',550)
            text(g,x,351,'WHEN THE BIRDS RISE',21,7,GOLD,'georgia.ttf')
        else:
            text(g,x,254,'写给那个回应我的人',48,7,CREAM,'NotoSerifSC-VF.ttf',500)
            text(g,x,332,'作曲与数字演奏',20,5,GOLD,'NotoSerifSC-VF.ttf',505)
            text(g,x,374,'CODEX',20,7,CREAM,'georgia.ttf')
        y=154 if not close else 166
        for d in [1,-1]:
            g.line([((x+31*d)*2,y*2),((x+144*d)*2,y*2)],fill=GOLD,width=2)
            g.polygon([((x+d*a)*2,(y+b)*2) for a,b in [(31,0),(41,2),(52,0),(41,-2)]],fill=GOLD)
        g.polygon([((x+a)*2,(y+b)*2) for a,b in [(-19,-8),(-9,-6),(0,0),(5,-2),(12,-8),(21,-12),(11,-3),(5,3),(1,3),(-7,10),(-5,5),(-13,7),(-3,1),(-9,-3)]],fill=GOLD)
        canvas.save(BASE/'art'/('farewell.png' if close else 'title.png'))
if __name__=='__main__':render()

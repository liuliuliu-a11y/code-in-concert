"""When the Birds Rise / 群鸟起飞时 -- metric plan and concert pitch event writer.
Durations are in eighths. A bar of 7/8 contains seven units. The same timing
map drives the performance, the MIDI conductor track and the MV event sheet.
"""
from pathlib import Path
from dataclasses import dataclass,asdict
from collections import Counter
import bisect, math, json, csv, random, re
import numpy as np
import mido

ROOT=Path(__file__).resolve().parent
BUILD=ROOT/'build'
BUILD.mkdir(exist_ok=True)
SR=48000
NAMES={'cl':'单簧管','fl':'长笛','hp':'竖琴','vc':'大提琴','va':'中提琴','vn':'小提琴','cb':'低音提琴',
       'hn':'圆号','gl':'钟琴','fr':'框鼓','sh':'沙锤','bd':'大鼓','cy':'吊镲','tb':'铃鼓','sv':'独奏小提琴'}
ENG={'cl':'Clarinet','fl':'Flute','hp':'Concert harp','vc':'Cellos','va':'Violas','vn':'Violins','cb':'Contrabass',
       'hn':'French horn','gl':'Glockenspiel','fr':'Frame drums','sh':'Shaker','bd':'Concert bass drum','cy':'Suspended cymbal','tb':'Tambourine','sv':'Solo violin'}
GM={'cl':71,'fl':73,'hp':46,'vc':42,'va':41,'vn':48,'cb':43,'hn':60,'gl':9,'sv':40}
DRUMS={'L':41,'H':48,'x':37,'X':39,'B':36,'s':82,'t':54,'r':54,'c':49,'w':55,'W':57,'S':70}
PAN={'cl':-.145,'fl':.254,'hp':-.334,'vc':.345,'va':.08,'vn':-.413,'cb':.209,'hn':-.247,
     'gl':.435,'fr':.12,'sh':-.48,'bd':-.06,'cy':.295,'tb':-.24,'sv':-.232}
# downbeat, title, meter (in 8ths), tempo by bar, phrase dynamics
PLAN=[
 (0, '第一声',8,[62,68,72,66],[58,54,59,56]),
 (4, '林间应答',8,[84,86,87,85,88,90,87,83],[67,64,68,67,70,73,76,62]),
 (12,'迎风',8,[91,94,95,93,97,99,98,93],[72,73,70,67,74,76,81,74]),
 (20,'试翼',8,[100,104,108,103],[68,72,76,72]),
 (24,'掠过枝头',7,[115,116,118,119,120,121,122,119,123,124,125,126,128,130,132,118],
   [69,71,72,74,73,75,76,70,77,80,79,83,81,83,89,84]),
 (40,'越过山口',8,[104,104,105,102,106,107,108,102],[84,80,79,77,81,83,85,80]),
 (48,'第一片天空',8,[108,109,110,107,110,112,105,88],[86,85,88,83,88,90,82,70]),
 (56,'逆风',6,[76,74,73,72,75,77,72,65],[61,59,56,54,60,63,67,54]),
 (64,'重新聚拢',7,[103,107,110,114,119,123,127,115],[62,66,71,75,79,84,90,86]),
 (72,'群鸟起飞',8,[106,108,109,108,111,112,110,108],[91,88,87,84,90,92,94,89]),
 (80,'同一阵风',8,[112,112,114,111,114,114,108,102],[95,94,96,90,96,101,99,92]),
 (88,'滑翔',8,[102,96,88,76],[83,79,70,59]),
 (92,'回声',8,[72,70,68,67,61,55],[58,54,59,54,49,45]),
]
def key(name):
    return 12*(1+int(name[-1]))+'C D EF G A B'.index(name[0])+name.count('#')-name.count('b')
def label(m):
    return 'C C# D Eb E F F# G Ab A Bb B'.split()[m%12]+str(m//12-1)
def clamp(x,lo,hi):return max(lo,min(hi,x))

class Time:
    def __init__(self):
        self.bars=[];self.steps=[];self.dynamics=[];self.tempo=[];self.sign=[];self.section=[]
        t=.54; beat=0
        for first,name,meter,bpms,vols in PLAN:
            assert len(self.bars)==first and len(bpms)==len(vols)
            for j,bpm in enumerate(bpms):
                b=first+j;self.bars.append(beat);self.sign.append(meter)
                self.dynamics.append(vols[j]);self.section.append(name)
                if meter==7: w=np.array([1.067,.92,.984,1.051,.966,1.037,.975])
                elif meter==6: w=np.array([1.058,.972,.971,1.022,.945,1.04])
                else:w=np.array([1.042,.97,.983,1.012,.996,.982,1.004,1.011])
                if b in (0,1,4,12,56,60,92,93):
                    w[:5]*=np.array([1.095,1.041,1.05,.99,.864])
                if j==len(bpms)-1:w[-3:]*=[.962,1.035,1.19]
                if b in (3,11,39,55,63,71,87,91,96,97):
                    w[-4:]*=[.963,1.012,1.106,1.30]
                for length in w*meter/w.sum()*30/bpm:
                    self.steps.append(float(t));self.tempo.append(float(length)*2.)
                    t+=length;beat+=1
        self.steps.append(float(t));self.bars.append(beat)
        self.total=math.ceil((t+2.1)*30)/30
    def at(self,x):
        i=min(max(0,int(x)),len(self.steps)-2)
        return self.steps[i]+(x-i)*(self.steps[i+1]-self.steps[i])
    def time(self,b,x=0):return self.at(self.bars[b]+x)
    def tick(self,t):
        i=max(0,min(len(self.steps)-2,bisect.bisect_right(self.steps,t)-1))
        return int(round((self.steps[0]/self.tempo[0]+i*.5+(t-self.steps[i])/self.tempo[i])*1920))

@dataclass
class Event:
    b:int
    x:float
    dur:float
    who:str
    p:int
    v:int
    art:str
    gain:float
    shape:str
    t:float=0.
    sec:float=0.
    link:bool=False
    thru:bool=False
    voice:str=''
    def pitch(self):return label(self.p)

class Score:
    def __init__(self):
        self.clock=Time()
        self.ev=[]
        self.rng=random.Random(2412017)
    def put(self,b,x,who,n,d=1,v=0,art='bow',gain=0,shape='',delay=0,voice=''):
        assert who in NAMES
        n=key(n) if isinstance(n,str) else n
        assert 0<=n<=127 and x>=0 and d>0 and x<self.clock.sign[b]+.00001,(b,x,n)
        vel=int(clamp(round(self.clock.dynamics[b]+v+self.rng.uniform(-2.,2.)),24,122))
        self.ev.append(Event(b,float(x),float(d),who,n,vel,art,float(gain),shape,float(delay),voice=voice))
    def phrase(self,b,who,text,gain=0,vel=0,x=0,art='bow',check=True,voice=''):
        # ! accent, ~ echo, * short, < open out, > recede, ^ tenuto. '+' rolls a harp chord.
        for word in text.split():
            n,_,s=word.partition(':'); dur=float(s or 1.)
            marks=n[:len(n)-len(n.lstrip('!~*<>^'))]; n=n[len(marks):]
            if n not in ('-','_'):
                notes=n.split('+')
                assert len(notes)==1 or who=='hp',(who,b,n)
                for i,name in enumerate(notes):
                    a='short' if '*' in marks and art=='bow' else art
                    dynamic=vel+(5 if '!' in marks else 0)-(7 if '~' in marks else 0)
                    if dur<.9:dynamic-=4
                    if x==0:dynamic+=1.8
                    if x==self.clock.sign[b]-1:dynamic-=1.4
                    if n!=notes[-1] and i!=len(notes)-1:dynamic-=3.5
                    self.put(b,x,who,name,dur,dynamic,a,gain,marks,
                        i*(.019 if self.clock.dynamics[b]>78 else .028),voice)
            x+=dur
        if check:assert abs(x-self.clock.sign[b])<.0001,(b,who,text,x,self.clock.sign[b])
    def finish(self):
        c=self.clock; rng=self.rng
        for n in self.ev:
            w=n.who
            n.t+=c.time(n.b,n.x)+rng.gauss(0,.0065 if w in ('cl','fl','hn','sv') else .0051)
            n.t+=dict(cl=.005,fl=.007,hp=-.003,vc=.007,cb=-.006,hn=.012,va=.002,vn=.005,fr=-.005,sh=.003).get(w,0)
            if '!' in n.shape:n.t+=.008
            n.sec=c.time(n.b,n.x+n.dur)-c.time(n.b,n.x)
        # One breath or one bow follows a single line. Overlaps only denote transitions.
        for w in ('cl','fl','hn','vc','vn','va','cb','sv'):
            line=sorted((n for n in self.ev if n.who==w),key=lambda n:n.t)
            for n,z in zip(line,line[1:]):
                dist=(c.bars[z.b]+z.x)-(c.bars[n.b]+n.x+n.dur)
                assert dist>-.00001,('collision',w,n,z)
                if abs(dist)<.0001:
                    if n.art==z.art=='bow' and n.p!=z.p and '^' not in n.shape:
                        n.thru=True;z.link=True
                    n.sec=z.t-n.t
            for n in line:
                if n.art=='short':n.sec*=rng.uniform(.62,.79)
                elif n.art=='pizz':n.sec*=.92
                elif not n.thru:n.sec=max(.075,n.sec-min(.092,n.sec*.14))
        for n in self.ev:
            n.t=round(n.t,6);n.sec=round(n.sec,6)
            if n.art not in ('bow','short','pizz','trem') and n.who in GM:raise ValueError(n)
        self.ev.sort(key=lambda n:(n.t,n.who,n.p))
        return self
    def save(self):
        out={'duration':self.clock.total,'sampleRate':SR,
            'bars':[dict(index=i+1,section=self.clock.section[i],start=round(self.clock.time(i),6),end=round(self.clock.time(i+1),6),eighths=self.clock.sign[i]) for i in range(len(self.clock.sign))],
            'notes':[dict(asdict(n),instrument=NAMES[n.who],pitch=n.pitch()) for n in self.ev]}
        (BUILD/'performance.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
        with (BUILD/'events.csv').open('w',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f);wr.writerow(['触发秒','时值秒','小节','小节内起点(八分音符，0起)','声部','音高','MIDI音高','力度','奏法','所属段落'])
            for n in self.ev:wr.writerow([n.t,n.sec,n.b+1,n.x,NAMES[n.who],n.pitch() if n.who in GM else '',n.p,n.v,n.art,self.clock.section[n.b]])
        write_midi(self)
        print(len(self.ev),'notes',len(self.clock.sign),'bars',self.clock.total,'sec',dict(Counter(n.who for n in self.ev)))
        print('section times',[(n,round(self.clock.time(b),2)) for b,n,*_ in PLAN])
def write_midi(score):
    c=score.clock
    f=mido.MidiFile(type=1,ticks_per_beat=1920)
    mm=mido.MetaMessage; m=mido.Message
    def add(name,seq):
        t=mido.MidiTrack();t.append(mm('track_name',name=name));f.tracks.append(t)
        last=0
        for pos,priority,msg in sorted(seq,key=lambda i:(i[0],i[1])):
            tick=c.tick(pos)
            msg.time=tick-last
            assert msg.time>=0
            t.append(msg);last=tick
        t.append(mm('end_of_track',time=max(0,c.tick(c.total)-last)))
    cond=[(0,0,mm('key_signature',key='Em'))]
    for i,step in enumerate(c.tempo):
        cond.append((0 if i==0 else c.steps[i],1,mm('set_tempo',tempo=round(step*1e6))))
    for i,(b,_,meter,*_) in enumerate(PLAN):
        cond.append((c.time(b),1,mm('marker',text=f'{i+1:02} / Bar {b+1}')))
        if i==0 or PLAN[i-1][2]!=meter:
            num,den={8:(4,4),7:(7,8),6:(3,4)}[meter]
            cond.append((c.time(b),0,mm('time_signature',numerator=num,denominator=den)))
    add('When the Birds Rise / Codex',cond)
    for w in NAMES:
        notes=[n for n in score.ev if n.who==w]
        if not notes:continue
        ch=list(GM).index(w) if w in GM else 9
        if w in GM and ch==9:ch=10
        seq=[]
        if w in GM:
            seq+=[(0,1,m('program_change',channel=ch,program=GM[w])),
                  (0,1,m('control_change',channel=ch,control=10,value=round(64+63*PAN[w])))]
        same={}
        for n in reversed(notes):
            off=min(n.t+n.sec,same.get(n.p,c.total)-.004)
            same[n.p]=n.t
            assert off>n.t,(n,off)
            v=round(clamp(n.v*10**(n.gain/43.),1,127))
            seq.append((n.t,2,m('note_on',channel=ch,note=n.p,velocity=v)))
            seq.append((off,1,m('note_off',channel=ch,note=n.p,velocity=36)))
        add(ENG[w],seq)
    f.save(BUILD/'When_the_Birds_Rise.mid')
if __name__=='__main__':
    c=Time();print(c.total,[(k,round(c.time(k),2)) for k,*_ in PLAN])

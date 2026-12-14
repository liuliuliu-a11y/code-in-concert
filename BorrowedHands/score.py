"""借来的手 | Borrowed Hands — original piano score, in 6/8.
One row is a bar. Durations after : are in eighth notes. + is a chord, . a rest.
! accents a note, ~ makes it an echo. Field 5 is the damper change in the bar.
"""
import numpy as np
import json, math, itertools
import mido
from pathlib import Path
from dataclasses import dataclass, asdict

ROOT = Path(__file__).resolve().parent
BUILD = ROOT/'build'
BUILD.mkdir(exist_ok=True)
BARS=[]
def bar(seconds, nuance, left, right, pedal=()):
    BARS.append((seconds,nuance,left,right,pedal))

# I. 掌心 · a question with no downbeat under it
bar(3.65,57, '.:6', 'A4 D5:1.5 E5:0.5 F5:2 E5')
bar(3.38,51, 'D3:2 A3:2 E4:2', 'A4:3 .:1 A4 C5')
bar(3.48,55, 'Bb2:2 F3 A3:2 F3', 'D5:2 C5 A4:2 F4')
bar(3.78,47, 'A2:2 E3:2 A3:2', 'E4:2 .:1 A4:1.5 Bb4:0.5 A4', (3,))
# II. 探问 · the theme, now with the weight of a bass line
bar(2.94,64, 'D2 A2 D3 F3:2 E3', 'A4 D5:1.5 E5:0.5 F5!:2 E5')
bar(2.76,61, 'C3 G3 A3 E4:2 G3', 'C5:3 A4:1.5 G4:0.5 A4')
bar(2.93,65, 'Bb2 F3 D4 C4:2 A3', 'D5:2 C5 A4 F4 G4')
bar(3.07,56, 'A2 F3 A3 C4:2 F3', 'A4:3 .:1 F4 A4')
bar(2.81,64, 'G2 D3 Bb3 D4:2 A3', 'Bb4:1.5 A4:0.5 G4 D5:2 C5')
bar(2.87,66, 'F2 C3 A3 D4:2 C4', 'A4:1.5 G4:0.5 A4 C5 D5 F5')
bar(2.90,72, 'E2 Bb2 E3 G3:2 E3', 'G5:2 F5 E5 D5 Bb4')
bar(3.54,57, 'A2 E3 A3 C#4:2 E3', 'D5:2 E5 C#5:2 .', (3,))
# III. 有了重量 · little countermelodies in the thumb
bar(2.68,68, 'D2 A2 F3 E3 D3 A2', 'F4+A4 D5:1.5 E5:0.5 A4+F5:2 E5')
bar(2.63,65, 'C2 G2 E3 A3 G3 E3', 'G4+C5:2 E5 A5:1.5 G5:0.5 E5')
bar(2.64,70, 'Bb1 F2 D3 F3 A3 D4', 'F4+D5:2 C5 F4+A4:1.5 C5:0.5 D5')
bar(2.72,64, 'A2 E3 A3 C#4 A3 E3', 'E5:2 D5 G4+C#5:2 A4', (3,))
bar(2.52,71, 'G2 D3 G3 Bb3 D4 G3', 'D4+Bb4:2 D5 G5:1.5 F5:0.5 D5')
bar(2.54,69, 'F2 C3 A3 C4 A3 F3','A4+F5:1.5 E5:0.5 D5 C5 A4 F4')
bar(2.67,68, 'Bb2 F3 Bb3 G2 D3 Bb3', 'A4 D5 F5 D5:1.5 C5:0.5 Bb4',(3,))
bar(3.22,59, 'C3 G3 C4 E4:2 .', 'G4+D5:2 C5 C5:2 .',(3,))
# IV. 倒影 · F major, a new lilting figure in the high register
bar(2.59,65, 'F2:2 C3+A3 . C3+A3:2', '. C5 F5 A5:1.5 G5:0.5 F5')
bar(2.47,63, 'E2:2 C3+G3 . C3+G3:2', 'E5:1.5 F5:0.5 G5 C5:2 A4')
bar(2.43,69, 'D2 A2 D3 F3 A3 C4', 'D5 F5 A5 C6:2 A5')
bar(2.60,63, 'C3:2 F3+A3 . F3+A3:2', 'G5:1.5 F5:0.5 E5 F5:2 C5')
bar(2.44,68, 'Bb2 F3 A3 D4 A3 F3', 'D5:1.5 C5:0.5 D5 F5 A5:0.66 Bb5:0.34 C6')
bar(2.40,74, 'A2 E3 A3 C#4 A3 G3','Bb5:2 A5 E5+G5:1.5 F5:0.5 E5')
bar(2.50,77, 'D2 A2 D3 C2 G2 C3', 'F5:1.5 A5:0.5 D6 G5:1.5 F5:0.5 E5',(3,))
bar(2.99,64, 'Bb1 F2 Bb2 A2 E3 A3', 'D5:2 C5 C#5:2 .',(3,))
# V. 潮 · shorts against the long line, consecutive inversions
bar(2.35,74, 'D2 A2 D3 F3 E3 D3', 'F4+A4 D5 E5 F5:1.5 E5:0.5 D5')
bar(2.26,78, 'E2 Bb2 G3 Bb3 G3 E3', 'G4+Bb4 E5 F5 G5:1.5 F5:0.5 E5')
bar(2.23,82, 'F2 C3 F3 A3 C4 A3', 'A4+C5 F5 G5 A5 G5:0.5 F5:0.5 E5:0.5 F5:0.5')
bar(2.18,85, 'G2 D3 G3 Bb3 D4 Bb3', 'Bb4+D5 G5 A5 Bb5:2 A5:0.5 G5:0.5')
bar(2.17,86, 'Bb1 F2 Bb2 D3 F3 A3','D5+F5:2 A5 C6:1.5 A5:0.5 F5')
bar(2.19,83, 'G2 D3 G3 Bb3 G3 D3','Bb4+E5:2 G5 Bb5:1.5 G5:0.5 E5')
bar(2.41,88, 'A1 E2 A2 D3 F3 A3','A4+D5:1.5 E5:0.5 F5:0.5 E5:0.5 D5:0.5 F5:0.5 A5 D6')
bar(3.58,81, 'A1+A2 E3 A3 C#4:2 .', 'E5+C#6:2 A5 E5:1.5 .:1.5',(3,)) # cadence
# VI. 第一次天亮 · the same opening, F raised to F sharp
bar(2.49,94, 'D2+D3 A2 D3 F#3 A3 D4','F#4+A4 A4+D5:1.5 B4+E5:0.5 A4+F#5!:2 A4+E5')
bar(2.43,87, 'C#2 A2 E3 A3 C#4 A3', 'C#5+E5:2 F#5 C#5+A5:1.5 G5:0.5 E5')
bar(2.43,91, 'B1 F#2 B2 D3 F#3 B3', 'B4+D5 F#5 A5 F#5+B5:2 A5')
bar(2.56,83, 'A1 E2 A2 D3 F#3 A3', 'D5+F#5:2 E5 A4+D5:2 A4')
bar(2.47,90, 'G1 D2 G2 B2 D3 G3', 'G4+B4 D5 F#5 B4+G5:2 F#5')
bar(2.45,88, 'F#2 A2 D3 F#3 A3 D4', 'A4+E5:1.5 D5:0.5 E5 D5+F#5 A5 D6')
bar(2.69,98, 'E2 B2 E3 G3 B3 D4', 'G5+E6!:1.5 D6:0.5 B5:0.5 A5:0.5 G5 B5:0.5 A5:0.5 G5')
bar(3.27,80, 'A1 E2 A2 G3:2 E3', 'A4+F#5:1.5 E5:0.5 D5 A4+E5:2 .',(3,))
# VII. 松开 · fragments left behind
bar(2.88,72, 'G2 D3 B3 A3:2 G3', 'A4 D5:1.5 E5:0.5 F#5:2 E5')
bar(2.91,68, 'F#2 D3 A3 D4:2 A3', 'D5:2 A4 F#4:2 A4')
bar(3.01,67, 'E2 B2 G3 D4:2 B3', 'B4:2 A4 G4 D5 F#5')
bar(3.06,62, 'D2 A2 F#3 A3:2 D3', 'E5:1.5 D5:0.5 A4 A4:2 .')
bar(3.08,61, 'G2 D3 Bb3 D4:2 G3','D5:2 C5 Bb4:2 A4')
bar(3.03,55, 'D2 A2 D3 F#3:2 A3', 'A4:2 G4 F#4:2 E4')
bar(3.22,53, 'E2 B2 G3 B3:2 G3', 'D4 G4 A4 B4:2 A4')
bar(3.93,48, 'A2 E3 A3 E3:2 .', 'G4:2 E4 C#4:2 .',(3,))
# VIII. 归还 · right hand asks; the answer passes to the left
bar(3.83,53, '.:6','A4 D5:1.5 E5:0.5 F5:2 E5')
bar(3.60,46, 'D3:2 A3:2 .:2','A4:3 .:3')
bar(3.76,55, 'A3 D4:1.5 E4:0.5 F#4:2 E4','.:6')
bar(4.22,46, 'D4!:4 .:2','.:2 F#4 A4:2 E5~')
bar(3.55,45, 'D2:2 A2:2 F#3:2', 'D5:3 .:1 A4~ E5~')
bar(4.70,44, 'D3+A3:4 .:2', 'F#4+A4+D5:4 .:2')
SECTIONS=[0,4,12,20,28,36,44,52,58]
def pitch(s):
    return 12*(int(s[-1])+1)+'C D EF G A B'.index(s[0])+s.count('#')-s.count('b')
def pname(n):
    return 'C C# D Eb E F F# G Ab A Bb B'.split()[n%12]+str(n//12-1)

@dataclass
class Note:
    t:float
    up:float
    m:int
    v:int
    hand:int
    bar:int
    chord:int
    finger:int=0

def make():
    rng=np.random.default_rng(403)
    clock=.72
    notes=[]; bars=[]; pedals=[]; tempi=[]; chord=0
    for k,(sec,v,L,R,pedal) in enumerate(BARS):
        bars.append(round(clock,6))
        # rubato at the dotted pulse and a small breath before each barline
        weights=np.array([1.04,.965,.97,1.025,.95,1.05])
        if k in (3,11,19,27,35,43,51,55,57): weights *= [.97,.94,.97,1,1.05,1.41]
        # Hesitate on the expressive dissonance, hurry the little turns.
        if k in (0,4,12,36,44,52,54): weights *= [1.05,.97,.92,1.125,.9,1.06]
        if k in (24,30,34,42): weights *= [1.07,1.01,.965,.945,.96,1.07]
        if k==35:weights *= [.94,.93,.94,1.,1.01,1.32]
        w=weights*sec/sum(weights)
        timeline=np.r_[0,w.cumsum()]+clock
        def on(x):return float(np.interp(x,np.arange(7),timeline))
        for i in range(6):tempi.append([on(i),float(w[i]*2)])
        for p in (0,*pedal):
            off=on(p)+(.025 if k not in (4,36,52,54) else -.055)
            pedals += [(off,0),(off+.067,1)]
        for side,part in enumerate([L,R]):
            x=0.
            for symbol in part.split():
                a,_,d=symbol.partition(':'); dur=float(d or 1)
                if a!='.':
                    pitches=sorted(pitch(p.strip('!~')) for p in a.split('+'))
                    chord+=1
                    accent=(4 if x in (0,3) else 0)+(-3 if x>4.5 else 0)
                    accent+=5*a.count('!')-8*a.count('~')
                    base=v+accent+int(rng.integers(-2,3))
                    if side==0 and k!=54 and k!=55:
                        base-= (12 if x==0 else 19) if v>70 else (10 if x==0 else 15)
                        if x in (2,3):base+=3
                    if side==0 and 27<=k<36:base-=3 if x else 1
                    if side:
                        if dur<.72:base-=5
                        if k in (0,4,12,36,44,52):base+=int(np.interp(x,[0,1,2.5,3,5],[-4,1,0,3,-4]))
                        if k in (3,7,11,15,19,23,27,35,43,51):base-=int(x*.96)
                    t=on(x)+rng.normal(0,.006)+(.013 if side else -.006)
                    if side and (x==3 or dur>=2): t+=.010
                    if k==57 and side:t+=.06
                    for j,m in enumerate(pitches):
                        lag=j*(.046 if k==57 else .014)
                        vel=base-((len(pitches)-1-j)*10 if side else j*6)
                        length=on(x+dur)-on(x)
                        span=min(length*.91, .64 if not side else 1.21)
                        if k in [0,52,54,55,57]: span=length*.89
                        if k==57:span=3.28
                        notes.append(Note(round(t+lag,5), round(t+span,5),m,max(21,vel),side,k,chord))
                x+=dur
            assert abs(x-6)<1e-6,(k+1,part,x)
        clock+=sec
    pedals.append((clock+1.08,0))
    length=math.ceil((clock+2.8)*30)/30
    notes.sort(key=lambda n:n.t)
    for hand in (0,1):
        group=[list(g) for _,g in itertools.groupby((n for n in notes if n.hand==hand),lambda n:n.chord)]
        for c,nxt in zip(group,group[1:]):
            leap=min(abs(i.m-j.m) for i in c for j in nxt)
            for n in c:
                # Clear the keys before displacing the hand for a leap.
                n.up=round(min(n.up,nxt[0].t-min(.32,.033+.015*leap,(nxt[0].t-n.t)*.62)),5)
    return notes,bars,pedals,length,tempi

def export(notes,bars,pedals,length,tempi):
    data=dict(bars=bars,pedal=pedals,seconds=length,sections=SECTIONS,notes=[asdict(n) for n in notes])
    (BUILD/'performance.json').write_text(json.dumps(data,indent=1),encoding='utf8')
    ppq=960
    f=mido.MidiFile(type=1,ticks_per_beat=ppq)
    tx,tw=zip(*tempi)
    def ticks(t):
        if t<=tx[0]: return round(t/tw[0]*ppq)
        i=min(len(tx)-1,np.searchsorted(tx,t,side='right')-1)
        return round(ppq*(tx[0]/tw[0]+i*.5+(t-tx[i])/tw[i]))
    def add(title,events):
        track=mido.MidiTrack(); f.tracks.append(track)
        track.append(mido.MetaMessage('track_name',name=title))
        last=0
        for t,msg in sorted(events,key=lambda e:e[0]):
            pos=ticks(t); msg.time=pos-last;last=pos;track.append(msg)
        track.append(mido.MetaMessage('end_of_track',time=ticks(length)-last))
    score=[(0,mido.MetaMessage('time_signature',numerator=6,denominator=8,clocks_per_click=36)),(0,mido.MetaMessage('key_signature',key='Dm')),(bars[36],mido.MetaMessage('key_signature',key='D'))]
    for i,(t,w) in enumerate(tempi):
        score.append((t if i else 0,mido.MetaMessage('set_tempo',tempo=round(w*1e6))))
    for i,k in enumerate(SECTIONS[:-1]):score.append((bars[k],mido.MetaMessage('marker',text=f'Section {i+1}')))
    add('Borrowed Hands / Codex',score)
    for side in (1,0):
        seq=[(0,mido.Message('program_change',channel=side,program=0))]
        seq.extend((t,mido.Message('control_change',channel=side,control=64,value=127*b)) for t,b in pedals)
        for n in notes:
            if n.hand==side:
                seq.extend([(n.t,mido.Message('note_on',channel=side,note=n.m,velocity=n.v)),(n.up,mido.Message('note_off',channel=side,note=n.m,velocity=40))])
        add(['Left','Right'][side],seq)
    f.save(BUILD/'BorrowedHands.mid')
    print(len(notes),'attacks.',len(bars),'bars.',length,'s.',[bars[i] for i in SECTIONS[:-1]],'pitch',min(n.m for n in notes),max(n.m for n in notes),'velocity',min(n.v for n in notes),max(n.v for n in notes))
if __name__=='__main__':export(*make())


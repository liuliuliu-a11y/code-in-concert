"""群鸟起飞时 / When the Birds Rise. Concert pitch. All melodies and figures written for this piece.

Bar indices are zero based. A duration after : is a count of eighth notes.
- is a rest. ! leans on the note, ~ is an echo, * is detached,
< swells, > tapers and ^ asks for a fresh articulation on the following note.
The numbers after a phrase set relative balance (dB) and touch (velocity offset).
"""
from conductor import Score, key, label, PLAN

# Harmonic colours from the bass up. The digit patterns in weave() are fingerings
# on this collection, not samples of pre-recorded loops.
NOTES={
 'Em':'E2 B2 E3 G3 B3 E4 F#4 G4 B4 D5 E5 G5',
 'C':'C2 G2 C3 E3 G3 B3 D4 E4 G4 B4 D5 E5',
 'D':'D2 A2 D3 F#3 A3 D4 E4 F#4 A4 D5 E5 F#5',
 'Ds':'D2 A2 D3 G3 A3 D4 E4 G4 A4 D5 E5 G5',
 'D7':'D2 A2 D3 F#3 A3 C4 D4 F#4 A4 C5 D5 F#5',
 'G':'G2 D3 G3 B3 D4 G4 A4 B4 D5 G5 A5 B5',
 'G/B':'B1 G2 B2 D3 G3 B3 D4 G4 A4 B4 D5 G5',
 'G/D':'D2 G2 D3 G3 B3 D4 G4 B4 D5 G5 A5 B5',
 'D/F#':'F#2 A2 D3 F#3 A3 D4 E4 F#4 A4 D5 E5 F#5',
 'Am':'A1 E2 A2 C3 E3 A3 B3 C4 E4 G4 A4 C5',
 'Am/C':'C2 E2 A2 C3 E3 A3 B3 C4 E4 G4 A4 C5',
 'Bm':'B1 F#2 B2 D3 F#3 B3 D4 F#4 A4 B4 D5 F#5',
 'B':'B1 F#2 B2 D#3 F#3 A3 B3 D#4 F#4 A4 B4 D#5',
 'A':'A1 E2 A2 C#3 E3 A3 B3 C#4 E4 G4 A4 C#5',
 'A/C#':'C#2 E2 A2 C#3 E3 A3 B3 C#4 E4 G4 A4 C#5',
 'A7':'A1 E2 A2 G3 A3 C#4 E4 G4 A4 B4 C#5 E5',
 'F':'F2 C3 F3 A3 C4 E4 G4 A4 C5 E5 G5 A5',
 'Eb':'Eb2 Bb2 Eb3 G3 Bb3 D4 F4 G4 Bb4 D5 F5 G5',
 'Bb':'Bb1 F2 Bb2 D3 F3 Bb3 C4 D4 F4 A4 Bb4 D5',
 'Cm':'C2 G2 C3 Eb3 G3 C4 D4 Eb4 G4 C5 D5 Eb5',
 'Gm':'G2 D3 G3 Bb3 D4 G4 A4 Bb4 D5 G5 A5 Bb5',
 'Gm/D':'D2 G2 D3 G3 Bb3 D4 G4 Bb4 D5 G5 A5 Bb5',
 'Em/B':'B1 E2 B2 E3 G3 B3 E4 F#4 G4 B4 E5 G5',
 'C/E':'E2 G2 C3 E3 G3 B3 D4 E4 G4 B4 D5 E5',
 'E':'E2 B2 E3 G#3 B3 E4 F#4 G#4 B4 D5 E5 G#5',
 'C/D':'D2 G2 D3 E3 G3 C4 D4 E4 G4 C5 D5 E5',
 'G6':'G2 D3 G3 B3 D4 E4 G4 A4 B4 D5 E5 G5'}
T={name:[key(n) for n in names.split()] for name,names in NOTES.items()}

def weave(s,b,chord,pattern,g=-6,v=0,shift=0):
    x=0
    for a in pattern.split():
        sym,_,dur=a.partition(':'); d=float(dur or 1)
        for i,ch in enumerate(sym):
            if ch=='-':continue
            m=T[chord][int(ch,16)]
            off=(3 if x==0 else 1 if x==3 or x==6 else -2)-i*1.1
            gain=g+(.1 if x==0 else -.45 if x==2 or x==5 else 0)
            s.put(b,x,'hp',m+shift,d,v+off,'bow',gain,delay=.016*i)
        x+=d
    assert abs(x-s.clock.sign[b])<1e-5,('hp',b,pattern,x)

def line(s,w,start,rows,g=0,v=0,a='bow'):
    for i,item in enumerate(rows):
        if not item:continue
        if isinstance(item,str): p=item;offset=0
        else:p,offset=item
        s.phrase(start+i,w,p,g+offset,v,art=a)

def hit(s,b,pos,letter,v=0,g=-10,d=.65):
    from conductor import DRUMS
    who={'L':'fr','x':'fr','H':'fr','X':'fr','s':'sh','S':'sh','B':'bd','c':'cy','w':'cy','W':'cy','t':'tb','r':'tb'}[letter]
    s.put(b,pos,who,DRUMS[letter],d,v,letter,g)

def opening(s):
    # I. B to G is the call. The flute borrows its ending and turns it upwards.
    line(s,'cl',0,[
      'B3:1.5 <G4:2.5 F#4:0.5 E4:0.5 >D4:2.5 -:0.5',
      ('-:5 G3 A3 B3',-4),
      'C4:3 B3 A3:1.5 G3:0.5 B3:2',
      '>A3:3 -:3 ~F#3 ~A3'])
    line(s,'fl',1,[
      'B4:1.5 G5:2.5 F#5:0.5 E5:0.5 >D5:3',
      ('-:3 G4:0.5 A4:0.5 B4:2.5 -:1.5',-3),
      ('-:1 A4 B4 <D5:2.5 E5:0.5 F#5:1.5 -:0.5',-2)],-1)
    line(s,'hp',1,['E3+B3:4 -:2 G4 B4','C3 G3 D4 E4:2 - G3 B3','D3 A3 E4 F#4:2 -:2 ~A4'],-5,1)
    line(s,'vc',2,['<C3:6 B2:2','D3:3 >A2:3 -:2'],-5,-3)
    # First exchange. The harp alternates with falling pizzicato drops.
    line(s,'cl',4,[
      'B3:1.5 !G4:2.5 F#4:0.5 E4:0.5 D4:2 E4',
      'B3:2.5 A3:0.5 B3 E4:2 G4 A4',
      ('>G4:3 -:3 D4 E4',-4),
      ('F#4:2 E4 D4 >A3:2 -:2',-3),
      'E4:1.5 C5:2.5 B4 A4:1.5 G4:0.5 E4',
      'D4:2 G4 A4 B4:2.5 A4:0.5 G4',
      ('F#4:3 -:1 D4 E4 A4 F#4',-2),
      '>E4:4 -:2 B3 A3'])
    line(s,'fl',4,[
      ('-:5 ~B4 E5:0.5 F#5:0.5 G5',-4),
      ('G5:2 -:3 ~G5:0.5 F#5:0.5 E5 D5',-4),
      'D5:1.5 !B5:2.5 A5:0.5 G5:0.5 F#5:2 D5',
      'E5:2.5 F#5:0.5 E5 D5:2 A4 B4',
      ('C5:2.5 -:3.5 G5 E5',-3.2),
      ('D5:3 -:2 B4 D5 G5',-3.2),
      'A5:2 G5:0.5 F#5:0.5 E5 !F#5:2 E5 D5',
      'B4:4.5 -:1.5 *G4 *A4'],-.5)
    line(s,'vc',4,['E2:3 B2:2 - E3:2','C3:3 G2:3 -:2','G2:3 D3:3 G3:2','F#2:3 A2:2 D3:3',
       'A2:3 E3:3 A3:2','B2:3 G3:2 D3:3','D3:2 A2:2 D3:3 -','E2:4 -:2 G2 B2'],-4,-1,'pizz')
    line(s,'vn',5,['-:3 E5:2 - *D5 -','-:3 B4:2 - *A4 -','-:3 A4:2 - *F#4 -','-:3 E5:2 - *E5 -',
      '-:3 D5:2 - *B4 -','- A4 D5 - - A4 D5 -'], -9,-6,'pizz')
    for j,(ch,pat) in enumerate(zip(['Em','C','G','D/F#','Am','G/B','D','Em'],
        ['1 3 4 7:2 5 4 3','1 3 5 7 6 5 4 3','0 1 3 4 6 5 3 1','0 2 4 6:2 5 4 2',
         '1 2 4 57:2 4 3 2','1 3 4 6 7 6 4 3','0 2 4 5 6 7 4 2','1 3 4 57:2 - 4 3'])):weave(s,4+j,ch,pat,-5.9)
    line(s,'va',8,['C4:5 E4:3','D4:4 B3:4','A3:3 D4:2 C4:3','>B3:6 -:2'],-10,-6)
    # II. The cellos sing the melody from below. Wind answers occupy the gaps.
    line(s,'vc',12,[
       'B2:1.5 !G3:2.5 F#3:0.5 E3:0.5 D3:2 E3',
       'C3:2 G3:2 A3:1.5 G3:0.5 E3:2',
       'B2:1.5 <G3:2.5 A3 B3:2 D4',
       '>C4:3 B3 A3:3 -',
       'A3:1.5 E4:2.5 D4:0.5 C4:0.5 B3:2 A3',
       'G3:2 D4:2 B3:1.5 A3:0.5 G3:2',
       'F#3:1.5 A3:0.5 D4:2 F#4:1.5 E4:0.5 D4:2',
       '>B3:4 G3:2 E3:1.5 -:0.5'],.4,1)
    line(s,'cl',12,[
        ('-:4 B3 E4 G4 B4',-2.5),'A4:2.5 G4:0.5 E4 D4:2 E4 G4',
        ('G4:3 >F#4:2 -:3',-2),'D4 E4 F#4 A4 C5:2 A4 F#4',
        ('E4:4 -:2 A3 E4',-2),'G4:2 - D4:0.5 E4:0.5 G4 A4 B4 D5',
        'D5:2 C5 B4 A4:2 F#4 A4','>G4:4 -:1 *E4 *F#4 *G4'],-3.2,-1)
    line(s,'fl',12,[
        '-:2 *G5 *B5 -:2 *A5 *G5','-:4 G5:0.5 A5:0.5 G5 E5:1.5 -:0.5',
        '-:2 *D5 *G5 -:2 *B5 *A5','>A5:3 -:3 *F#5 *D5',
        '-:3 E5 A5:2 G5:0.5 E5:0.5 D5','B4:2 -:4 G5:0.5 A5:0.5 B5',
        'A5:2 - *D5 F#5 G5 A5 C6','B5:1.5 A5:0.5 G5:2 E5:3 -'],-5,-2)
    line(s,'cb',12,['G2:4 -:2 D3:2','C2:4 -:2 E2:2','B1:4 -:2 G2:2','D2:4 -:2 F#2:2',
                        'A1:4 - E2 A2:2','B1:4 - D2 G2:2','D2:3 A2:3 F#2:2','E2:4 B1:2 -:2'],-5.4,0,'pizz')
    line(s,'va',12,['D4:4 B3:3 -','E4:4 G3:3 -','D4:3 E4:2 D4:3','F#4:2 D4:2 A3:3 -',
                       'E4:4 G3:4','D4:3 B3:3 G3:2','A3:3 D4:3 C4:2','B3:6 -:2'],-9,-4)
    for j,ch in enumerate(['G','C','G/B','D7','Am','G/B','D7','Em']):
        weave(s,12+j,ch,['1 3 4 6 5 4 3 4','1 2 4 57:2 6 4 2','2 3 4 68:2 7 6 4','1 2 3 5 6 4 3 2',
                         '2 4 5 7 8 6 4 3','1 3 4 6 7 6 4 3','1 2 4 6 7 8 6 4','1 3 4 5 7 8 7 4'][j],-6.5)
    line(s,'vn',14,['-:4 <B4:4','A4:3 F#4:2 D4:3','E4:2 A4:2 C5:3 B4','B4:3 D5:3 G4:2',
                       '<A4:3 C5:3 F#5:2','>E5:5 -:3'],-9,-4)
    # Gathering. Split the running figure between three desks.
    line(s,'cl',20,['*E4 *F#4 G4:1.5 B4:0.5 -:2 *A4 *G4','-:2 *E4 *G4 A4 B4 C5:2',
       '*F#4 *G4 A4:2 -:2 A4 B4','D#5:2 F#5:2 B4:2 -:2'],-1)
    line(s,'fl',20,['-:3 *E5 *G5 *B5 A5:2','C6:2 B5:0.5 A5:0.5 G5 -:2 *A5 *G5',
       '-:2 *D5 *F#5 A5 B5 D6:2','B5:1.5 A5:0.5 F#5:2 D#5:2 - *B4'],-1.6)
    line(s,'vc',20,['E2 B2 E3 - B2 E3 G3 -','C3 - G2 C3 E3 - G3 E3',
       'D2 A2 D3 - A2 D3 F#3 A3','B2 F#3 B3 - D#3 F#3 B2:2'],-4,0,'short')
    line(s,'va',20,['- E4 - B3 - G4 - B3','- G3 - C4 - E4 - G3',
       '- D4 - A3 - D4 - F#4','B3 F#4 - D#4 - B3 - F#3'],-6,0,'short')
    for j,ch in enumerate(['Em','C','D','B']):
        weave(s,20+j,ch,['2 - 4 57:2 4 - 3','1 - 4 57:2 4 - 3','2 3 4 6 7 8 7 5','2 4 6 7 8 9 - 6'][j],-5)
        for pos,hitname in [(0,'L'),(3,'x'),(6,'H')]:hit(s,20+j,pos,hitname,-6,-9+j*.8)
        for pos in range(8):
            if j>=1:hit(s,20+j,pos,'s' if pos%2 else 'S',-4 if pos%2 else -9,-14)
    line(s,'gl',21,['-:6 C6:2','-:6 D6:2','-:4 F#5:2 -:2'],-12,-5)
    hit(s,23,4,'w',-4,-13,4)

def seven_pulse(s,b,chord,pattern,stage):
    # 3 + 2 + 2. The low and middle bows interlock without sharing the same onset grid.
    t=T[chord]
    def low(m,lo,hi):
        while m>hi:m-=12
        while m<lo:m+=12
        return m
    for j,c in enumerate(pattern):
        if c=='-':continue
        w='vc' if c.isdigit() else 'va'; k=int(c) if c.isdigit() else ord(c)-97
        m=low(t[k],37 if w=='vc' else 49,56 if w=='vc' else 70)
        if j==0 and m==48 and chord in ('C','C/D'):m=36
        s.put(b,j,w,m,1.1 if j in (0,3,5) else .77,
              0 if j in (0,3,5) else -5,'short',-5.1 if w=='vc' else -7.25)
    if stage>0:
        s.put(b,0,'cb',low(t[0],29,43),2.67,-1,'pizz',-6.15)
        if stage>1 and b%3!=2:s.put(b,5,'cb',low(t[1],31,45),1.62,-4,'pizz',-7.)
    # Sparse accents can continue even when the eighths are played by the other desks.
    if stage>=0:
        for j,a in enumerate(['L--x-H-','L-XH--x','L-xH-LX','L--H-x-'][b%4]):
            if a!='-':hit(s,b,j,a,-2 if j in (0,3,5) else -9,-6.9+min(stage,2)*.4)
        if stage or b%2:
            for j in range(7):
                hit(s,b,j,'s' if j%2 else 'S',-5 if j in (0,3,5) else -14,-13.5)
        if stage>1:
            for j in ([3,5] if b%2 else [0,5]):hit(s,b,j,'t',-4,-12.7)
    if stage>=2 and b%4==0:hit(s,b,0,'B',-8,-7.3)

def flight(s):
    # III. One player supplies the first three eighths, another turns the corner.
    line(s,'cl',24,[
      '*B3 *E4 *F#4 !G4:1.5 F#4:0.5 E4 D4',
      ('C#4:2 -:2 *E4 *A4 *G4',-4),
      'B3 D4 G4 A4:2 G4 F#4',
      ('*A4 - *F#4 -:2 *E4 *F#4',-4),
      'G4:1.5 F#4:0.5 E4 -:2 *B3 *E4',
      ('-:3 G4:1.5 E4:0.5 D4 C4',-1),
      '*C#4 *E4 *A4 B4:1.5 A4:0.5 G4 E4',
      'F#4:3 >D4:2 -:2',
      ('-:2 E4 G4:2 *C5 *B4',-3),
      ('A4:2 -:2 *F#4 *A4 *D5',-3),
      ('B4:1.5 A4:0.5 G4 E4:2 B3 D4',-2),
      ('G4:2 D4 -:2 *G4 *A4',-3),
      'C#5:1.5 B4:0.5 A4 E4:2 *A4 *B4',
      'C5:2 G4 E4:2 G4 E4',
      'G4:2 E4 D4:2 E4 G4',
      'F#4:1.5 G4:0.5 A4 C5 B4 A4:1.5 -:0.5'],-.6)
    line(s,'fl',24,[
      ('-:3 *B5 - *G5 *B5',-3.4),
      '*C#5 *E5 *F#5 A5:1.5 G5:0.5 E5 C#5',
      ('D5:2 -:2 *B5 - *G5',-4.3),
      '*A4 *D5 *E5 F#5:1.5 E5:0.5 D5 A4',
      ('-:3 B4 E5 G5 B5',-1),
      'A5:1.5 G5:0.5 E5 -:2 *B4 *D5',
      ('E5:2 - *C#5 *E5 A5:2',-3),
      'F#5:1.5 G5:0.5 A5 D6:2 -:2',
      'G5:2 E5 D5:2 *E5 *G5',
      'A5:2 F#5 E5:2 *D5 *F#5',
      'B5:2 G5 F#5:1.5 E5:0.5 D5 E5',
      'D5:3 -:2 *B4 *D5',
      'E5:2 A5 G5:2 E5 C#5',
      'E5:2 G5 B5:2 G5 E5',
      'D5:2 G5 C6:2 B5 G5',
      'A5 D6:2 >F#5:2 -:2'],-1)
    line(s,'vn',24,[
      '-:3 B4 - G4 -','-:3 E5 - C#5 -','-:3 D5 - B4 -','- F#4 - A4 - D5 -',
      'B4 - E5 - G5 - E5','G4 - C5 - E5 - D5','E4 - A4 - C#5 - E5','D5 F#5 A5 -:2 F#5 D5'],-7.3,-5,'pizz')
    line(s,'vn',32,[
       '<E5:3 G5:2 E5:2','F#5:3 A5:2 F#5:2','G5:2 B5 E5:2 D5 E5','>D5:5 -:2',
       'C#5:3 E5:2 G5:2','E5:3 G5:2 B5:2','G5:3 E5:2 D5 C5','D5:2 A4 F#4:2 >D5:2'],-4.6,-1)
    line(s,'hn',32,[
       '<G3:3 C4:3 -','A3:3 D4:3 -','B3:3 E4:2 D4:2','B3:4 -:3',
       'A3:5 C#4:2','C4:5 E4:2','G3:3 C4:4','A3:3 >D4:2 -:2'],-5,-3)
    colors=['Em','A','G/B','D','Em','C','A','D','C','D','Em','G/D','A7','C','C/D','D7']
    for i,ch in enumerate(colors):
        b=24+i
        seven_pulse(s,b,ch,['0-d2e1f','0e-1d2e','0d21e2f','0-d1e2-'][i%4],0 if i<4 else 1 if i<8 else 2)
        if i in (1,3,5,7,8,10,12,13,14,15):
            weave(s,b,ch,['1 3 4 57:2 4 3','-:2 3 5 7 8 7','1 2 4 6 7 5 4','2 - 4 6:2 8 7'][i%4],-7.4)
    for b,m in [(25,'A5'),(27,'F#5'),(31,'D6'),(35,'D6'),(38,'C6')]:
        s.put(b,3,'gl',m,2,-7,gain=-11.6)
    hit(s,31,3,'w',-6,-12,4)
    hit(s,39,0,'W',1,-9.8,7)

def horizon(s):
    # IV. The horn for the first four, the violins for the answer. The long phrase
    # begins with a falling step and a fourth, an inversion of the call.
    line(s,'hn',40,[
        '!E4:3 D4 G3:1.5 A3:0.5 B3:2',
        'A3 D4:4 - F#3 A3',
        'B3:3 A3 G3:2 E3 G3',
        '<D4:4 >B3:3 -',
        ('C4:4 A3:3 -',-4),('B3:3 G3 <B3:3 C4',-4),
        ('D4:4 A3:2 B3:2',-3.5),('A3:5 -:3',-4),
        ('G3:3 C4:3 G3:2',-4.2),('A3:3 D4:3 -:2',-4.2),
        ('B3:3 F#3 A3:2 B3:2',-4.2),('>G3:5 -:3',-4.2),
        'A3:1.5 E4:2.5 D4 C4:2 B3',
        'B3:2 D4:2 <G3:3 -',
        'A3:3 F#3 A3:2 <D4:2',
        '>B3:5 -:3'],.6,0)
    line(s,'vn',40,[
        ('G4:4 <B4:4',-6.4),('A4:4 F#4:2 A4:2',-6),
        ('B4:3 G4 E4:2 G4:2',-6),('B4:4 <D5:2 B4 D5',-4.3),
        'E5:3 D5 C5:1.5 D5:0.5 E5:2',
        'G5:4 - G4 A4 B4',
        'D5:2 B4:2 G4:1.5 A4:0.5 B4 D5',
        'E5:2 F#5:2 A5:3 -',
        '!B5:3 A5 G5:1.5 E5:0.5 D5 E5',
        'F#5 A5:4 - D5 F#5',
        'B5:3 A5 F#5:2 D#5 F#5',
        'G5:4 >E5:3 -',
        'C5:1.5 E5:2.5 G5 A5:2 G5',
        'B5:3 G5 D5:1.5 E5:0.5 G5:2',
        'A5:2 C6:2 F#5:1.5 E5:0.5 D5:2',
        '>G5:5 -:3'],-.4,0)
    line(s,'cl',40,[
        ('-:5 G4 A4 B4',-6),('A4:2 -:2 D4 E4 F#4 A4',-5),
        ('B4:3 A4 G4:2 -:2',-6),('-:3 B3 D4 G4 A4 B4',-6),
        ('C5:3 B4 A4:2 -:2',-4),'-:2 E4 G4 C5:1.5 B4:0.5 G4 E4',
        'D4:2 G4:2 B4:3 A4','F#4:3 E4 D4:1.5 -:0.5 A3 D4',
        'E4:1.5 C5:2.5 B4:0.5 A4:0.5 G4:2 E4','F#4:3 E4 D4:2 -:2',
        'F#4:1.5 D#5:2.5 B4:2 A4 F#4','E4:4 - E4 G4 B4',
        ('A4:3 E4 C4:2 E4 A4',-4),('G4:2 A4 B4 D5:3 -',-4.2),
        ('C5:3 A4 F#4:1.5 E4:0.5 D4:2',-4),('>B3:4 -:2 D4 E4',-3.5)],-2.3,-1)
    line(s,'fl',40,[None,
        '-:5 *D5 *F#5 *A5','B5:1.5 G5:0.5 E5 -:3 *G5 *B5',
        'A5:2 G5:0.5 F#5:0.5 G5 >D5:3 -',
        None,'-:4 ~E5 G5 B5:2','A5:1.5 G5:0.5 D5 -:3 B4 D5','E5:2 A5:2 F#5:2 -:2',
        '-:2 G5 A5 B5:2 E6:2','D6:3 -:2 A4 D5 F#5',
        'F#5:2 B5:2 A5:1.5 G5:0.5 F#5:2','B5:3 G5 E5:2 -:2',
        '-:3 E5 G5 A5 C6:2','D6:3 G5 B5:3 -','F#5:2 A5:2 D6:3 -',
        '>B5:3 -:5'],-6.7,-3)
    line(s,'va',40,[
        'E4:3 D4 C4:2 B3:2','A3:3 D4 F#4:2 E4:2','G4:4 E4:2 D4:2','D4:4 B3:2 G3:2',
        'A3:3 C4 E4:3 C4','G3:3 E4 D4:2 C4:2','B3:3 D4 G4:2 E4:2','D4:4 A3:4',
        'E4:3 G4 C5:2 B4:2','A4:3 F#4 D4:2 A3:2','D#4:3 F#4 A4:2 F#4:2','B4:4 G4:4',
        'E4:4 A4:2 G4:2','G4:2 B4:2 D4:4','F#4:3 E4 D4:2 C4:2','B3:4 D4:2 -:2'],-8,-3)
    chords=['C','D','Em','G/B','Am','C','G/D','D','C','D','B','Em','Am','G/D','D7','G']
    bass=['C3','D3','E3','B2','A2','C3','D3','D3','C3','D3','B2','E3','A2','D3','D3','G2']
    line(s,'vc',40,[
        'C3:3 G3:2 E3:2 G3','D3:3 A3:2 F#3 A3 D4','E3:3 B3:2 G3:2 E3','B2:3 G3:2 D3:3',
        'A2:3 E3:2 A3:2 B3','C3:3 G3:2 E3:3','D3:3 G3:2 B3:2 G3','D3:3 A3:2 F#3:2 D3',
        'C3:3 G3:3 B3:2','D3:3 F#3:3 A3:2','B2:3 F#3:3 A3:2','E3:3 B3:3 G3:2',
        'A2:3 E3:3 A3:2','D3:3 G3:3 B3:2','D3:3 A3:3 C4:2','>G2:5 -:3'],-5,-2)
    for i,ch in enumerate(chords):
        b=i+40
        weave(s,b,ch,['1 3 4 6 7 8 7 4','0 2 4 5 7 5 3 2','1 2 3 4 57 8 7 5','2 3 4 6 7 6 4 3'][i%4] if b!=55 else '0 1 3 5 7:2 -:2',-6.75)
        m=key(bass[i])-12 if bass[i]!='G2' else key('G2')
        s.put(b,0,'cb',m,6 if i!=15 else 5,-2,'bow',-7.45)
        if i!=15 and i%4!=3:s.put(b,6,'cb',m+7 if ch not in ('G/D','G/B') else key('G2'),1.7,-6,'bow',-8)
        if i<15:
            for j,c in enumerate(['L--x-LH-','L--H--xX','L-xH-XL-','L--H-x-L'][i%4]):
                if c!='-':hit(s,b,j,c,-3 if j%3==0 else -8,-8.8)
            if i>=4:
                for j in range(8):hit(s,b,j,'s' if j%2 else 'S',-7 if j in (0,3,6) else -13,-14.3)
            if i in [0,4,8,12,14]:hit(s,b,0,'B',-5,-8.8)
        if i in [0,8]:hit(s,b,0,'c',-8,-11)
        if i in [7,14]:hit(s,b,2,'w',-7,-11.3,6)
    for b,x,k in [(44,0,'E6'),(45,0,'G6'),(48,0,'B5'),(49,1,'A5'),(51,0,'G5'),(53,0,'B5'),(55,0,'G5')]:
        s.put(b,x,'gl',k,2,-6,gain=-12.6)
def middle(s):
    flight(s)
    horizon(s)



def hush(s):
    # V. The B natural has become a B flat. Leave the edges of each bar open.
    # No pulse here; each player responds to a small detail of the previous phrase.
    line(s,'vc',56,[
        'G3:1.5 <Eb4:2 D4:0.5 C4 >Bb3',
        'A3:1.5 Bb3:0.5 D4:1.5 C4:0.5 >F3:2',
        ('C3:4 G3:2',-5.6),('>D3:4 -:2',-6.3),('Eb3:3 Bb2:3',-5.7),
        ('D3:3 F3:2 -',-6.2),('C3:2 G3:2 A3:2',-5.8),('>D3:3 -:3',-6.5)],-.55,0)
    line(s,'cl',56,[None,('-:4 F4:1 D4',-4.5),
        'G3:1.5 Eb4:2 D4:0.5 C4 Bb3',
        'D4:3 Bb3:1.5 A3:0.5 G3',
        ('G3:3 -:3',-5),('-:3 F3 Bb3 D4',-3.5),('Eb4:3 D4 C4:2',-3.3),
        '>A3:2.5 -:3.5'],-.9,-2)
    line(s,'sv',59,[
       ('-:3 ~D5 C5 Bb4',-2),
       'G4:1.5 <Eb5:2 D5:0.5 C5 Bb4',
       'F5:3 D5:2 A4','C5:1.5 D5:0.5 Eb5 G5:1.5 F5:0.5 Eb5',
       '>D5:3 -:3'],-1,-1)
    line(s,'fl',60,[('-:3 ~G5:2 -',-5.6),None,('-:4 A4 C5',-4.1),
                'F#5:1.5 E5:0.5 >D5:1.5 -:2.5'],-1.3,-3)
    line(s,'hp',56,[
      '-:2 Eb3 Bb3 G4:2','D3 A3 D4 F4:2 -','C3+G3:3 Eb4 G4 >C5',
      'G2:2 D3 Bb3:2 D4','Eb3 Bb3 D4 G4:2 -','Bb2 F3 A3 D4 F4:2',
      'C3 G3 A3 C4 G4 C5','D3+A3+F#4:3 -:3'],-5.4,0)
    # VI. A three-note hocket rotates among viola, clarinet and flute in seven.
    line(s,'cl',64,[
      'G3 Bb3 D4 -:4',('-:3 A3 D4 F#4:2',-2),
      'G3 *B3 *E4 G4:2 -:2','-:2 D4 G4 A4 B4:2',
      'A4:1.5 G4:0.5 E4 D4 C4 E4 G4',
      'E4 G4 C5 B4:2 - *B4',
      'C5:1.5 D5:0.5 C5 A4 G4 E4 D4',
      'F#4 A4 D5 F#5:1.5 -:2.5'],-.6,0)
    line(s,'fl',64,[
      None,'-:5 ~A4 ~D5','-:3 *G5 *E5 D5:2','B4 D5 G5 A5:1.5 G5:0.5 D5 B4',
      '-:2 *E5 A5:1.5 G5:0.5 E5 D5','C5:2 E5 G5 A5 B5:2',
      'G5 E5 G5 D6:2 C6 A5','A5 D6:2 A5:1.5 -:2.5'],-1.8,-1)
    line(s,'sv',64,[
       '-:3 *Bb4 *D5 *G5 *F5','D5:1.5 E5:0.5 F#5 D5:2 -:2',
       'E5:3 -:2 G4 B4','D5:2 G5 D5:3 -'], -3,-3)
    line(s,'vn',68,['C5:2 E5 A5:2 G5 E5','G5:2 E5 E5:2 D5 E5',
                      'C5:2 D5 E5:2 G5:2','F#5:3 A5:1.5 -:2.5'],-4.4,-2)
    line(s,'hn',68,['C4:3 A3:3 -','E4:3 D4:2 C4:2','<G3:3 C4:4','D4:4.5 -:2.5'],-4,-1)
    line(s,'hp',64,['G2:2 -:3 D4 G4','D3 A3 F#4 -:4','C3 G3 D4 - E4 G4 B4','G2 D3 B3 D4 - G4 B4',
        'A2 E3 C4 E4 G4 A4 C5','C3 G3 B3 D4 E4 G4 B4','D3 G3 C4 D4 G4 C5 E5','D3 A3 D4 F#4+A4:1.5 -:2.5'],-6.6,-2)
    line(s,'vc',64,['G2:3 -:4','D3:3 - D3:2 -','C3:2 G3 - E3:2 -','B2 D3 G3 - G3 B3 -'],-4,-4,'pizz')
    line(s,'va',65,['D4 F#4 A4 -:4','-:3 E4 - B3 -','G3 - B3 D4 - G4 -'],-5.8,-1,'short')
    for b,ch in enumerate(['Am','C','C/D'],68):seven_pulse(s,b,ch,['0-d2e1f','0e-1d2e','0d21e2f'][b-68],b-68)
    line(s,'vc',71,['D2 A2 D3 F#3:1.5 -:2.5'],-4,1,'short')
    line(s,'va',71,['D4 F#4 A4 D5:1.5 -:2.5'],-6,0,'short')
    for x,a in [(0,'L'),(1,'X'),(2,'H'),(3,'L')]:hit(s,71,x,a,0,-6.3)
    hit(s,70,0,'W',-4,-11,7)
    hit(s,71,0,'r',-5,-12,3.5)

def soar(s):
    # VII. Combine two themes: the broad line given to the horn and the first call above.
    # Freeze a few inner bows so the woodwinds have space for the replies.
    line(s,'vn',72,[
        'B4:1.5 !G5:2.5 F#5:0.5 E5:0.5 D5:2 E5',
        'B4:2.5 A4:0.5 B4 E5:2 G5 A5',
        'B5:3 A5 G5:1.5 F#5:0.5 E5 D5',
        'E5:2.5 F#5:0.5 E5 D5:2 A4 B4',
        'C5:1.5 !A5:2.5 G5 E5:1.5 D5:0.5 C5',
        'D5:2 G5 A5 B5:2.5 A5:0.5 G5',
        'E5:2 C6:2 B5:1.5 A5:0.5 G5 E5',
        'F#5:1.5 G5:0.5 A5 D6:2 C6:1.5 A5:0.5 F#5',
        # B becomes the melody in the air; the low line remembers A.
        'B5:3 A5 G5:1.5 E5:0.5 D5 E5',
        'F#5 A5:4 - D5 F#5',
        'B5:3 A5 F#5:2 D#5 F#5',
        'G5:3 E5 B4:2 D5 E5',
        'G5:3 F5 Eb5:1.5 F5:0.5 G5:2',
        'A5:2.5 G5:0.5 A5 C6:3 A5',
        'D6:3 B5 G5:1.5 A5:0.5 B5 G5',
        'A5:2 C6:2 A5:1.5 F#5:0.5 D5:2'],-.15,1)
    line(s,'hn',72,[
        '<E4:3 D4 G3:1.5 A3:0.5 B3:2','G3 C4:4 - E3 G3',
        'B3:3 A3 G3:2 D3 G3','<D4:4 >A3:3 -',
        ('C4:3 E4 G3:2 C4:2',-2),('B3:4 -:2 G3 B3',-3),
        ('C4:2 A3:2 E4:3 -',-2),('A3:3 D4:4 -',-3),
        'G3:1.5 !E4:2.5 D4:0.5 C4:0.5 B3:2 G3',
        'A3:2 D4:2 A3:2 F#3 A3',
        'B3:2 D#4:2 B3 A3 F#3:2','G3:3 E3 B3:2 -:2',
        'G3:1.5 Eb4:2.5 D4 C4 Bb3:2',
        'A3:2 C4:2 F4:3 -',
        'D4:3 G3 B3:2 <D4:2',
        'F#4:3 E4 D4:3 -'],-2.6,0)
    line(s,'fl',72,[
        ('B4:1.5 G5:2.5 -:2 *B5 *E6',-1.5),
        'D6:2 B5:0.5 A5:0.5 G5 E5:2 -:2',
        '- D5 G5 B5 D6:2 B5 A5',
        'A5:1.5 F#5:0.5 D5 - *F#5 *A5 D6:2',
        'E6:3 D6 B5:2 A5 G5',
        'G5:2 -:2 G5:0.5 A5:0.5 B5 D6:2',
        'C6:3 - E5 G5 A5 C6',
        'D6:4 - *A4 *D5 *F#5',
        'G5:3 B5 E6:2 D6 B5','A5:2 D6:2 A5:2 -:2',
        'F#5:2 B5:2 A5:1.5 G5:0.5 F#5:2',
        'E5:2 B5 G5 E5:2 -:2',
        'Bb5:2 G5 Eb5 -:2 Eb5 G5',
        'F5:3 A5 C6:3 -',
        'D6:2 B5:0.5 A5:0.5 G5 B5 D6 G6:2',
        'F#6:2 E6:2 D6:2 -:2'],-4.95,-3)
    line(s,'cl',72,[
        ('-:4 G4 A4 B4 D5',-4),('E5:3 D5 C5:2 B4 A4',-3.8),
        ('G4:3 - B3 D4 G4 B4',-4),('A4:2 D5:2 A4:2 F#4 A4',-3.6),
        'G4:1.5 E5:2.5 D5:0.5 C5:0.5 B4:2 G4',
        'B4 D5:3 - G4 A4 B4',
        'C5:3 B4 A4:2 E4 G4','A4:2 F#4:2 D4:2 -:2',
        ('-:2 E4 G4 C5:2 B4 G4',-3),('A4:3 - D4 F#4 A4 D5',-2.7),
        ('D#5:3 F#5 B4:3 -',-3),('B4:3 G4 E4:2 -:2',-2),
        'Bb4:3 G4 -:2 F4 G4','A4:2 F4 A4 C5:2 -:2',
        'G4:1.5 D5:2.5 B4:2 G4 B4','C5:3 A4 F#4 A4 D5 -'],-3,-2)
    line(s,'va',72,[
        'E4:3 B3:2 D4:3','E4:3 G3:2 C4:3','D4:3 G4:2 D4:3','A3:3 D4:3 F#4:2',
        'E4:3 G4:3 E4:2','G4:3 B3:3 D4:2','A3:3 C4:3 E4:2','F#4:3 D4:3 C4:2',
        'E4:3 G4:2 C5:3','A4:3 F#4:2 D4:3','D#4:3 F#4:3 B4:2','B4:3 G4:3 E4:2',
        'Eb4:3 G4:3 Bb4:2','A4:3 C5:3 A4:2','G4:3 B4:3 D5:2','F#4:2 E4:2 D4:2 C4:2'],-7.2,-2)
    line(s,'vc',72,[
        'E2 B2 E3 G3 - B2 E3 G3','C3 - G2 C3 E3 G3 B3 G3',
        'B2 D3 G3 B3 - D3 G3 B3','F#2 - A2 D3 A3 D3 F#3 A3',
        'C3 G2 C3 E3 G3 - C3 E3','B2 D3 G3 B3 - D3 G3 B3',
        'A2 E3 A3 C4 - A2 E3 A3','D2 A2 D3 F#3 A3 F#3 A3 D4'],-4.6,0,'short')
    line(s,'vc',80,[
        'C3:3 G3 E3:2 C3 E3','D3:3 A3 F#3:2 D3 F#3',
        'B2:3 F#3 D#3:2 F#3 A3','E3:3 B3 G3:2 E3 B2',
        'Eb3:3 Bb3 G3:2 Eb3 G3','F3:3 C4 A3:2 F3 A3',
        'D3:2 G3:2 B3 D4 G4:2','D4:2 A3:2 F#3:2 D3:2'],-5.6,-1)
    chords=['Em','C','G/B','D/F#','C','G/B','Am','D7','C','D','B','Em','Eb','F','G/D','D7']
    for i,ch in enumerate(chords):
        b=72+i
        base=T[ch][0]
        while base>43:base-=12
        s.put(b,0,'cb',base,5.77,0,'bow',-6.5)
        s.put(b,6,'cb',base+7 if i not in (2,3,5,14) else base,1.82,-4,'bow',-6.9)
        pat=['1 2 3 57 4 5 7 8','1 3 4 57:2 4 3 2','1 2 4 6 7 8 9 7','0 2 4 6 7 8 6 4'][i%4]
        if b==83:pat='1 2 3 5 7 8 5 4'
        if b==84:pat='1 2 3 4 6 7 8 7'
        if b in (78,85):pat='1 2 4 5 7 8 9 a'
        if b in (79,86):pat='1 3 4 6 7 8 9:0.5 a:0.5 b'
        weave(s,b,ch,pat,-6.0 if i<8 else -5.4,1)
        for j,a in enumerate(['L-XH-xL-','L--H-XLx','L-XH-xLX','L-xH-HL-'][i%4]):
            if a!='-':hit(s,b,j,a,1 if j in (0,3,6) else -9,-7.9)
        for j in range(8):hit(s,b,j,'s' if j%2 else 'S',-7 if j in (0,3,6) else -15,-13.8)
        for j in ([3,6] if i%2 else [0,6]):hit(s,b,j,'t',-5,-13)
        if i%2==0 or i>11:hit(s,b,0,'B',-1 if i in (0,8,14) else -6,-7.95)
        if i in (0,8,14):hit(s,b,0,'c',-5,-10.6)
        if i in (3,7,13,15):hit(s,b,2,'w',-4,-11.8,6)
    for b,x,n in [(72,1.5,'G5'),(74,0,'B5'),(76,1.5,'A5'),(78,2,'C6'),(80,0,'B5'),(81,1,'A5'),(82,0,'B5'),
                  (84,0,'G5'),(85,0,'A5'),(86,0,'D6'),(86,6,'G6'),(87,4,'D6')]:
        s.put(b,x,'gl',n,2,-6,gain=-12.5)

def return_home(s):
    # VIII. The first interval is sung on a different harmony.
    line(s,'vn',88,['<B5:3 A5 G5:2 D5:2','E5:4 B4:2 D5:2','E5:2 D5:2 G4:3 A4','>B4:5 -:3'],-1)
    line(s,'fl',88,['G5:4 D6:2 G5 B5','A5:2 G5:2 E5:2 -:2','-:2 A4 D5 G5:2 E5 D5','>D5:4 -:4'],-4.4,-3)
    line(s,'cl',88,['D5:2 B4:2 G4:2 B4 A4','G4:3 E4 B3:2 -:2','A4:3 G4 E4:2 D4:2','>G4:4 -:4'],-3,-1)
    line(s,'vc',88,['G2:3 D3:3 G3:2','E3:3 B2:3 E3:2','C3:3 G3:3 E3:2','>G2:5 -:3'],-4)
    line(s,'hn',88,['G3:2 B3:2 D4:3 -','B3:4 G3:3 -','C4:3 B3 A3:2 G3:2','>D3:4 -:4'],-4)
    line(s,'va',88,['D4:4 G4:4','B3:4 E4:4','G3:4 C4:4','>B3:4 -:4'],-8.5)
    for i,ch in enumerate(['G','Em','C','G6']):
        weave(s,i+88,ch,['0 1 2 3 4 5 7 8','1 2 3 4 5:2 7 8','1 3 4 5 7 8 9:2','0 1 3 46:2 -:3'][i],-4.8)
        s.put(i+88,0,'cb',T[ch][0],4,-5,gain=-8.4)
    hit(s,88,0,'B',-9,-9.3)
    hit(s,88,0,'c',-8,-12.8)
    # In the final exchange the second bird enters before the first has finished.
    line(s,'cl',92,[
        'B3:1.5 G4:2.5 F#4:0.5 E4:0.5 D4:2.5 -:0.5',
        ('-:4 E4 G4 A4:2',-2.1),
        'B4:3 A4 G4:1.5 E4:0.5 D4:2',
        'C4:3 B3 A3:3 -',
        'B3:1.5 <G4:2.5 F#4:0.5 E4:0.5 D4:2 -',
        '>B3:4 -:4'],-.4)
    line(s,'fl',92,[
        '-:3 B4:1.5 G5:2.5 F#5:0.5 E5:0.5',
        '>D5:3 -:1 B4 D5 E5:2',
        'G5:3 -:2 E5:0.5 D5:0.5 B4:2',
        'A4:1.5 C5:2.5 D5:3 -',
        '-:1.5 D5:2.5 E5:2 >B4:2',
        '>G4:3 -:5'],-1.6,-1)
    line(s,'vc',93,['<C3:5 G2:2 -','B2:3 G3:2 D3:3','A2:3 E3 G3:2 A3:2','D3:4 A2:3 -','>G2:5 -:3'],-6,-4)
    line(s,'hp',92,[
        '-:5 E3 B3 G4','C3 G3 B3 D4 E4:2 G4:2','B2 G3 D4:2 G4 B4 D5:2',
        'A2 E3 C4 E4 D3 A3 D4 F#4','D3 G3 B3 D4:2 -:2 ~A4',
        'G2+D3:1.5 B3 E4:1.5 G4:3 -'],-4.7,-1)
    s.put(97,4,'gl','G5',1.75,-8,gain=-12.7)
def last(s):
    hush(s)
    soar(s)
    return_home(s)



def make():
    s=Score();opening(s)
    middle(s)
    last(s)
    return s.finish()
if __name__=='__main__':make().save()

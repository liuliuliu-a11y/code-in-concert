"""Woodblock concert film. Pan, framing, overlaps, camera and instrumental light cues."""
from conductor import ROOT,BUILD,SR,Time,PLAN,NAMES,GM,clamp
from dataclasses import dataclass
import numpy as np, soundfile as sf
import math, random, json
from master import FILES,STEMS,CHANNELS
from cues import sections

ART=ROOT/'art'
PLATES=['lake','winds','harp','bass2','cello','rhythm','forest','strings','horn','duo3','conduct','sky','band','dawn']
ID={w:j for j,w in enumerate(PLATES)}
CI={k:i for i,k in enumerate(CHANNELS)}
C=Time()
T=C.total
FPS=60
def smooth(a,b,t):
    f=clamp((t-a)/(b-a),0.,1.)
    return f*f*(3-2*f)
def bar(n):
    if n==0:return 0.
    b=math.floor(n)
    return C.time(b,(n-b)*C.sign[b])
# Index of the first bar from 0, plate, length of dissolve centered on downbeat,
# start/end camera magnification and aim (normalised plate coords), and exposure.
EDIT=[
 (0,'lake',0,(1.045,.516,.497),(1.162,.467,.492),1.0),
 (4,'winds',1.94,(1.086,.499,.492),(1.023,.505,.499),.98),
 (8,'harp',1.28,(1.087,.466,.492),(1.254,.551,.508),.95),
 (10,'bass2',.84,(1.20,.556,.46),(1.046,.494,.494),.88),
 (12,'cello',1.22,(1.204,.576,.506),(1.044,.511,.494),.99),
 (16,'winds',.94,(1.257,.589,.472),(1.13,.525,.510),.96),
 (18,'cello',.72,(1.108,.472,.522),(1.42,.609,.62),.94),
 (20,'rhythm',.56,(1.19,.452,.476),(1.025,.508,.502),.98),
 (23,'harp',.32,(1.39,.6,.466),(1.16,.494,.512),1.0),
 (24,'forest',.40,(1.015,.501,.5),(1.261,.556,.462),1.0),
 (28,'bass2',.30,(1.02,.5,.5),(1.185,.565,.483),1.0),
 (30,'winds',.32,(1.18,.441,.485),(1.071,.513,.494),.98),
 (32,'strings',.34,(1.285,.593,.481),(1.028,.491,.498),.96),
 (35,'rhythm',.26,(1.31,.395,.426),(1.18,.507,.475),1.0),
 (37,'forest',.38,(1.18,.463,.543),(1.54,.555,.428),.97),
 (40,'horn',.72,(1.24,.42,.433),(1.02,.504,.496),.99),
 (44,'strings',.81,(1.06,.49,.49),(1.19,.571,.509),1.0),
 (48,'sky',.98,(1.38,.535,.601),(1.018,.501,.497),.95),
 (52,'horn',1.05,(1.029,.503,.49),(1.204,.438,.494),.96),
 (55,'forest',1.36,(1.25,.448,.43),(1.10,.487,.497),.80),
 (56,'cello',1.8,(1.039,.514,.51),(1.299,.589,.438),.79),
 (59.42,'duo3',1.8,(1.34,.482,.563),(1.035,.502,.493),.97),
 (64,'winds',.79,(1.27,.399,.536),(1.115,.503,.479),.89),
 (66,'bass2',.44,(1.226,.542,.52),(1.05,.497,.504),.96),
 (68,'rhythm',.32,(1.081,.494,.5),(1.283,.487,.438),.94),
 (70,'conduct',.46,(1.18,.445,.435),(1.05,.497,.495),1.0),
 (72,'sky',.10,(1.212,.50,.549),(1.016,.495,.503),1.0),
 (76,'band',.71,(1.282,.5,.583),(1.031,.5,.498),1.),
 (80,'strings',.52,(1.26,.583,.505),(1.064,.495,.493),1.0),
 (82,'horn',.42,(1.07,.47,.511),(1.207,.438,.458),.99),
 (84,'harp',.44,(1.292,.543,.48),(1.024,.501,.502),1.),
 (86,'band',.47,(1.032,.49,.49),(1.213,.507,.478),1.0),
 (88,'sky',.85,(1.072,.512,.487),(1.33,.561,.461),.97),
 (92,'winds',2.06,(1.11,.497,.49),(1.039,.511,.49),.91),
 (95,'dawn',2.19,(1.115,.515,.478),(1.014,.5,.496),.98)]
CUTS=[bar(row[0]) for row in EDIT]+[T]
def lens(index,t):
    n,plate,fade,start,stop,exp=EDIT[index]
    a=CUTS[index]-fade*.5
    b=CUTS[index+1]+(EDIT[index+1][2]*.5 if index+1<len(EDIT) else 0.)
    z=clamp((t-a)/(b-a),0,1)
    z=.33*z+.67*z*z*(3-2*z)
    scale,x,y=[m+(n-m)*z for m,n in zip(start,stop)]
    r=.5/scale
    return ID[plate],(clamp(x,r,1-r)-r,clamp(y,r,1-r)-r,2*r,exp)
def shots(t):
    i=0
    for k in range(1,len(EDIT)):
        d=EDIT[k][2]
        if t<CUTS[k]-d/2:break
        if t<CUTS[k]+d/2:
            return lens(i,t),lens(k,t),smooth(CUTS[k]-d/2,CUTS[k]+d/2,t)
        i=k
    cam=lens(i,t)
    return cam,cam,0.
def setlist():
    with (FILES/'shots.csv').open('w',encoding='utf-8-sig',newline='') as f:
        import csv
        w=csv.writer(f);w.writerow(['镜头','时间秒','最近画帧(0起)','小节(0起)','场景','交叠秒'])
        for i,(tm,row) in enumerate(zip(CUTS,EDIT)):
            w.writerow([i+1,round(tm,6),round(tm*FPS),row[0],row[1],row[2]])
    with (FILES/'listening.srt').open('w',encoding='utf-8') as f:
        def st(t):
            t=round(t*1000)
            return f'00:{t//60000:02}:{t//1000%60:02},{t%1000:03}'
        for i,s in enumerate(sections(),1):
            t=s['t']+.22
            f.write(f"{i}\n{st(t)} --> {st(min(s['end']-.6,t+6.2))}\n{s['name']}　·　{s['lead']}\n{s['idea']}\n\n")
    with (BUILD/'chapters.txt').open('w',encoding='utf8') as f:
        f.write(';FFMETADATA1\n')
        for i,s in enumerate(sections()):
            f.write('[CHAPTER]\nTIMEBASE=1/48000\nSTART=%d\nEND=%d\ntitle=%s\n'%(round(s['t']*SR) if i else 0,round(s['end']*SR),s['name']))

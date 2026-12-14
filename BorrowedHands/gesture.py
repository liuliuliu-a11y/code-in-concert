"""Plan fingering over complete phrases, then evaluate continuous wrist and finger paths.
World units are white-key widths (23.5 mm). x goes up the keyboard, y up, z toward the player.
"""
import math
from itertools import combinations,groupby
from bisect import bisect_right,bisect_left
import numpy as np

def key_x(m):
    return (m//12-5)*7+(0,.435,1,1.565,2,3,3.41,4,4.5,5,5.59,6)[m%12]
def black(m):return m%12 in (1,3,6,8,10)
def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)
def mix(x,y,p):return x+(y-x)*p

def strike(n,t):
    return smooth((t-n.t+.057)/.057)*smooth((n.up+.078-t)/.078)
def key_y(m,z,depth):
    return (.54 if black(m) else 0.)-depth*.365*(z+8.5)/8.5

REST=(-2.47,-.92,0,.92,1.88)
def configurations(notes,s):
    xs=[s*key_x(n.m) for n in notes]
    for fingers in combinations(range(5),len(xs)):
        span=1.0 if len(xs)==1 else max(.84,min(1.66,(xs[-1]-xs[0])/(REST[fingers[-1]]-REST[fingers[0]])))
        if len(xs)>1 and (xs[-1]-xs[0])>(REST[fingers[-1]]-REST[fingers[0]])*1.84+.08:continue
        offs=[x-REST[f]*span for x,f in zip(xs,fingers)]
        centre=sum(offs)/len(offs)
        cost=sum((x-centre)**2 for x in offs)*3+3.4*(span-1)**2
        for f,n in zip(fingers,notes):
            cost+=(.1,.02,0.,.085,.16)[f]
            if black(n.m):cost+=(2.8,.12,0.,.05,1.9)[f]
        yield centre,span,fingers,cost

def solve(notes,side):
    s=2*side-1
    groups=[sorted(g,key=lambda n:n.m*s) for _,g in groupby([n for n in notes if n.hand==side],key=lambda n:n.chord)]
    costs=[]; options=[]; back=[]
    for i,g in enumerate(groups):
        cur=list(configurations(g,s)); assert cur,g
        options.append(cur)
        if i==0:
            costs=[o[-1] for o in cur];back.append([0]*len(cur));continue
        prev=groups[i-1]; dt=min(1.7,abs(g[0].t-prev[0].t))
        dx=s*(key_x(g[0].m)-key_x(prev[0].m))
        arr=[];parents=[]
        for x,span,f,price in cur:
            jumps=[]
            for q,(px,ps,pf,_) in enumerate(options[-2]):
                travel=abs(x-px)
                score=costs[q]+price+(.24*travel+.18*travel**2)/(.21+dt)+.3*abs(ps-span)
                if len(f)==1 and len(pf)==1:
                    df=f[0]-pf[0]
                    if dx*df<0 and abs(dx)<4.1:score+=4.25 if min(f[0],pf[0]) else 2.44
                    if dx==0 and df:score+=.44
                    if f==pf and dx:score+=2.25/(.27+dt)
                    if dx and df and abs(dx)<4.5:score+=.19*abs(dx-REST[f[0]]+REST[pf[0]])
                jumps.append(score)
            p=int(np.argmin(jumps));arr.append(jumps[p]);parents.append(p)
        costs=arr;back.append(parents)
    p=int(np.argmin(costs)); knots=[]
    for i in reversed(range(len(groups))):
        x,span,fingers,_=options[i][p]; g=groups[i]
        for n,f in zip(g,fingers):n.finger=f+1
        knots.append((min(n.t for n in g),s*x,span,any(black(n.m) for n in g)))
        p=back[i][p]
    return list(reversed(knots))

class Hand:
    def __init__(self,notes,side):
        self.side=side; self.s=2*side-1
        self.knots=solve(notes,side)
        self.times=[v[0] for v in self.knots]
        self.notes=[n for n in notes if n.hand==side]
        self.fingers=[[n for n in self.notes if n.finger==f+1] for f in range(5)]
        self.ft=[[n.t for n in seq] for seq in self.fingers]
        self.places=[]
        groups=[list(g) for _,g in groupby(self.notes,key=lambda n:n.chord)]
        for g,(_,x,span,k) in zip(groups,self.knots):
            loc=[self.s*x+r*max(span,.91) for r in REST]
            hard={n.finger-1:self.s*key_x(n.m) for n in g}
            for f,xx in hard.items():loc[f]=xx
            for f in range(3,-1,-1):
                if f not in hard:loc[f]=min(loc[f],loc[f+1]-.695)
            for f in range(1,5):
                if f not in hard:loc[f]=max(loc[f],loc[f-1]+.695)
            self.places.append((loc,max(n.up for n in g),min(n.t for n in g)))
        self.flights=[]
        for i,(old,new) in enumerate(zip(self.places,self.places[1:])):
            a,up,at=old; b,_,bt=new
            far=max(abs(x-y) for x,y in zip(a,b))
            travel=min((bt-at)*.62,.117+.024*far,.418)
            depart=min(up,bt-travel)
            if bt-at>.88:depart=max(up,bt-.56)
            for n in groups[i]:n.up=round(min(n.up,depart),5)
            self.flights.append((depart,bt-min(.042,(bt-depart)*.22)))
    def positions(self,t):
        i=bisect_right(self.times,t)-1
        if i<0:return self.places[0][0]
        if i>=len(self.flights):return self.places[-1][0]
        start,end=self.flights[i]
        u=smooth((t-start)/(end-start))
        return [mix(a,b,u) for a,b in zip(self.places[i][0],self.places[i+1][0])]
    def centre(self,t):
        j=bisect_right(self.times,t)
        a=self.knots[max(0,j-1)]; b=self.knots[min(j,len(self.knots)-1)]
        if a==b:return a[1],a[2],float(a[3]),0.
        length=b[0]-a[0]
        # Transit during free flight. For long rests, wait before preparing the next attack.
        d=min(length,.62+.07*abs(b[1]-a[1]))
        depart,arrive=self.flights[j-1]
        u=smooth((t-depart+.105)/(arrive-depart+.132))
        rise=4*u*(1-u)*min(.84,abs(b[1]-a[1])*.124+.02)
        return mix(a[1],b[1],u),mix(a[2],b[2],u),mix(a[3],b[3],u),rise
    def pose(self,t):
        s=self.s
        x,span,k,rise=self.centre(t+.021)
        ax,_,ak,_=self.centre(t-.144); bx,_,bk,_=self.centre(t+.144)
        x=.58*x+.21*(ax+bx); k=.5*k+.25*(ak+bk)
        # A light wrist sway carries momentum across the dotted pulse.
        dist=max(self.times[0]-t,t-max(n.up for n in self.notes[-4:]),0)
        rest=smooth(dist/.88)
        j=bisect_right(self.times,t)
        if 0<j<len(self.times):
            rest=max(rest,smooth((min(t-self.times[j-1]-.72,self.times[j]-t)-.24)/.85))
        x+=s*rest*1.55
        press=0; goals=[]; spacing=self.positions(t)
        for f,seq in enumerate(self.fingers):
            z0=(-.61,-1.42,-1.68,-1.48,-.83)[f]-.41*k
            fx=s*(spacing[f]+rest*1.55)
            fy=.47+.08*math.sin(2.33*t+f*1.3)+k*.32+rise*.62+rest*1.98
            fz=z0+rest*1.04
            idx=bisect_right(self.ft[f],t)
            prev=seq[idx-1] if idx else None
            nxt=seq[idx] if idx<len(seq) else None
            v=0; lock=0
            for n in [prev,nxt]:
                if n is None:continue
                w=smooth((t-n.t+.228)/.156)*smooth((n.up+.195-t)/.15)
                sy=strike(n,t)
                land=smooth((t-n.t+.125)/.078)*smooth((n.up+.145-t)/.094)
                tz=(-2.68 if black(n.m) else (-.58,-1.19,-1.45,-1.26,-.82)[f])
                
                fz=mix(fz,tz,w)
                fy=mix(fy,key_y(n.m,tz,sy),land)
                if n.up<t<n.up+.135:fy+=.15*math.sin(math.pi*(t-n.up)/.135)
                v=max(v,sy*n.v/91);lock=max(lock,land)
                press=max(press,v)
            goals.append([s*fx,fy,fz,lock,v])
        for f,(fx,fy,fz,hold,v) in enumerate(goals):
            goals[f]=(s*fx,fy,fz,v)
        palm=(x,1.93+.42*k+.53*rise-press*.18+rest*1.66+.078*math.sin(3.55*t+s),
              1.11-.82*k+rest*1.35)
        return palm,goals
class Player:
    def __init__(self,notes):
        self.hands=[Hand(notes,j) for j in range(2)]
        self.notes=notes; self.times=[n.t for n in notes]
    def around(self,t,before,after=0):
        return self.notes[bisect_left(self.times,t-before):bisect_right(self.times,t+after)]
    def keys(self,t):
        out=np.zeros((88,4),'f')
        for n in self.around(t,5,.06):
            d=max(0,t-n.t)
            row=out[n.m-21];row[0]=max(row[0],strike(n,t))
            intensity=(.26+n.v*.009)*math.exp(-2.42*d)*smooth((t-n.t+.039)/.039)
            row[1+n.hand]=max(row[1+n.hand],intensity)
            row[3]=max(row[3],intensity*math.exp(-7.8*d))
        return out
if __name__=='__main__':
    from score import make,export
    data=make();p=Player(data[0]);export(*data)
    diff=[]
    for n in p.notes:
        palm,goals=p.hands[n.hand].pose(n.t)
        x,y,z,v=goals[n.finger-1]
        diff.append((abs(x-key_x(n.m))+abs(y-key_y(n.m,z,1)),n.t,n.m,n.finger))
    print('Worst attack offsets',sorted(diff,reverse=True)[:4])
    for h in p.hands:print('count by digit',[len(col) for col in h.fingers])


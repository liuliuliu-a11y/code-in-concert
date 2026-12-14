"""Banking barn swallows. World-space cubic paths, articulated wings and forked tails.
The upstroke folds the primaries behind the wrist, then opens into a short glide.
The leading birds and smaller groups take off on actual note onsets.
"""
from story import *
from math import pi

def mesh():
    verts=[];ind=[]
    def surface(kind,side,a,b):
        start=len(verts)
        for i in range(a+1):
            for j in range(b+1):
                verts.append([kind,side,i/a,j/b])
                if i*j:
                    k=len(verts)-1
                    ind.extend((k-b-2,k-b-1,k,k-b-2,k,k-1))
    surface(0,1,12,10) # chest
    surface(1,1,9,10)  # head
    surface(2,1,2,7)   # beak
    for side in [-1,1]:
        surface(3,side,20,6)
        surface(4,side,9,7)
    return np.array(verts,'f'),np.array(ind,'i')

ASPECT=16/9
class Birds:
    def __init__(self,notes):
        self.seq=[[] for _ in range(round(T*FPS)+1)]
        self.rng=random.Random(4169)
        self.notes=notes
        self.n=0
        self.plan()
        self.seq=[np.array(sorted(line,key=lambda row:-row[2]),dtype='f') for line in self.seq]
        self.max=max(map(len,self.seq))
    def add(self,at,duration,pts,span,far=3,near=None,ink=0,bank=0,opacity=1,limit=None,glide=0,unfurl=False):
        # 'span' specifies apparent wingspan at launch, relative to image height.
        z0=far
        z1=near if near is not None else far
        rng=self.rng
        first=max(0,math.ceil(at*FPS));last=min(len(self.seq),math.ceil((at+duration)*FPS))
        if first>=last:return
        self.n+=1
        p=np.array([[ASPECT*(u-.5)*z,(v-.5)*z,z] for (u,v),z in zip(pts,np.linspace(z0,z1,4))])
        age=np.arange(first,last)/FPS-at
        t=age/duration;a=1-t
        opacity=opacity*np.clip(np.minimum(age, duration-age)/.33,0.,1.)
        if limit is not None:opacity*=np.clip(np.minimum(age+at-limit[0],limit[1]-age-at)/.40,0.,1.)
        basis=np.array([a*a*a,3*a*a*t,3*a*t*t,t*t*t])
        pos=basis.T@p
        vel=3*np.array([a*a,2*a*t,t*t]).T@np.diff(p,axis=0)/duration
        r=span*z0*.50
        seed=rng.uniform(0,2*pi)
        orient=rng.choice([-1,1])
        beat=(3.46+.68*rng.random()-.88*glide)*2*pi*age+seed
        # A short power stroke followed by a longer, quiet phase. Small feathers
        # keep their camber, even when an entire group is gliding in parallel.
        power=(.08+.92*np.clip(.32+.97*np.sin(seed*.66+age*2.79-.5),0,1))*(1-.9*glide)
        power=np.maximum(power,np.clip(1-age*1.8,0,1)*(.88 if unfurl else .28))
        slow=np.sin(seed+age*1.8)
        tilt=bank+orient*(.37+.43*slow)+.20*np.cos(seed*.7+age*2.46)
        tilt+=np.arctan2(vel[:,1],abs(vel[:,0])+.01)*.22
        pos[:,1]+=r*(.105*np.sin(beat-1)*power+.115*slow)
        sweep=.55+.45*np.cos(age*2.5+seed)
        spans=np.full_like(t,r)
        if unfurl:spans*=.25+.75*np.clip(age/.41,0,1)**.65
        vel/=np.maximum(.0001,np.linalg.norm(vel,axis=1)[:,None])
        pat=np.column_stack([pos,spans,vel,tilt,beat,power,sweep,opacity,np.full_like(t,ink),np.full_like(t,seed)])
        for i,row in enumerate(pat):self.seq[first+i].append(row)
    def times(self,end,start,channels,interval):
        stamps=[]
        for n in self.notes:
            if start<=n.t<end and n.who in channels and (not stamps or n.t-stamps[-1]>interval):stamps.append(n.t)
        return stamps
    def plan(self):
        r=self.rng;u=r.uniform
        # 0 gold / 1 indigo and vermilion throat / 2 black ink / 3 silver.
        # Two calls cross the lake. A retrospective pair returns together at the end.
        self.add(.46,9.27,[(-.06,.65),(.28,.48),(.69,.65),(1.06,.13)],.111,2.86,4.40,0,.24,glide=.32)
        self.add(4.39,8.77,[(1.07,.29),(.70,.015),(.455,.71),(-.07,.43)],.08,3.9,3.0,3,-.49,glide=.25)
        self.add(8.1,6.61,[(-.05,.59),(.31,.53),(.72,.71),(1.07,.36)],.036,5.1,4.9,0,-.32,.76)
        for t in self.times(21,15.6,{'fl'},.9):
            self.add(t,5.94,[(.26,.37),(.42,u(.04,.24)),(.53,u(.33,.48)),(.78,.04)],u(.015,.037),4.7,6.3,r.choice([0,3,2]),-.17,.94,(15.7,25.7))
        for t in self.times(43.6,37.6,{'vc'},.72):
            self.add(t,5.2,[(-.04,u(.28,.53)),(.155,u(.14,.24)),(.35,.5),(.54,-.09)],u(.016,.069),3.1,3.78,r.choice([0,2,2]),u(-.8,.8),.85,(37.6,47.45))
        # The seven pulse has four cues alternating directions.
        for t0,t1,mul in [(bar(24),bar(28),1),(bar(37),bar(40),-1)]:
            for t in self.times(t1-1.,t0-.08,{'cl','fl','vn','vc'},.23):
                x=u(.26,.76);p=u(.24,.64)
                x0=-.09 if mul==1 else 1.06
                x1=1.14 if mul==1 else -.12
                self.add(t,u(3.1,5.7),[(x0,p+.13),(x,p-.32),(.5,p+.17),(x1,p-.45)],u(.018,.068),4.1,u(1.65,4.9),r.choice([0,1,1,2]),-.46,.97,(t0,t1),.27)
            self.add(t0+.135,t1-t0-.26,[(.53,.59),(.413,.289),(.60,.539),(.59,-.17)],.056,5.6,1,1,.16,1,None,.39,True)
        # A small gust is born in the lip of the horn with each attack.
        for a,b in [(40,44),(52,55),(82,84)]:
            t0=bar(a);t1=bar(b)
            for j,t in enumerate(self.times(t1-.52,t0-.05,{'hn','fl','vn'},.29 if a!=82 else .12)):
                sid,cam=lens(next(i for i,row in enumerate(EDIT) if row[0]==a),t)
                xx=(.515-cam[0])/cam[2];yy=(.198-cam[1])/cam[2]
                h=u(.08,.41)
                self.add(t,u(2.65,4.9),[(xx,yy),(.67,u(.008,.2)),(.824,h+.23),(1.095,h-.156)],u(.029,.064),4.32,u(1.42,4.83),3 if j%3 else 0,.4,.99,(t0,t1),.18,True)
        # A first, more distant circle of birds.
        a=bar(48);b=bar(52)
        for j in range(36):
            h=u(.3,.57)
            self.add(a+u(-1.85,3.55),u(5.,7.84),[(1.13,h+.04),(.72,h-.44),(.44,h+.31),(-.09,h-.30)],
                     u(.017,.054),u(3.4,5.4),u(3.,5.1),2,-.46,.9,(a,b),.49)
        self.add(a+.28,8.31,[(1.09,.613),(.761,.134),(.56,.61),(-.146,.239)],.135,2.1,1.46,1,-.54,1,(a,b),.64)
        # Muted, solitary flights behind the cello and the solo violin.
        a,b=bar(59.42),bar(64)
        for x,y,k in [(.0,.21,0),(1.1,.28,3)]:
            self.add(a+1.42+x,8.55,[(-.07,y),(.33,y+.25),(.65,y-.17),(1.09,y-.025)],.043,3.42,5.,k,.5,.87,(a,b),.46)
        # The first downbeat after silence. A real flock expands in depth, clearing
        # the horizon in several streams, then sweeping to the sides of the lens.
        a=bar(72);b=bar(76)
        for i in range(132):
            side=-1 if i%5==0 else 1
            x=.36+u(-.105,.095)
            h=u(.58,.728);y=u(.102,.422)
            z=u(3.8,7.);ss=u(.012,.040)
            t=a+r.triangular(-.06,4.9,.21)
            d=u(4.2,7.37)
            end=u(1.06,1.52) if side>0 else u(-.31,-.04)
            self.add(t,d,[(x,h),(x+u(-.29,.18),y+.05),(.52+.16*side+u(-.17,.24),y-.15),(end,y+u(-.31,.24))],
                     ss,z,u(.82,4.53),2 if i%6 else 1,u(-.70,.85),u(.73,.99),(a-.26,b),u(.06,.62),True)
        for dt,x,y,span,kind in [(0,.22,.706,.139,1),(.31,.29,.76,.108,1),(1.73,.35,.76,.079,1),(3.97,.18,.53,.178,1)]:
            self.add(a+dt,5.01,[(x,y),(.041,.109),(.806,.638),(1.27,-.24)],span,3.55,1.26,kind,.48,1,(a-.2,b),.24,True)
        # In the full orchestra shot leave room for the conductor against the sun.
        for first,stop in [(76,80),(86,88)]:
            a=bar(first);b=bar(stop)
            for i in range(52):
                q=i/52; h=u(.075,.294)
                x0=u(.06,.4)
                self.add(a+u(-2.,2.64),u(4.51,7.42),[(-.15,h+.14),(x0,h-.09),(.624,h+.055),(1.12,h-.125)],
                         u(.014,.043),5.16,4.57,2,.52,u(.71,.98),(a,b),.46)
        # Two big birds coast in formation over a distant flock.
        a,b=bar(88),bar(92)
        for i in range(45):
            h=u(.292,.606);x=u(.086,.576)
            self.add(a+u(-3.2,4.1),u(7.11,11.53),[(-.11,h+.13),(x,h-.20),(.61,h+.24),(1.143,h-.34)],
                     u(.009,.03),5.1,6.1,2,.59,u(.52,.81),(a,b),.78)
        self.add(a-.68,11.12,[(-.13,.52),(.281,.06),(.66,.803),(1.218,.087)],.29,1.39,2.90,1,.52,1,(a,b),.9)
        self.add(a-.02,11.53,[(-.11,.72),(.304,.256),(.713,.797),(1.233,.23)],.178,1.64,3.1,1,.45,1,(a,b),.81)
        # Flute overlaps the first call, before its last three notes.
        a=bar(92)
        for t,off,ink in [(a+.225,0,0),(C.time(92,3),.063,3)]:
            self.add(t,9.48,[(.251,.26+off),(.438,-.19+off),(.61,.468+off),(.762,.056+off)],.06,3.,3.64,ink,.49,.9,(a+.34,bar(95)),.51)
        a=bar(95)
        for t,d,h,ink in [(a+.56,10.82,.58,2),(a+1.276,10.43,.49,0)]:
            self.add(t,d,[(-.07,h),(.253,h-.19),(.434,h+.182),(.648,h-.155)],.098,1.8,8.5,ink,.56,1,None,.57)

if __name__=='__main__':
    from music import make
    birds=Birds(make().ev)
    print('Animated birds',birds.n,'max concurrent',birds.max)
    print('Mesh',[len(a) for a in mesh()])

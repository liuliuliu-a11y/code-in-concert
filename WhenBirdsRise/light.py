"""Timing for glints, percussion dust, filigree and reflected light, from the event log and wave files."""
from story import *
import bisect
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from math import sin,cos

SPOTS=110
class Light:
    def __init__(self,notes):
        self.notes=notes
        self.times=[n.t for n in notes]
        self.stem=[[] for _ in CHANNELS]
        for n in notes:self.stem[CI[n.who]].append(n)
        self.line=[]
        self.extents=[]
        for channel in self.stem:
            self.line.append([n.t for n in channel])
            self.extents.append((min(n.p for n in channel),max(n.p for n in channel)))
        self.lights=self.meters()

    def meters(self):
        # 60 Hz short-term energy with just enough release to smooth sample noise.
        cache=BUILD/'light-levels.npy'
        files=sorted(STEMS.glob('*.wav'))
        if cache.exists() and len(files)==16 and max(x.stat().st_mtime for x in files)<cache.stat().st_mtime:
            m=np.load(cache)
            if m.shape==(round(T*FPS),15):return m
        step=SR//FPS; levels=[]
        assert len(files)==16
        for f in files[:15]:
            buf=sf.read(f,dtype='float32')[0]
            level=10*np.log10(np.mean(buf.reshape(-1,step*2)**2,axis=1)+1e-10)
            ceiling=np.percentile(level[level>-60],98)
            value=np.clip((level-ceiling+31)/31.,0,1)
            levels.append(gaussian_filter1d(maximum_filter1d(value,5,origin=2),sigma=2))
        arr=np.stack(levels,axis=1);np.save(cache,arr)
        return arr
    def norm(self,n,j):
        lo,hi=self.extents[j]
        return (n.p-lo)/max(1,hi-lo)
    def performance(self,t):
        atlas=np.zeros((15,4),'f')
        now=self.lights[clamp(round(t*FPS),0,len(self.lights)-1)]
        for j,steps in enumerate(self.line):
            i=bisect.bisect_right(steps,t+.0001)-1
            if i<0:continue
            n=self.stem[j][i];a=max(0,t-n.t)
            decay=9.7 if j>=9 else 6.3
            impulse=math.exp(-decay*a)*min(1.1,(n.v+6)/94)
            atlas[j]=impulse,now[j],self.norm(n,j),min(99.,a)
        attacks=np.zeros((10,4),'f')
        pos=bisect.bisect_right(self.line[2],t)
        for k,n in enumerate(self.stem[2][max(0,pos-10):pos][::-1]):
            attacks[k]=n.p,(t-n.t),n.v/110,1
        return atlas,attacks

    def key(self,id,n):
        k=n.who
        m=self.norm(n,CI[k])
        # Origins on the printing plates, defined in fractional art coordinates.
        if id==1:
            if k=='cl':return .259+.221*(1-m),.417+.49*(1-m),.8
            if k=='fl':return .56+.278*m,.589-.105*m,.95
        if id==2 and k=='hp':
            pos=.5+.056*math.sin(n.p*1.65)
            return .125+((n.p-39)%38)*.0177+.123*(.52-pos),pos,.76
        if id==3 and k in ('cb','vc','vn') and n.art=='pizz':
            return .64+.026*m,.611-m*.07,.92
        if id==4 and k=='vc':return .62+.03*m,.764-.013*m,1.2
        if id==5 and k in ('fr','sh','tb','bd','cy'):
            if k=='cy':return .843,.292,.99
            return .428+.057*m,.39+.006*m,1.18 if k=='fr' else .53
        if id==7 and k in ('vn','va','vc'):
            p=dict(vn=(.652,.585),va=(.407,.495),vc=(.208,.512))[k]
            return *p,.79
        if id==8 and k in ('hn','vn','fl'):return .476+.084*m,.194+.064*m,1.25 if k=='hn' else .54
        if id==9 and k in ('vc','sv'):
            return (.441,.635,.90) if k=='vc' else (.584,.428,.78)
        if id==10:return .871,.043,.54
        if id==12:
            x,y=[(.24,.721),(.308,.705),(.17,.682),(.794,.848),(.38,.79),(.437,.854),(.668,.795),(.048,.72),(.948,.766),(.32,.713),(.73,.76),(.38,.66),(.749,.85),(.562,.753),(.85,.744)][CI[k]]
            return x,y,.70
        if id in (0,13):
            if k in ('gl','hp','vc'):return .23+m*.441,.746-.058*m,.64 if k!='gl' else 1.4
            return .393 if k=='cl' else .579,.6-.124*m,.73
        return None

    def glints(self,t,view,delta=2.5):
        # Short bursts sit on the instrument. Fine flecks inherit an initial
        # impulse and decay into a common horizontal breeze.
        marks=[]
        last=bisect.bisect_right(self.times,t+.000001)
        first=bisect.bisect_right(self.times,t-delta)
        left,right,mix=view
        for j in range(first,last):
            n=self.notes[j];age=t-n.t
            for (plate,cam),weight in ((left,1-mix),(right,mix)):
                if weight<.005:continue
                source=self.key(plate,n)
                if source is None:continue
                xx,yy,amt=source
                xx=(xx-cam[0])/cam[2]; yy=(yy-cam[1])/cam[2]
                seed=j*18.2323
                gain=weight*amt*(n.v/95)**.91
                if age<.81:
                    marks.append((xx,yy,age,.777,gain,seed,0.,0.))
                many=11 if plate==5 and n.who=='fr' else 4 if n.who in ('hn','cl','fl','vc','sv') else 2
                for a in range(many):
                    v=seed+a*276.551
                    z=.5+.5*cos(v*33.43)
                    dur=.51+1.74*z if plate!=5 else .41+.72*z
                    if age>=dur:continue
                    theta=v*4.1
                    if plate==5:
                        lift=(.143+.19*z)*sin(age*2.72)
                        dx=.095*age*cos(theta)
                    elif plate==8:
                        dx=.231*age+.03*sin(theta)*age
                        lift=.142*age*z+.16*z*sin(age*2.85)
                    else:
                        dx=(.044+.065*cos(theta))*age+.047*sin(1.8*age+.1)*z
                        lift=(.078+.104*sin(theta))*age+.022*z*sin(2.2*age)
                    marks.append((xx+dx,yy-lift,age,dur,gain*.92,v,1.,z))
        return np.array(marks[-SPOTS:],'f')

"""Draw the plates, point-light attacks and a flock of articulated 3D birds in OpenGL."""
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
import moderngl as gl
from story import *
from flight import mesh, Birds
from light import Light, SPOTS
from music import make

def wind():
    rng=np.random.default_rng(888)
    n=512
    cloud=np.zeros((n,n),'f')
    for i,sigma in enumerate([47.,23.,11.,6.,3.,1.5]):
        fluffy=gaussian_filter(rng.normal(size=(n,n)),sigma=sigma,mode='wrap')
        cloud+=.126*(fluffy-fluffy.mean())/fluffy.std()*pow(.738,i)
    return np.uint8(np.clip((cloud+.5)*255,0,255))
def code(name):return (ROOT/'shaders'/name).read_text('utf-8-sig')

class Theatre:
    def __init__(self,width=1920):
        self.size=width,width*9//16
        assert self.size[1]*16==9*width
        c=self.c=gl.create_standalone_context(require=330)
        print('OpenGL',c.info['GL_RENDERER'],self.size,flush=True)
        samples=min(4,c.max_samples)
        self.frame=c.simple_framebuffer(self.size,components=4,samples=samples if samples>=2 else 0)
        self.copy=c.simple_framebuffer(self.size,components=4)
        self.frame.use()
        self.plate=prog=c.program(vertex_shader=code('screen.vert'),fragment_shader=code('stage.frag'))
        self.screen=c.vertex_array(prog,[])
        self.art=[]
        for name in PLATES+['title','farewell']:
            with Image.open(ART/(name+'.png')) as im:
                tex=c.texture(im.size,4,im.convert('RGBA').tobytes(),alignment=1)
            tex.repeat_x=tex.repeat_y=False
            tex.build_mipmaps()
            tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            self.art.append(tex)
        self.mist=c.texture((512,512),1,wind().tobytes())
        self.mist.build_mipmaps()
        for j,name in enumerate(['paperA','paperB','intro','closeTitle','mist']):prog[name].value=j
        self.art[-2].use(2);self.art[-1].use(3);self.mist.use(4)
        score=make()
        self.light=Light(score.ev)
        self.birds=Birds(score.ev)
        self.flight=c.program(vertex_shader=code('flight.vert'),fragment_shader=code('flight.frag'))
        verts,indices=mesh()
        self.buffer=c.buffer(reserve=self.birds.max*14*4,dynamic=True)
        self.vbo=c.buffer(verts.tobytes())
        self.index=c.buffer(indices.tobytes())
        self.bird=c.vertex_array(self.flight,[(self.vbo,'4f','patch4'),
            (self.buffer,'4f 4f 4f 2f /i','location','direction','flight','material')],self.index,index_element_size=4)
        self.spark=c.program(vertex_shader=code('spark.vert'),fragment_shader=code('spark.frag'))
        count=171
        self.flecks=c.buffer(reserve=(SPOTS+count)*8*4,dynamic=True)
        self.motes=c.vertex_array(self.spark,[(self.flecks,'4f 4f /i','seed','traits')])
        rng=np.random.default_rng(31359)
        self.glints=rng.random((count,8),dtype='f')
        self.glints[:,5]*=30.;self.glints[:,6]=2;self.glints[:,4]=.33+.67*self.glints[:,4]
        self.flecks.write(self.glints.tobytes())
        print(len(EDIT),'shots /',self.birds.n,'bird paths /',len(score.ev),'musical cues',flush=True)

    def pixels(self,t):
        c=self.c;self.frame.use()
        c.disable(gl.DEPTH_TEST|gl.BLEND)
        self.frame.clear(.0,.0,.0,.0,depth=1.)
        t=float(t); p=self.plate
        view=shots(t)
        (k,cam),(l,cam2),f=view
        self.art[k].use(0);self.art[l].use(1)
        fade=smooth(.00,.74,t)*(1.-smoothstep_end(t))
        p['t'].value=t;p['scenes'].value=(k,l);p['fade'].value=fade
        p['camA'].value=cam;p['camB'].value=cam2;p['crossfade'].value=f
        energy,strings=self.light.performance(t)
        p['energy'].write(energy.tobytes());p['strings'].write(strings.tobytes())
        self.screen.render(vertices=3)
        sparks=self.light.glints(t,view)
        if len(sparks):self.flecks.write(sparks.tobytes(),offset=self.glints.nbytes)
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE
        self.spark['air'].value=(float(energy[5,1]),float(energy[10,1]),0.,0.)
        self.spark['t'].value=t;self.spark['fade'].value=fade
        self.motes.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=len(sparks)+len(self.glints))
        patch=self.birds.seq[clamp(round(t*FPS),0,len(self.birds.seq)-1)]
        if len(patch):
            c.enable(gl.DEPTH_TEST);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.flight['fade'].value=fade
            self.buffer.write(patch.tobytes())
            self.bird.render(instances=len(patch))
        c.copy_framebuffer(self.copy,self.frame)
        return self.copy.read(components=3,alignment=1)
    def still(self,t,path):
        Image.frombytes('RGB',self.size,self.pixels(t)).save(path)
def smoothstep_end(t):return smooth(232.22,T-.132,t)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('times',type=float,nargs='*',default=[])
    p.add_argument('--width',default=1280,type=int)
    a=p.parse_args()
    scene=Theatre(a.width)
    (BUILD/'stills').mkdir(exist_ok=True)
    for t in a.times or [3.0,16,28,41,59,85,96,119,143,163,169,179,201,227]:
        scene.still(t,BUILD/'stills'/('%.2f.png'%t))

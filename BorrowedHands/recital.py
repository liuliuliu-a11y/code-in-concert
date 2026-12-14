"""One continuous shot. The music drives a compact 88-key inset and the light around the pianist."""
import math
from pathlib import Path
import numpy as np
from PIL import Image
import moderngl as gl
from score import ROOT, BUILD
from gesture import key_x,black,Player

def keyboard_map():
    table=np.zeros((53,4),'f')
    table[:,1]=-1.
    w=0
    for m in range(21,109):
        if black(m):
            table[w,1:3]=m-21,key_x(m)-key_x(21)+.5
        else:
            table[w,0]=m-21
            w+=1
    assert w==52
    return table

class Recital:
    def __init__(self,data,width=1920):
        self.player=Player(data[0]); self.total=data[3]
        self.width=width;self.height=width*9//16
        self.size=self.width,self.height
        c=self.ctx=gl.create_standalone_context(require=330)
        print('Recital',c.info['GL_RENDERER'],self.size,flush=True)
        self.framebuffer=c.simple_framebuffer(self.size,components=4)
        shader=lambda n:(ROOT/'shaders'/n).read_text('utf8')
        prog=self.prog=c.program(vertex_shader=shader('screen.vert'),fragment_shader=shader('recital.frag'))
        self.vao=c.vertex_array(prog,[])
        self.assets=[]
        self.framebuffer.use()
        for i,(tex,fn) in enumerate(zip(('portrait','opening','ending'),('portrait.png','intro.png','outro.png'))):
            with Image.open(ROOT/'assets'/fn) as im:
                t=c.texture(im.size,4,im.convert('RGBA').tobytes())
            t.build_mipmaps();t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            t.repeat_x=t.repeat_y=False
            self.assets.append(t); t.use(i); prog[tex].value=i
        self.mapping=c.texture((53,1),4,keyboard_map().tobytes(),dtype='f4')
        self.mapping.filter=(gl.NEAREST,gl.NEAREST); self.mapping.use(3)
        prog['noteMap'].value=3
        prog['stopTime'].value=float(self.total)
    def frame(self,t):
        prog=self.prog
        k=self.player.keys(t)
        f=np.zeros((24,4),'f')
        for i,n in enumerate(reversed(self.player.around(t,1.74)[-24:])):
            age=t-n.t
            f[i]=(key_x(n.m)-key_x(21)+.5, (.21+n.v*.011)*math.exp(-age*1.96),age,n.hand)
        prog['tm'].value=float(t)
        prog['keys'].write(k.tobytes());prog['fire'].write(f.tobytes())
        prog['strike'].value=tuple(map(float,np.max(k[:,1:3],axis=0)))
        self.vao.render(vertices=3)
        return self.framebuffer.read(components=3,alignment=1)
    def still(self,t,path):
        Image.frombytes('RGB',self.size,self.frame(t)).save(path)
if __name__=='__main__':
    import score
    scene=Recital(score.make(),1920)
    for t in [2.,31.3,100.34,168.7]:
        scene.still(t,BUILD/f'portrait-{t}.png')


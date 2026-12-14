#version 330
in vec2 uv;
out vec4 fragment;
uniform sampler2D paperA,paperB,intro,closeTitle,mist;
uniform vec4 camA,camB;
uniform ivec2 scenes;
uniform float t,crossfade,fade;
uniform vec4 energy[15],strings[10];
const vec2 aspect=vec2(1.77777777,1.);
const vec3 amber=vec3(1.,.656,.233);
float halo(vec2 v,float r){vec2 q=v*aspect/r;return exp(-dot(q,q));}
float thin(float x,float r){return exp(-x*x/r/r);}
float field(vec2 v){return texture(mist,v).r;}
float grain(vec2 p){vec3 x=fract(p.xyx*vec3(.1031,.1030,.0973));x+=dot(x,x.yzx+33.33);return fract((x.x+x.y)*x.z);}
float water(vec2 v,float age){
    float l=length(v*vec2(1.,5.9));
    float dh=age*1.89;
    return (.84*thin(l-.049*dh,.0013)+.41*thin(l-.048*dh+.008,.0011))*smoothstep(0.,.12,dh)*exp(-dh*.834);
}
vec3 lightOnPlate(sampler2D plate,vec4 cam,int s){
    vec2 w=uv*cam.z+cam.xy;
    vec3 color=texture(plate,w).rgb;
    float y=dot(color,vec3(.226,.66,.114));
    float sky=1.-smoothstep(.25,.78,w.y);
    vec2 noiseuv=w*vec2(.92,1.74)-vec2(.011,.0038)*t;
    float mist1=field(noiseuv),mist2=field(vec2(w.x*.61-.018*t,w.y*7.1+.15*mist1));
    float flow=.62*mist1+.38*mist2;
    vec3 gleam=vec3(0.);
    float haloV=0.;
    float r=0.;
    float breezy=.5+.5*sin(6.43*w.x+2.85*w.y-.724*t);
    float wave=clamp(energy[0].y*.29+energy[1].y*.25+energy[8].y*.26+energy[5].y*.31,0.,1.);
    color*=cam.w*(.965+.044*breezy+.046*wave);
    color+=.051*(flow-.47)*(vec3(.61,.778,.84)+.451*y);
    float goldMask=smoothstep(.19,.48,color.r-color.b)*smoothstep(.6,.92,color.r);
    gleam+=goldMask*(.179+.21*wave)*smoothstep(.62,.9,flow)*vec3(1.,.689,.24);
    if(s==0||s==13||s==9){
        if(s==0)haloV+=(.12+.17*energy[0].y+.028*sin(4.*t))*halo(w-vec2(.807,.662),.088);
        if(s==13)haloV+=(.083+.17*energy[9].x)*halo(w-vec2(.582,.579),.174);
        float mask=smoothstep(.643,.659,w.y)*(1.-smoothstep(.911,.986,w.y));
        if(s==9){
            mask*=smoothstep(.18,.231,abs(w.x-.5));
            haloV+=.219*energy[4].y*halo(w-vec2(.58,.423),.168)+.222*energy[3].y*halo(w-vec2(.436,.642),.215);
        }else{
            mask*=1.-smoothstep(.675,.744,w.x);
        }
        if(mask>0.){
            for(int i=0;i<6;i++){
               vec4 pluck=strings[i];
               float x=.112+.022*mod(pluck.x,23.);
               float yy=.72+.095*fract(pluck.x*.38);
               r+=.225*water(w-vec2(x,yy),pluck.y)*pluck.w;
            }
            r+=.33*water(w-vec2(.31+.105*energy[0].z,.69+.167*energy[0].z),energy[0].w);
            r+=.39*water(w-vec2(.637-.104*energy[1].z,.801-.153*energy[1].z),energy[1].w);
            if(s==13)r+=.87*water(w-vec2(.58,.718),energy[9].w);
            float thread=smoothstep(.60,.85,field(vec2(.81*w.x-.042*t,w.y*11.1)+flow*.052));
            gleam+=mask*(.6+.4*flow)*amber*(r+.49*thread*smoothstep(.206,.823,y));
        }
    }else if(s==1){
        haloV+=.123*halo(w-vec2(.438,.454),.121);
        float cl=w.x-.256-(w.y-.412)*.429;
        float fl=w.y-.592+(w.x-.56)*.31;
        float clM=smoothstep(.34,.46,w.y)*(1.-smoothstep(.9,.96,w.y));
        float flM=smoothstep(.55,.59,w.x)*(1.-smoothstep(.88,.94,w.x));
        haloV+=clM*thin(cl,.033)*(.09*energy[0].x+.143*energy[0].y);
        gleam+=flM*thin(fl,.018)*(.189*energy[1].x+.168*energy[1].y)*vec3(.72,.91,1.);
    }else if(s==2){
        float col=w.x+.123*(w.y-.50);
        for(int i=0;i<8;i++){
            vec4 e=strings[i];
            float x=.179+mod(e.x-39.,30.)*.01895;
            float raw=col-x;
            float life=exp(-4.1*e.y)*e.w;
            float shear=thin(w.y-.58+e.y*.76,.294);
            gleam+=(thin(raw,.00074)*1.061+thin(raw,.0048)*.561)*life*shear*vec3(1.,.865,.49);
        }
        haloV+=.132*energy[2].y*halo(w-vec2(.482,.474),.276);
    }else if(s==3){
        haloV+=.26*max(energy[7].x,energy[3].x)*halo(w-vec2(.641,.612),.154);
    }else if(s==4){
        float bow=w.y-.683-(w.x-.236)*.18;
        haloV+=.072*energy[3].y*thin(bow,.006)*smoothstep(.23,.496,w.x)*(1.-smoothstep(.82,.85,w.x));
        haloV+=.133*energy[3].y*halo(w-vec2(.612,.742),.18);
        if(t>129.&&t<141.)color=mix(color,vec3(.03,.096,.117)+color*vec3(.54,.735,.90),.71);
    }else if(s==5){
        vec2 a=(w-vec2(.45,.389))*aspect;
        float shell=length(vec2(a.x*.81-a.y*.59,(a.x*.59+a.y*.81)*1.98));
        float time=energy[10].w;
        haloV+=.234*exp(-6.42*time)*thin(shell-.91*time,.013)+.31*energy[10].x*exp(-shell*shell*8.);
        haloV+=.19*energy[14].y*halo(w-vec2(.846,.293),.205);
    }else if(s==6){
        haloV+=.114*halo(w-vec2(.84,.525),.319);
        gleam+=amber*flow*.09*smoothstep(.52,.78,flow)*smoothstep(.19,.4,w.y);
        if(t>127.&&t<132.)color=mix(color,color*vec3(.40,.69,.77),.61);
    }else if(s==7){
        haloV+=.151*energy[5].y*halo(w-vec2(.668,.579),.196);
        haloV+=.146*energy[6].y*halo(w-vec2(.401,.526),.168);
        haloV+=.134*energy[3].y*halo(w-vec2(.213,.479),.155);
    }else if(s==8){
        haloV+=(.041+.163*energy[8].y+.081*energy[8].x)*halo(w-vec2(.493,.216),.254);
        haloV+=.149*energy[8].y*goldMask;
    }else if(s==10){
        haloV+=.40*energy[0].y*halo(w-vec2(.871,.043),.105)+.17*halo(w-vec2(.858,.71),.144);
        color*=1.-.41*smoothstep(164.28,164.92,t);
    }else if(s==11){
        haloV+=(.094+.12*wave)*halo(w-vec2(.787,.374),.241);
        vec2 d=(w-vec2(.787,.374))*aspect;
        float shafts=field(vec2(.13*atan(d.y,d.x)+t*.0016,.21));
        haloV+=.187*shafts*halo(d,.881);
        if(t>165.03&&t<169.)haloV+=.385*exp(-1.731*max(0.,t-165.197));
    }else if(s==12){
        vec2 am=(w-vec2(.501,.497))*aspect;
        haloV+=(.083+.10*wave+.069*energy[13].x)*halo(am,.25);
        float sun=field(vec2(.131*atan(am.y,am.x)-.0031*t,.23));
        haloV+=.198*sun*halo(am,.721);
    }
    gleam+=haloV*vec3(1.,.698,.256);
    color+=gleam*(vec3(1.)-.53*color);
    // Sparse, engraved wind filaments. The instruments control their visibility.
    vec2 v=uv;
    if(s==0||s==1||s==6||s==8||s==9||s==11||s==12||s==13){
        float strength=0.;
        for(int i=0;i<3;i++){
            float h=float(i);
            float fx=.25*h+.123*t;
            float offset=.221+.027*h+.073*sin(v.x*5.87+.66*h-t*.411)+.02*sin(v.x*9.8+t*.421+h);
            float dy=v.y-offset;
            float q=fract(v.x*.76-fx)-.48;
            strength+=thin(dy,.00057)*thin(q,.118);
        }
        float suppress=(s==0||s==13)?smoothstep(.34,.6,v.x):1.;
        color+=suppress*amber*strength*.163*wave*(.76+.43*flow)*(vec3(1.)-color*.61);
    }
    return color;
}
void main(){
    vec3 c=lightOnPlate(paperA,camA,scenes.x);
    if(crossfade>.00001)c=mix(c,lightOnPlate(paperB,camB,scenes.y),crossfade);
    float vign=dot(uv-.5,uv-.5);
    c*=1.018-.31*vign;
    float start=smoothstep(.80,2.75,t)*(1.-smoothstep(10.42,13.61,t));
    float end=smoothstep(222.66,225.14,t)*(1.-smoothstep(232.23,234.52,t));
    if(start+end>.0001){
        vec4 plate=(t<50.)?texture(intro,uv):texture(closeTitle,uv);
        float val=start+end;
        c*=1.-val*.286*halo((uv-vec2(.269,.248))*vec2(.712,1.),.226);
        c=mix(c,plate.rgb,plate.a*val*.993);
    }
    c+=(grain(gl_FragCoord.xy)-.5)/278.;
    fragment=vec4(c*fade,1.);
}

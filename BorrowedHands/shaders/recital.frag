#version 330
in vec2 uv;
out vec4 col;
uniform sampler2D portrait,opening,ending;
uniform sampler2D noteMap;
uniform float tm,stopTime;
uniform vec2 strike;
uniform vec4 keys[88];
uniform vec4 fire[24];
float noise2(vec2 p){
    vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float sq(float n){return n*n;}
float gauss(vec2 d){return exp(-dot(d,d));}
float softbox(vec2 p,vec2 b,float r){
    vec2 d=abs(p)-b+r;
    float edge=length(max(d,0.))+min(max(d.x,d.y),0.)-r;
    return 1.-smoothstep(-.65,.65,edge);
}
const vec3 cold=vec3(.38,.84,1.);
const vec3 warm=vec3(1.,.717,.322);
const vec3 midnight=vec3(.016,.068,.121);
const float leftX=106.;
const float centreX=503.;
const float rowTop=382.;
const float totalWidth=794.;
const float gap=totalWidth/52.;
const float high=95.;
vec3 ivories(vec2 xy,vec3 b){
    vec2 pos=xy-vec2(leftX,rowTop);
    vec2 e=pos-vec2(totalWidth,high)*.5;
    float inside=softbox(e,vec2(totalWidth,high)*.5+3.,2.8);
    b=mix(b,midnight*.33,.58*softbox(e-vec2(1,4),vec2(totalWidth,high)*.5+3.,2.8));
    b=mix(b,vec3(.043,.116,.157),inside*.90);
    float bevel=softbox(e,vec2(totalWidth,high)*.5+3.3,3.)-softbox(e,vec2(totalWidth,high)*.5+2.22,2.6);
    b=mix(b,vec3(.68,.559,.333),bevel*.78);
    if(pos.x< -1.5 || pos.x>totalWidth+1.5 || pos.y< -2. || pos.y>high+1.5) return b;
    float xx=pos.x/gap;
    int wi=clamp(int(floor(xx)),0,51);
    vec4 map=texelFetch(noteMap,ivec2(wi,0),0);
    vec4 k=keys[int(map.x+.5)];
    float shift=k.x*3.5;
    vec2 rel=vec2(pos.x-(float(wi)+.5)*gap,pos.y-high*.5-shift);
    float white=softbox(rel,vec2(.5*gap-.56,high*.5-shift*.56),1.);
    float lit=clamp(.91*k.x+.45*(k.y+k.z),0.,1.);
    vec3 ivory=mix(vec3(.39,.517,.603),vec3(.719,.79,.798),smoothstep(7.,high,pos.y));
    ivory+=.089*exp(-sq((rel.y-41.)/1.64));
    ivory*=.97-.31*exp(-sq((pos.y-1.)/16.));
    vec3 tone=(k.z>k.y?warm:cold);
    ivory=mix(ivory,tone*(.94+.31*exp(-sq((rel.y-25.)/23.))),lit);
    ivory+=tone*(k.y+k.z)*.24;
    b=mix(b,ivory,white);
    int border=clamp(int(floor(xx+.5)),0,52);
    vec4 d=texelFetch(noteMap,ivec2(border,0),0);
    if(d.y<0.)return b;
    k=keys[int(d.y+.5)];
    shift=k.x*3.;
    vec2 z=vec2(pos.x-d.z*gap,pos.y-29.-shift);
    float octave=softbox(z,vec2(gap*.316,29.3),1.25);
    b*=1.-.44*softbox(z-vec2(1.4,2.2),vec2(gap*.35,29.),1.82);
    lit=clamp(.87*k.x+.81*(k.y+k.z),0.,1.);
    tone=k.z>k.y?warm:cold;
    vec3 ebony=mix(vec3(.021,.047,.083),vec3(.114,.19,.239),smoothstep(-28.,27.,z.y));
    ebony+=vec3(.127,.144,.14)*exp(-sq((z.y-23.2)/1.25));
    ebony+=vec3(.076,.089,.109)*exp(-sq((z.x+3.)/1.1));
    ebony=mix(ebony,tone,lit);
    return mix(b,ebony,octave);
}
void main(){
    // GL packs the first scanline at the bottom. 'uv' here is in delivery order.
    vec2 p=uv*vec2(1920,1080);
    vec3 art=texture(portrait,uv).rgb;
    float finish=smoothstep(stopTime-6.41,stopTime-4.85,tm);
    float title=1.-finish;
    art*=1.-.235*gauss((p-vec2(487.,369.))/vec2(496.,247.));
    // The image stays still. Only the light above the two contacts moves.
    art+=vec3(1.,.575,.194)*(.146*strike.y*gauss((uv-vec2(.36,.753))/vec2(.067,.057))+
                              .112*strike.x*gauss((uv-vec2(.325,.899))/vec2(.061,.053)));
    for(int i=0;i<2;i++){
        float j=float(i);
        vec2 a=vec2(uv.x*16.,uv.y*9.)*(1.+j*.41)+vec2(.126*sin(tm*.24+j),tm*(.112+j*.057));
        vec2 cell=floor(a);
        vec2 q=fract(a)-.17-.66*vec2(noise2(cell),noise2(cell+33.4));
        float v=noise2(cell+42.);
        float twinkle=.56+.44*sin(tm*1.67+v*35.33);
        float sparks=exp(-dot(q,q)*2600.)+.133*exp(-dot(q,q)*126.);
        art+=vec3(1.,.68,.22)*sparks*twinkle*smoothstep(.69,1.,v)*smoothstep(.23,.51,uv.x);
    }
    vec2 st=uv+vec2(0.,.074);
    vec4 overlay=texture(opening,st);
    if(st.y*1080.>439.)overlay.a=0.;
    art=mix(art,overlay.rgb,overlay.a*title*smoothstep(.005,.49,tm));
    if(p.x<976.&&p.y>278.&&p.y<557.){
        vec3 piano=ivories(p,art);
        for(int i=0;i<24;i++){
            vec4 part=fire[i];float age=part.z;
            if(part.y<.001)continue;
            float x=leftX+gap*part.x;
            float amp=part.y;
            vec3 color=mix(cold,warm,part.w);
            vec2 d=p-vec2(x,rowTop);
            piano+=color*amp*(.45*gauss(d/vec2(13.,24.))+.182*gauss(d/vec2(31.,44.)));
            float path=clamp(age/1.66,0.,1.);
            d+=vec2(sin(age*4.9+part.x)*age*3.,path*67.);
            piano+=color*amp*(.72*gauss(d/vec2(1.74,3.41))+.275*gauss(d/vec2(4.89,8.1)));
        }
        art=mix(art,piano,smoothstep(.04,.56,tm)*(1.-smoothstep(stopTime-6.36,stopTime-5.51,tm)));
    }
    vec4 end=texture(ending,uv);
    art+=vec3(1.,.52,.18)*finish*(.04+.04*sin((tm-stopTime)*1.9))*gauss((p-vec2(674.,902.))/vec2(204.,144.));
    art*=1.-.787*finish*smoothstep(918.,981.,p.y);
    art=mix(art,end.rgb,end.a*finish);
    float fade=(.8+.2*smoothstep(0.,.62,tm))*smoothstep(0.,3.36,stopTime-tm);
    col=vec4(art*fade,1.);
}

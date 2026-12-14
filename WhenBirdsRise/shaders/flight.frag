#version 330
in vec4 details;
in vec3 world;
in vec3 feather;
in vec3 colour;
in float tone;
out vec4 outPixel;
uniform float fade;
float inkLine(float x){
    float d=min(fract(x),1.-fract(x));
    float aa=max(.001,fwidth(x));
    return (1.-smoothstep(.012,.033+aa*.64,d))*(1.-smoothstep(.17,.74,aa));
}
float spot(vec2 point,vec2 centre,float r){
    return 1.-smoothstep(r*.78,r,length(point-centre));
}
void main(){
    float mode=colour.x;
    bool metallic=mode<.5;
    bool white=mode>2.5;
    vec3 n=normalize(cross(dFdx(world),dFdy(world)));
    float light=abs(dot(n,normalize(vec3(.27,-.54,.81))));
    float part=details.x,a=details.z,b=details.w;
    float stream=0.;
    if(part>2.5&&part<3.5){
        stream+=.38*inkLine(16.*a+3.36*b*a-.32*b*b)*smoothstep(.16,.52,b);
        stream+=.74*inkLine(.965*b);
        stream+=.36*inkLine(.45+3.0*b)*(1.-smoothstep(.18,.4,b));
        stream+=.38*inkLine(1.19*b+.26);
    }
    if(part>3.5)stream+=.31*inkLine(b*5.+.31);
    vec3 edge=vec3(1.,.756,.341);
    vec3 c=vec3(.026,.112,.146);
    if(metallic||white){
        c=mix(vec3(1.,.753,.292),vec3(1.,.95,.726),float(white));
        c*=.94+.227*light;
        if(part<2.5)c*=1.08;
        c=mix(c,vec3(.431,.189,.020),clamp(stream,0.,.73)*tone);
    }else{
        c=mix(vec3(.027,.102,.122),vec3(.054,.189,.224),light);
        c=mix(c,vec3(.309,.424,.381),.41*min(stream,1.)*tone);
        if(mode<1.5){
            if(part<.5)c=mix(c,vec3(.985,.808,.551),1.-smoothstep(-.065,-.006,feather.z));
            if(part>.5&&part<1.5){
                c=mix(c,vec3(.83,.266,.121),1.-smoothstep(-.002,.045,feather.z));
                c=mix(c,vec3(1.,.824,.45),spot(feather.xz,vec2(.256,.065),.018));
                c=mix(c,vec3(.001,.04,.04),spot(feather.xz,vec2(.256,.065),.012));
            }
            float rim=pow(1.-abs(dot(n,normalize(world))),3.);
            c=mix(c,edge,rim*.43*tone);
            if(part>2.5&&part<3.5)c=mix(c,edge, .75*tone*(1.-smoothstep(.012,.057,b)));
        }
    }
    // Distant birds are in warm atmospheric haze.
    float alpha=colour.z*fade;
    if(alpha<.007) discard;
    outPixel=vec4(c,alpha);
}

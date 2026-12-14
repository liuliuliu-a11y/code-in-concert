#version 330
in vec2 tex;
in vec4 dust;
in float type;
out vec4 pixel;
void main(){
    float r=dot(tex,tex);
    float light=0.;
    if(type<.5){
        vec2 a=abs(tex);
        light=.33*exp(-r*6.)+.73*exp(-r*87.)+.46*exp(-a.x*70.-a.y*3.8)+.61*exp(-a.y*84.-a.x*2.9);
    }else{
        light=.24*exp(-r*3.71)+.95*(1.-smoothstep(.17,.54,abs(tex.x)*1.39+abs(tex.y)*.68));
    }
    pixel=vec4(dust.rgb,dust.a*light);
}

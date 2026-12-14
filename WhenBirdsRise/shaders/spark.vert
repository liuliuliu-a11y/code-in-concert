#version 330
uniform float t,fade;
uniform vec4 air;
in vec4 seed;
in vec4 traits;
out vec2 tex;
out vec4 dust;
out float type;
float random(float x){return fract(sin(x*16.936)*1385.56);}
void main(){
    int k=gl_VertexID;
    vec2 p=vec2(float(k%2),float(k/2))*2.-1.;
    vec2 centre=seed.xy;
    float age=seed.z;
    float span=seed.w;
    float magnitude=traits.x, phase=traits.y, z=traits.w;
    type=traits.z;
    float r=.005;
    float angle=0.;
    float alpha=1.;
    vec3 c=vec3(1.,.798,.337);
    if(type>1.5){
        centre=fract(centre+vec2(t*(.012+.025*z),-.012*t*(.71+z))+vec2(.031*sin(t*.39+phase),.062*sin(t*.529+phase)));
        alpha=(.19+.14*air.x+.2*air.y)*magnitude*pow(.52+.48*sin(phase+1.66*t),1.76);
        alpha*=smoothstep(.0,.045,centre.y)*(1.-smoothstep(.955,1.,centre.y));
        r=.00215+.0068*pow(z,4.);
        angle=phase+t*.62;
    }else if(type>.5){
        angle=phase+t*.93;
        alpha=(1.-smoothstep(.08,1.,age/span))*.844*magnitude;
        r=.0031+.0031*z;
    }else{
        c=vec3(1.,.885,.49);alpha=exp(-age*6.9)*magnitude;
        r=.026+.021*age;
    }
    tex=p;
    p=mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*p;
    gl_Position=vec4((centre+p*r*vec2(.5625,1.))*2.-1.,0.,1.);
    dust=vec4(c,alpha*fade);
}

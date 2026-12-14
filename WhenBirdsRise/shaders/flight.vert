#version 330
in vec4 patch4;
in vec4 location;
in vec4 direction;
in vec4 flight;
in vec2 material;
out vec4 details;
out vec3 world;
out vec3 feather;
out vec3 colour;
out float tone;
const float PI=3.14159265;
void main() {
    float bank=direction.w;
    float phase=flight.x, power=flight.y, sweep=flight.z;
    float scale=location.w;
    float part=patch4.x, side=patch4.y, a=patch4.z, b=patch4.w;
    vec3 f=direction.xyz;
    vec3 s0=normalize(cross(vec3(0,-1,0),f));
    vec3 u0=cross(f,s0);
    vec3 s=cos(bank)*s0-sin(bank)*u0;
    vec3 u=cos(bank)*u0+sin(bank)*s0;
    // Object coordinates in the direction of flight, to port, and up.
    vec3 pos=vec3(0);
    float beta=b*2.*PI,angle=.5*PI-a*PI;
    vec3 ball=vec3(sin(angle),cos(angle)*cos(beta),cos(angle)*sin(beta));
    if(part<.5){
        pos=vec3(-.023,0.,0.)+ball*vec3(.287,.088,.092);
        pos.yz*=.98+.36*ball.x;
    }else if(part<1.5){
        pos=vec3(.215,0.,.041)+ball*vec3(.114,.082,.081);
    }else if(part<2.5){
        pos=vec3(.281+.122*a,.050*(1.-a)*cos(beta),.029+.035*(1.-a)*sin(beta)-.001*a);
    }else if(part<3.5){
        float e=sin(phase);
        float wrist=sin(phase-.83);
        float flex=clamp(.5-.5*cos(phase),0.,1.);
        float shoulder=.109+.16*sweep+power*e*.945;
        float hand=.02+.09*sweep+power*(wrist*.834-.31*flex);
        // Wingtips retain speed through reversal, with a smooth wrist.
        float outer=.5*((a-.413)+sqrt((a-.413)*(a-.413)+.004));
        float inner=a-outer;
        float bone=inner*cos(shoulder)+outer*cos(hand);
        float up=inner*sin(shoulder)+outer*sin(hand);
        float wristbend=.139*power*outer*flex;
        float leading=.115+.093*sin(a*PI)-.101*a*a-.238*pow(a,5.)-wristbend;
        float chord=(.30+.047*sin(PI*a))*pow(max(.000001,1.-a*a),.76);
        float p=leading-chord*b;
        up+=sin(PI*b)*chord*.123-.112*power*b*sin(phase-.35)*a;
        pos=vec3(p,side*(.036+bone-wristbend),up+.025);
    }else{
        float fork=pow(b,3.14);
        float along=.23+.295*fork;
        pos=vec3(-.179-a*along,
           side*(.059*b+a*(.128+.139*sweep)*b),
           .004+.043*a*sin(sweep*4.5)+.062*power*a*sin(phase-.85));
    }
    vec3 p=location.xyz+scale*(f*pos.x+s*pos.y+u*pos.z);
    world=p;
    feather=pos;
    colour=vec3(material,flight.w);
    tone=clamp(location.w/location.z*18.,0.,1.);
    details=vec4(part,side,a,b);
    gl_Position=vec4(p.x*1.125,p.y*2.,.99*p.z-.24,p.z);
}

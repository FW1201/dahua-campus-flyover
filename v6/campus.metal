#include <metal_stdlib>
using namespace metal;
struct Vertex {packed_float3 p;uint material;uint bone;};
struct Frame {float4x4 camera;float4 info;};
struct Raster {float4 clip [[position]];float3 world;uint m [[flat]];};
constant float3 sun=float3(.48,-.56,.67764);
constant float3 ex=float3(.7592566,.6507914,0);
constant float3 ey=cross(sun,ex);
float3 lightSpace(float3 p){return float3(dot(ex,p)/184.,dot(ey,p)/184.,.5-dot(p,sun)/500.);}
float3 deform(Vertex v,float4x4 model,device const float4x4* bones,float f){
 float3 p=((v.bone?bones[v.bone]:model)*float4(float3(v.p),1)).xyz;
 return p;
}
vertex float4 lightVS(uint i [[vertex_id]], uint j [[instance_id]],device const Vertex* v [[buffer(0)]],device const float4x4* mat [[buffer(1)]],device const float4x4* bone [[buffer(2)]]){
 return float4(lightSpace(deform(v[i],mat[j],bone,0)),1);
}
vertex Raster vs(uint i [[vertex_id]],uint j [[instance_id]],device const Vertex* v [[buffer(0)]],device const float4x4* mat [[buffer(1)]],device const float4x4* bone [[buffer(2)]],constant Frame& f [[buffer(3)]]){
 Vertex vert=v[i];float3 p=deform(vert,mat[j],bone,f.info.z);
 float4x4 c=f.camera;
 float3 q=p-c[3].xyz;
 float d=-dot(q,c[2].xyz);float lens=c[3].w/18.;
 return {float4(dot(q,c[0].xyz)*lens,dot(q,c[1].xyz)*lens*1.7777778,.18,d),p,vert.material};
}
constant constexpr sampler smp(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
float visibility(depth2d<float> tex, float3 pos,float spread){
 float3 q=lightSpace(pos);float2 uv=q.xy*float2(.5,-.5)+.5;
 if(any(abs(q.xy)>.999))return 1.;
 float s=0;
 for(int i=0;i<8;i++){
  float theta=float(i)*2.4;
  s+=tex.sample_compare(smp,uv+float2(cos(theta),sin(theta))*(sqrt(float(i)+.16)*spread/368.),q.z-.000096);
 }
 return s*.125;
}
float hash(float2 p){float3 t=fract(float3(p.xyx)*float3(.1031,.11369,.13787));t+=dot(t,t.yzx+19.19);return fract((t.x+t.y)*t.z);}
float n(float2 p){
 float2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(hash(a),hash(a+float2(1,0)),b.x),mix(hash(a+float2(0,1)),hash(a+1.),b.x),b.y);
}
float fb(float2 p){return n(p)*.52+n(2.11*p+4.5)*.28+n(p*4.42+8.9)*.14+n(p*9.7)*.06;}
float3 sky(float3 ray){
 float t=saturate(ray.z);
 float3 color=mix(float3(.693,.918,1.22),float3(.093,.34,.76),smoothstep(.0,.43,t));
 float2 uv=ray.xy/(t+.04);float v=fb(uv*1.24+float2(7,3))+.145*fb(uv*13.);
 color=mix(color,float3(1.33,1.43,1.58)*(v*.74+.61),smoothstep(.54,.73,v)*smoothstep(.03,.30,t));
 return color+pow(saturate(dot(ray,sun)),12.)*float3(1.2,1.,.72);
}
float grid(float2 uv,float gap){
 float2 w=max(fwidth(uv),.0001),q=abs(fract(uv+.5)-.5);
 float2 joints=(1.-smoothstep(gap-w*.5,gap+w*.5,q))*(1.-smoothstep(.22,.74,w));
 return max(joints.x,joints.y);
}
fragment half4 fs(Raster r [[stage_in]],constant Frame& f [[buffer(3)]],depth2d<float> shadow [[texture(0)]],depth2d<float> moving [[texture(1)]]){
 float3 p=r.world,v=f.camera[3].xyz-p;
 float d=length(v);v/=d;
 float3 norm=cross(dfdx(p),dfdy(p));norm*=rsqrt(max(dot(norm,norm),1e-24f));
 if(dot(norm,v)<0)norm=-norm;
 float3 an=abs(norm);
 float2 uv=(an.z>.7)?p.xy:float2((an.y>an.x)?p.x:p.y,p.z);
 uint kind=r.m>>24;
 float3 col=float3(r.m&255,(r.m>>8)&255,(r.m>>16)&255)/255.;col*=col;
 float scale=max(length(dfdx(uv)),length(dfdy(uv)));
 float grain=(n(uv*48.)-.5)*(1.-smoothstep(.009,.08,scale));
 float detail=fb(uv*.69);
 float direct=saturate(dot(norm,sun));
 float sh=visibility(shadow,p+norm*.066,.033);
 float3 q=lightSpace(p+norm*.031);
 if(all(abs(q.xy)<.997)) sh*=moving.sample_compare(smp,q.xy*float2(.5,-.5)+.5,q.z-.00014);
 float occ=1.;float3 extra=0;float shininess=.025;
 if(kind==1||kind==2){
  float a=fb(uv*.088+8.4),b=fb(uv*3.56);
  float dry=smoothstep(.53,.73,.68*a+.21*detail+.11*b);
  if(kind==2)col=mix(float3(.114,.232,.058),float3(.302,.208,.078),dry);
  else col=mix(col*float3(.88,.95,.8),col*float3(1.83,1.21,1.12),dry);
  col*=.48+.48*detail+.52*b+.32*grain+.17*(n(uv*19.)-.5);
  if(kind==2)col*=.92+.09*smoothstep(-.6,.6,sin(dot(p.xy,float2(.9,.55))));
 }else if(kind==3){
  float noise=fb(p.xy*5.+p.z);
  float k=fb((p.xy+p.z*float2(.56,1.2))*15.);
  col*=.44+.94*noise+.46*(detail-.5)+.34*grain+.78*(k-.5);
  col*=float3(.919,.86,.83);
  if(k<.34&&scale<.125)discard_fragment();
  direct=.36+.62*abs(dot(norm,sun));occ=.79+.21*saturate(p.z/6.);
  norm.z=.36;sh=mix(sh,.98,.085);shininess=.005;
 }else if(kind==4||kind==10||kind==11){
  float3 ray=reflect(-v,norm);
  float a=pow(1.-saturate(dot(norm,v)),4.);
  float2 ruv=ray.xy*5.+p.xy*.046+ray.z;
  float refl=fb(ruv*1.6);
  float bg=smoothstep(.025,.085,ray.z+.038-.17*refl+.1*n(ruv*7.));
  float3 reflection=mix(float3(.021,.055,.034)*(.6+1.1*refl),float3(.54,.76,.99)*(.48+refl),bg);
  if(kind==4){
   float panel=hash(floor(uv*float2(1.,.295)+.1));
   float drape=smoothstep(.69,.72,panel)*(.85+.15*sin(uv.x*41.));
   col=col*(.52+panel*.49)+float3(.17,.151,.119)*drape;
   extra=reflection*(.13+.45*a)*(.65+.35*sh)+float3(.018,.022,.027);
  }else if(kind==10){
   col*=1.+grid(uv*float2(6,4),.023)*1.2;
   extra=reflection*(.045+.12*a);
  }else{
   float rr=length(p.xy-float2(4.762,-26.43));float wave=sin(rr*32.-f.info.z*.28+fb(uv*4.+f.info.z*.013)*5.);
   extra=reflection*.17+float3(.03,.115,.132)*(.38+.29*wave)+.055*detail+.085*pow(saturate(wave),9.);
  }
  shininess=.24;
 }else if(kind==5||kind==6||kind==13){
  float2 cell=kind==6?float2(.30,.075):(kind==13?float2(.6):float2(.09));
  float g=grid(uv/cell,kind==13?.014:.023);
  col*=1.-g*(kind==13?.53:.26)+.105*(detail-.5)+.04*grain;
  col*=1.-.15*exp(-max(0.,p.z)*2.);
 }else if(kind==7){
  float u=an.x>an.y?p.y:p.x;
  float rib=grid(float2(u/.218,.5),.051);
  col*=.92+.12*detail+.08*grain-.17*rib;
  shininess=.086;
 }else if(kind==8||kind==9){
  float v0=fb(uv*5.18);
  col*=.73+detail*.32+.22*v0+.28*grain;
  if(kind==8)col*=1.-.26*grid(uv/1.46,.0045);
  else col*=.94+.13*n(uv*.19);
 }else if(kind==12){shininess=.42;extra=.135*col+.043;if(col.r>col.b*2.){col*=float3(.82,.66,.22);extra=float3(.096,.055,.012);}}
 else if(kind==14||kind==18){col*=.63+.74*fb(uv*float2(6,1))+.14*grain;shininess=.12;}
 else if(kind==16){return half4(1.6,1.53,1.31,1);}
 else if(kind==17){col*=.74+.24*sin(uv.x*27.+detail)+.33*detail;}
 else col*=.947+.10*detail+.07*grain;
 if(kind==1)col*=float3(.96,.81,.88);
 float3 sunlit=float3(1.37,1.206,.985)*direct*sh;
 float3 ambient=float3(.40,.476,.59)*(.82+.24*norm.z)+float3(.098,.077,.041)*(1.-norm.z);
 if(p.x>-46&&p.x<21&&p.y<-1.1&&p.y>-3.58&&p.z<3.15)ambient+=float3(.36,.30,.22)*(.87+.13*cos(p.x*.628));
 float spec=pow(saturate(dot(normalize(v+sun),norm)),42.)*sh*shininess;
 float3 outColor=col*(sunlit+ambient*occ)+spec+extra;
 float haze=1.-exp(-.000218*max(d-28.,0.)-.0000037*pow(max(0.,d-275.),2.));
 return half4(half3(mix(outColor,float3(.56,.708,.89),haze)),1.h);
}
kernel void finish(texture2d<float,access::read> raw [[texture(0)]],depth2d<float,access::read> depth [[texture(1)]],
 texture2d<float,access::write> out [[texture(2)]],constant Frame& f [[buffer(0)]],uint2 id [[thread_position_in_grid]]){
 uint2 wh=uint2(out.get_width(),out.get_height());if(any(id>=wh))return;
 float2 xy=(float2(id)+.5)/float2(wh)*2.-1.;float4x4 c=f.camera;
 float3 rgb=raw.read(id).rgb;float z=depth.read(id);
 if(z<=0.)rgb=sky(normalize(c[0].xyz*xy.x-c[1].xyz*xy.y*.5625-c[2].xyz*c[3].w/18.));
 else{
  float d=.18/max(z,.0001);float base=d*36./c[3].w/float(wh.x);
  float radius=clamp(1.1/base,4.,92.);float ao=0;
  for(int i=0;i<10;i++){
   float angle=float(i)*2.39996;float dist=1.55+radius*pow((float(i)+.4)*.10,2.);
   int2 delta=int2(round(float2(cos(angle),sin(angle))*dist));float slope[2];
   for(int j=0;j<2;j++){
    int2 pt=clamp(int2(id)+(j*2-1)*delta,int2(0),int2(wh)-1);
    float a=d-.18/max(depth.read(uint2(pt)),.0001);
    float b=dist*base;
    slope[j]=(a*rsqrt(a*a+b*b))*(1.-smoothstep(.48,2.85,abs(a)));
   }
   ao+=max(0.,slope[0]+slope[1]-.06);
  }
  rgb*=max(.35,1.-ao*.071);
 }
 float vig=1.-.056*dot(xy,xy);
 rgb*=vig*.866;
 rgb=mix(float3(dot(rgb,float3(.2126,.7152,.0722))),rgb,1.015);
 rgb=max(rgb,0.);
 rgb=(rgb*(2.51*rgb+.03))/(rgb*(2.43*rgb+.59)+.14);
 rgb=pow(saturate(rgb),float3(.45455));
 rgb+=.003*(hash(float2(id))-.5);
 out.write(float4(rgb,1),id);
}

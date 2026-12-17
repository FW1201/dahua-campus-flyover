#include <metal_stdlib>
using namespace metal;
struct Vertex {packed_float3 p;uint material;uint bone;uint uv;};
struct Frame {float4x4 camera;float4 info;float4x4 prior;};
struct Raster {float4 clip [[position]];float3 world;uint m [[flat]];float2 uv;float3 normal;};
constant float3 sun=float3(.439,-.512,.7377);
constant float3 ex=float3(.7592566,.6507914,0);
constant float3 ey=cross(sun,ex);
constant float PI=3.14159265;
constexpr sampler sRepeat(coord::normalized,address::repeat,filter::linear,mip_filter::linear,max_anisotropy(4));
constexpr sampler sClamp(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
constexpr sampler sSky(coord::normalized,s_address::repeat,t_address::clamp_to_edge,filter::linear,mip_filter::linear);
constexpr sampler smp(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
float3 lightSpace(float3 p){return float3(dot(ex,p)/187.,dot(ey,p)/187.,.5-dot(p,sun)/620.);}
float3 skyDir(int j){
 float z=(float(j)+.5)/24.,a=float(j)*2.3999632;
 return float3(float2(cos(a),sin(a))*sqrt(1.-z*z),z);
}
float3 shadowCoord(float3 p,float3 dir){
 float3 right=normalize(float3(dir.y,-dir.x,0)),up=cross(dir,right);
 return float3(dot(p,right)/192.,dot(p,up)/192.,.5-dot(p,dir)/750.);
}
float3 deform(Vertex v,float4x4 model,device const float4x4* bones,float f){
 float3 p=((v.bone?bones[v.bone]:model)*float4(float3(v.p),1)).xyz;
 if((v.material>>24)>=32&&f>0){
  float2 uv=float2(as_type<half2>(v.uv));
  float wind=sin(p.y*.43+p.x*.71+f*.065)+.37*sin(f*.131+p.z*3.+p.x*1.2);
  p.xy+=float2(.021,.009)*uv.y*wind*saturate(.17+p.z*.19);
 }
 return p;
}
float2 leafUV(Vertex v){return (v.material>>24)>=32?float2(0,1)+float2(1,-1)*float2(as_type<half2>(v.uv)):float2(0);}
float4 foliage(texture2d_array<float> leaf,uint kind,float2 uv){
 uint layer=kind-32;if(layer>=6)layer-=6;
 return leaf.sample(sClamp,uv,layer,bias(-.32));
}
vertex Raster lightVS(uint i [[vertex_id]],uint j [[instance_id]],device const Vertex* v [[buffer(0)]],device const float4x4* mat [[buffer(1)]],device const float4x4* bone [[buffer(2)]],constant int& view [[buffer(4)]]){
 Vertex vert=v[i];float3 p=deform(vert,mat[j],bone,0.);
 return {float4(view<0?lightSpace(p):shadowCoord(p,skyDir(view)),1),p,vert.material,leafUV(vert),float3(0)};
}
fragment void cutShadow(Raster r [[stage_in]],texture2d_array<float> leaf [[texture(4)]]){
 uint k=r.m>>24;if(k>=32&&foliage(leaf,k,r.uv).a<.295)discard_fragment();
}
// Capture radiance around the courtyard, entrances, athletic field and three school wings.
constant float3 centers[8]={float3(4,-26,3),float3(29,-54,4),float3(48,-83,4),float3(6,-91,3),float3(-35,114,4),float3(-10,68,6),float3(-22,10,6),float3(57,8,5)};
float3 axisF(int face){return float3((face<2),(face>=2&&face<4),face>=4)*(face%2?-1.:1.);}
float3 axisX(int face){return face<4?cross(axisF(face),float3(0,0,1)):float3(1,0,0);}
vertex Raster probeVS(uint i [[vertex_id]],uint j [[instance_id]],device const Vertex* v [[buffer(0)]],device const float4x4* mat [[buffer(1)]],device const float4x4* bone [[buffer(2)]],constant int& view [[buffer(4)]]){
 Vertex vert=v[i];float3 p=deform(vert,mat[j],bone,0.);int face=view%6;float3 q=p-centers[view/6];
 float3 fw=axisF(face),right=axisX(face);
 return {float4(dot(q,right),dot(q,cross(right,fw)),.24,dot(q,fw)),p,vert.material,leafUV(vert),float3(0)};
}
float3 baseColor(uint m){float3 c=float3(m&255,(m>>8)&255,(m>>16)&255)/255.;return c*c;}
fragment half4 probeFS(Raster r [[stage_in]],texture2d_array<float> leaf [[texture(4)]]){
 uint k=r.m>>24;float3 c=baseColor(r.m);
 if(k>=32){float4 t=foliage(leaf,k,r.uv);if(t.a<.24)discard_fragment();c*=.86;}
 if(k==4)c*=.5;
 return half4(half3(c*.78),1.h);
}
float3 skyMap(texture2d<float> sk,float3 ray,float lod){
 float u=atan2(ray.y,ray.x)/(2.*PI)+.732;
 float v=acos(saturate(ray.z))/(.5*PI);
 return sk.sample(sSky,float2(u,v),level(lod)).rgb;
}
float3 localReflection(texture2d_array<float> cube,texture2d<float> sk,float3 p,float3 ray,float rough){
 int probe=0;float m=1e8;
 for(int i=0;i<8;i++){float2 q=p.xy-centers[i].xy;float l=dot(q,q);if(l<m){m=l;probe=i;}}
 float3 q=normalize(ray+(p-centers[probe])*.032);
 float3 a=abs(q);int face=a.z>max(a.x,a.y)?(q.z>0?4:5):a.x>a.y?(q.x>0?0:1):(q.y>0?2:3);
 float3 right=axisX(face),fw=axisF(face);
 float2 uv=float2(dot(q,right),-dot(q,cross(right,fw)))/dot(q,fw)*.5+.5;
 float4 l=cube.sample(sClamp,uv,probe*6+face,level(rough));
 return l.rgb+skyMap(sk,ray,3.+rough)*(1.-l.a)*.96;
}
vertex Raster vs(uint i [[vertex_id]],uint j [[instance_id]],device const Vertex* v [[buffer(0)]],device const float4x4* mat [[buffer(1)]],device const float4x4* bone [[buffer(2)]],constant Frame& f [[buffer(3)]]){
 Vertex vert=v[i];float3 p=deform(vert,mat[j],bone,f.info.z);
 float4x4 c=f.camera;float3 q=p-c[3].xyz;
 float d=-dot(q,c[2].xyz);float lens=c[3].w/18.;
 float3 n=vert.bone?(bone[vert.bone]*float4(float3(as_type<char4>(vert.uv).xyz)/127.,0.)).xyz:float3(0.);
 return {float4(dot(q,c[0].xyz)*lens,dot(q,c[1].xyz)*lens*1.7777778,.18,d),p,vert.material,leafUV(vert),n};
}
float shadowMask(depth2d<float> tex,float3 p,float cosine){
 float3 q=lightSpace(p);
 if(any(abs(q.xy)>.999))return 1.;
 float2 uv=q.xy*float2(.5,-.5)+.5;
 constexpr sampler ns(coord::normalized,address::clamp_to_edge,filter::nearest);
 float blockers=0.,sum=0.;
 for(int i=0;i<6;i++){
  float a=i*2.39996;float2 pos=uv+float2(cos(a),sin(a))*.00048;
  float z=tex.sample(ns,pos);
  float delta=(q.z-z)*620.;
  if(delta>.33){blockers+=1;sum+=delta;}
 }
 float radius=.043+min(.55,sum/max(blockers,1.)*.051);
 float lit=0.;
 for(int i=0;i<16;i++){
  float a=i*2.39996;float2 xy=float2(cos(a),sin(a))*(sqrt((i+.33)/16.)*radius/374.);
  lit+=tex.sample_compare(smp,uv+xy,q.z-.000083-(1.-cosine)*radius*.0014);
 }
 return lit/16.;
}
float skylight(depth2d_array<float> ao,float3 p,float3 nrm,bool leaf){
 float occ=0.,weight=0.;
 for(int i=0;i<24;i++){
  float3 dir=skyDir(i);float w=leaf?.42+.58*dir.z:max(dot(dir,nrm),0.);
  float3 q=shadowCoord(p,dir);
  occ+=w*(all(abs(q.xy)<.998)?ao.sample_compare(smp,q.xy*float2(.5,-.5)+.5,i,q.z-.00024):1.);
  weight+=w;
 }
 return occ/max(.1,weight);
}
float hash(float2 p){float3 t=fract(float3(p.xyx)*float3(.1031,.11369,.13787));t+=dot(t,t.yzx+19.19);return fract((t.x+t.y)*t.z);}
float n(float2 p){
 float2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(hash(a),hash(a+float2(1,0)),b.x),mix(hash(a+float2(0,1)),hash(a+1.),b.x),b.y);
}
float fb(float2 p){return n(p)*.52+n(2.11*p+4.5)*.28+n(p*4.42+8.9)*.14+n(p*9.7)*.06;}
float grid(float2 uv,float gap){
 float2 w=max(fwidth(uv),.0001),q=abs(fract(uv+.5)-.5);
 float2 joints=(1.-smoothstep(gap-w*.5,gap+w*.5,q))*(1.-smoothstep(.22,.74,w));
 return max(joints.x,joints.y);
}
fragment half4 fs(Raster r [[stage_in]],constant Frame& f [[buffer(3)]],depth2d<float> shadow [[texture(0)]],depth2d<float> moving [[texture(1)]],texture2d_array<float> albedo [[texture(2)]],texture2d_array<float> relief [[texture(3)]],texture2d_array<float> leaf [[texture(4)]],depth2d_array<float> ao [[texture(5)]],texture2d_array<float> reflections [[texture(6)]],texture2d<float> sk [[texture(7)]]){
 float3 p=r.world,v=f.camera[3].xyz-p;float d=length(v);v/=d;
 uint k=r.m>>24;float3 col=baseColor(r.m);
 float3 norm=cross(dfdx(p),dfdy(p));norm*=rsqrt(max(dot(norm,norm),1e-23f));
 if(dot(r.normal,r.normal)>.07)norm=normalize(r.normal);
 if(dot(norm,v)<0)norm=-norm;
 float3 an=abs(norm);
 float2 uv=an.z>.72?p.xy:float2(an.y>an.x?p.x:p.y,p.z);
 float footprint=max(length(dfdx(uv)),length(dfdy(uv)));
 bool foliageHit=k>=32;
 float3 extra=0.;float rough=.77;
 float3 geo=norm;
 if(foliageHit){
  float4 t=foliage(leaf,k,r.uv);
  float cut=mix(.37,.19,smoothstep(.026,.238,footprint));
  if(t.a<cut)discard_fragment();
  float3 pigment=t.rgb/max(.17,t.a);float y=dot(pigment,float3(.24,.63,.13));
  col=pow(pigment,float3(2.14))*float3(.60,.74,.75);
  col*=(.78+.52*n(p.xy*.43+p.z*.12))*mix(float3(.8,1.,1.05),float3(1.14,1.01,.79),fb(p.xy*.085));
  if(k>=38)col=float3(.28,.325,.045)*(.21+2.7*y*y);
  col*=mix(.57,1.15,saturate(p.z*.134));
  if(k>=38)col*=2.19;
  rough=.69;
 }else{
  float detail=fb(uv*.67);
  float grain=(n(uv*45.)-.5)*(1.-smoothstep(.009,.077,footprint));
  int id=-1;float metres=3.2,scale=.28;
  if(k==1||k==2){id=k==1?0:1;metres=k==1?3.65:5.76;scale=.39;}
  if(k==5||k==6||k==28){id=4;metres=3.05;scale=.052;}
  if(k==7||k==8||k==9||k==25||k==26||k==27||k==29){id=3;metres=k==8?3.:k==29?1.57:6.;scale=k==7?.048:.17;}
  if(k==18){id=5;metres=1.36;scale=.63;}
  if(k==23||k==24){id=k==23?6:2;metres=k==23?19.:6.4;scale=.29;}
  if(id>=0){
   float2 st=uv/metres;
   float3 raw=albedo.sample(sRepeat,st,id).rgb;
   float4 tex=relief.sample(sRepeat,st,id);
   float2 offset=tex.xy*2.-1.;
   float3 bump=an.z>.72?float3(offset,0.):an.y>an.x?float3(offset.x,0.,offset.y):float3(0.,offset);
   norm=normalize(norm+bump*scale);
   rough=clamp(tex.w,.27,.96);
   float y=dot(raw,float3(.30,.57,.13));
   if(k==1||k==2){
    float2 rot=float2(st.x*.65-st.y*.74,st.y*.65+st.x*.74);
    float dryness=fb(uv*.082);
    float3 second=albedo.sample(sRepeat,rot*.64+1.43,1).rgb;
    float varied=(y/(k==1?.51:.389)*.58+.42*second.g/.376);
    float dry=smoothstep(.476,.729,.67*dryness+.21*detail+.12*varied*.5);
    col=mix(k==1?float3(.093,.159,.034):float3(.117,.175,.051),float3(.237,.157,.068),dry*(k==1?.36:.95));
    col*=clamp(pow(varied,1.86),.29,2.5)*(.56+detail*.42+dryness*.44);
    if(k==2)col*=.96+.07*smoothstep(-.6,.6,sin(dot(p.xy,float2(.9,.55))));
    if(p.z<-.2&&k==1)col*=.77;
   }else if(k==5||k==6||k==28){
    float2 cell=k==6?float2(.30,.075):k==28?float2(.13,.52):float2(.081);
    float g=grid(uv/cell,.026);
    float streak=fb(uv*float2(5.4,.37));
    float stain=pow(1.-fract((p.z+.08+detail*.05)/3.35),5.)*smoothstep(.4,.82,streak);
    float soil=exp(-max(0.,p.z)*1.45)*(.29+.4*detail);
    col*=float3(.99,.995,1.)*(1.-g*.42)*(.78+y*.36+detail*.06-.15*streak*streak-.24*stain-soil);
    col*=1.-.05*hash(floor(uv/cell))*(1.-smoothstep(.013,.067,footprint));
    rough=.47+.17*tex.w;
   }else if(k==7){
    float u=an.x>an.y?p.y:p.x;
    float rib=grid(float2(u/.212,.5),.036);
    float running=fb(float2(u*2.5,p.z*.37));
    col=mix(col,float3(.48,.165,.129),.18)*(.58+.49*y+.23*running+.12*detail-.17*rib);
    norm=normalize(norm+(an.x>an.y?float3(0,1,0):float3(1,0,0))*.055*sin(29.64*u)*(1.-smoothstep(.035,.13,footprint)));
    rough=.48;
   }else if(k==18)col=pow(raw,float3(2.2))*.31;
   else if(k==23||k==24){
    float grime=albedo.sample(sRepeat,uv/5.3,2).g;
    col=mix(float3(.083,.082,.078),float3(.209,.207,.197),k==23?.72:.17)*clamp(y*y/(k==23?.155:.124),.25,2.1);
    if(k==23)col=mix(col,float3(.19,.187,.176),.36);
    col*=.52+.37*detail+.81*grime;
   }else{
    col*=.41+.88*y+.24*detail+.12*grain;
    if(k==29)col*=.26+.84*y*y+.35*detail+.28*grain+.28*fb(uv*11.);
    if(k==27){col*=.63+.68*n(uv*180.);rough=.24;}
    if(k==8)col*=1.-.19*grid(uv/1.46,.004);
    if(k==26)col=mix(col,float3(.33,.112,.084),.38);
   }
  }else if(k==13)col*=1.-.6*grid(uv/.6,.014);
  else if(k==14)col*=.59+.74*fb(uv*float2(6.,1.))+.09*grain;
  else if(k==16)return half4(1.45,1.4,1.28,1);
  else if(k==17)col*=.59+.31*detail+.14*sin(uv.x*28.);
  else if(k==22)col*=.94+.084*grain+.055*detail;
  else if(k==21)col*=float3(.92,.78,.66);
  else col*=.94+.10*detail+.05*grain;
 }
 float direct=saturate(dot(norm,sun));
 float3 q=lightSpace(p+geo*.031);
 float sh;
 if(foliageHit){
  sh=any(abs(q.xy)>.999)?1.:shadow.sample_compare(smp,q.xy*float2(.5,-.5)+.5,q.z-.00027);
  direct=.38+.59*abs(dot(norm,sun));
 }else sh=shadowMask(shadow,p+geo*.057,direct);
 if(all(abs(q.xy)<.997))sh*=moving.sample_compare(smp,q.xy*float2(.5,-.5)+.5,q.z-.000115);
 float skyVis=skylight(ao,p+geo*.109,geo,foliageHit);
 float shade=skyVis*.85+.15;
 if(foliageHit){shade=.29+.71*skyVis;sh=.085+.915*sh;}
 if(k==4||k==10||k==11||k==27||k==12){
  float3 ray=reflect(-v,norm);
  float fres=pow(1.-saturate(dot(norm,v)),4.);
  float pane=hash(floor(uv*float2(1.0,.295)+.1));
  if(k==4)ray.z+=(pane-.5)*.041;
  if(k==11){
   float rr=length(p.xy-float2(4.762,-26.43));
   float time=f.info.z*.043;
   float2 chop=float2(fb(uv*12.+time*.54),fb(uv*17.-time*.46))-.5;
   float wave=sin(rr*27.-time*7.+fb(uv*4.9+time*.38)*7.)*.31+chop.y*2.8;
   ray.xy+=float2(.036,.018)*wave+.24*chop;
   ray.z+=wave*.087;
  }
  float3 ref=localReflection(reflections,sk,p,normalize(ray),k==4?1.21:2.2);
  if(k==4){
   float drape=smoothstep(.61,.68,pane)*(.69+.25*sin(uv.x*46.)+.06*sin(uv.x*89.));
   ref=mix(float3(dot(ref,float3(.25,.63,.12))),ref,.52);
   col=mix(col,float3(.043,.057,.071),.61);
   col=col*(.25+pane*.25)+float3(.127,.124,.11)*drape;
   extra=ref*(.215+.38*fres)*float3(.82,.89,1.)+float3(.004,.006,.009);
   rough=.19;
  }else if(k==10){
   col*=1.+grid(uv*float2(6,4),.023)*1.52;extra=ref*(.058+.14*fres);rough=.28;
  }else if(k==11){
   float r0=length(p.xy-float2(4.762,-26.43));
   float froth=(1.-smoothstep(.016,.216,abs(r0-.39)))*smoothstep(.42,.84,fb(p.xy*53.+f.info.z*.17));
   extra=ref*(.19+.46*fres)+float3(.013,.031,.033)+froth*.43;rough=.18;
  }else if(k==27){extra=ref*.091*(.37+fres);}
  else{extra=ref*(.14+.36*fres)*col;rough=.26;}
 }
 float cloud=fb((p.xy-p.z*sun.xy/sun.z)*.017+float2(.000071*f.info.z,0.));
 float3 beam=float3(1.31,1.21,1.056)*(.62+.44*cloud)*direct*sh;
 float3 ambient=(float3(.47,.558,.682)*(.87+.23*geo.z))*shade+float3(.085,.081,.064)*(1.-geo.z)*(.6+.4*skyVis);
 if(foliageHit)ambient=float3(.51,.581,.61)*shade;
 if(p.x>-46&&p.x<21&&p.y<-1.1&&p.y>-3.58&&p.z<3.15)ambient+=float3(.34,.32,.28)*(.85+.15*cos(p.x*.628));
 float spec=pow(saturate(dot(normalize(v+sun),norm)),mix(235.,8.,rough*rough))*sh*(.008+.096*(1.-rough));
 float3 outColor=col*(beam+ambient)+spec+extra;
 float haze=1.-exp(-.00036*max(d-12.,0.)-.0000081*pow(max(0.,d-283.),2.));
 return half4(half3(mix(outColor,float3(.507,.611,.73),haze)),1.h);
}
kernel void finish(texture2d<float,access::read> raw [[texture(0)]],depth2d<float,access::read> depth [[texture(1)]],
 texture2d<float,access::write> out [[texture(2)]],texture2d<float> sk [[texture(3)]],constant Frame& f [[buffer(0)]],uint2 id [[thread_position_in_grid]]){
 uint2 wh=uint2(out.get_width(),out.get_height());if(any(id>=wh))return;
 float2 xy=(float2(id)+.5)/float2(wh)*2.-1.;float4x4 c=f.camera;
 float3 rgb=raw.read(id).rgb;float z=depth.read(id);
 if(z<=0.)rgb=skyMap(sk,normalize(c[0].xyz*xy.x-c[1].xyz*xy.y*.5625-c[2].xyz*c[3].w/18.),.5)*1.22;
 else{
  float d=.18/max(z,.0001);float base=d*36./c[3].w/float(wh.x);
  // Reproject the visible point into the previous camera, sampling a 137 degree shutter.
  float3 pos=c[3].xyz+d*((c[0].xyz*xy.x-c[1].xyz*xy.y*.5625)*18./c[3].w-c[2].xyz);
  float3 prev=pos-f.prior[3].xyz;float dz=max(.18,-dot(prev,f.prior[2].xyz));
  float2 priorUV=float2(dot(prev,f.prior[0].xyz),-dot(prev,f.prior[1].xyz)*1.7777778)*f.prior[3].w/(18.*dz);
  float2 motion=(priorUV-xy)*float2(wh)*.5;
  motion*=min(.38,10./max(1.,length(motion)));
  if(length(motion)>1.){
   float count=1.;
   for(int i=-4;i<=4;i++)if(i!=0){
    uint2 pt=uint2(clamp(int2(id)+int2(round(motion*float(i)*.115)),int2(0),int2(wh)-1));
    if(abs(depth.read(pt)-z)<.085*z){rgb+=raw.read(pt).rgb;count+=1.;}
   }
   rgb/=count;
  }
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
  rgb*=max(.35,1.-ao*.082);
 }
 float vig=1.-.056*dot(xy,xy);
 rgb*=vig*.946;
 rgb=mix(float3(dot(rgb,float3(.2126,.7152,.0722))),rgb,.929);
 rgb=max(rgb,0.);
 rgb=(rgb*(2.09*rgb+.12))/(rgb*(2.01*rgb+.69)+.193);
 rgb=pow(saturate(rgb),float3(.45455));
 rgb+=.005*(hash(float2(id))-.5);
 out.write(float4(rgb,1),id);
}

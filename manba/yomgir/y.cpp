// Rain Carves: SDF raymarcher
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <random>
using namespace std;
struct V{float x,y,z;V(float a=0):x(a),y(a),z(a){}V(float a,float b,float c):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,float s){return V(a.x*s,a.y*s,a.z*s);}static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline float len(V a){return sqrtf(dot(a,a));}static inline V norm(V a){return a*(1.f/(len(a)+1e-9f));}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;}static inline float mix(float a,float b,float t){return a+(b-a)*t;}static inline V mix(V a,V b,float t){return a+(b-a)*t;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float smin(float a,float b,float k){float h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
static inline float hsh(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777216.f;}
static float noi(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float u=p.x-x,v=p.y-y,w=p.z-z;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
 return mix(mix(mix(hsh(x,y,z),hsh(x+1,y,z),u),mix(hsh(x,y+1,z),hsh(x+1,y+1,z),u),v),mix(mix(hsh(x,y,z+1),hsh(x+1,y,z+1),u),mix(hsh(x,y+1,z+1),hsh(x+1,y+1,z+1),u),v),w);}
static float fbm(V p){return noi(p)*.5f+noi(p*2.03f)*.25f+noi(p*4.1f)*.125f+noi(p*8.3f)*.0625f;}
static inline float cone(V p,V a,V b,float r1,float r2){V ba=b-a;float l2=dot(ba,ba),rr=r1-r2,a2=l2-rr*rr,il=1/l2;V pa=p-a;float y=dot(pa,ba),z=y-l2;V q=pa*l2-ba*y;float x2=dot(q,q),y2=y*y*l2,z2=z*z*l2;float k=(rr>0?1:rr<0?-1:0)*rr*rr*x2;
 if((z>0?1:-1)*a2*z2>k)return sqrtf(x2+z2)*il-r2;if((y>0?1:-1)*a2*y2<k)return sqrtf(x2+y2)*il-r1;return (sqrtf(x2*a2*il)+y*rr)*il-r1;}
static inline float ell(V p,V c,V r){p=p-c;V a(p.x/r.x,p.y/r.y,p.z/r.z);V b(a.x/r.x,a.y/r.y,a.z/r.z);float k0=len(a),k1=len(b);return k0*(k0-1)/(k1+1e-6f);}

struct Pose{V hc,nb;float cp,sp,cy,sy,mo,bl,wag,br,ear;}P;
static void add(float&d,float&L,float e,float l,float k){float h=cl(.5f+.5f*(e-d)/k);L=mix(l,L,h);d=smin(d,e,k*1.6f);}
const float HS=1.24f;static V toH(V p){V v=(p-P.hc)*(1/HS);float x=v.x*P.cy+v.z*P.sy,z=-v.x*P.sy+v.z*P.cy;return V(x*P.cp+v.y*P.sp,-x*P.sp+v.y*P.cp,z);}
static V frH(V v){float x=v.x*P.cp-v.y*P.sp,y=v.x*P.sp+v.y*P.cp;return V(x*P.cy-v.z*P.sy,y,x*P.sy+v.z*P.cy);}
static const V EY(.112f,.040f,.066f);
static float headd0(V w,float&L){V p=toH(w);V q(p.x,p.y,fabsf(p.z));float bb=len(p-V(.08f,.03f,0))-.42f;if(bb>.24f){L=.03f;return bb;}
 float d=ell(p,V(-.01f,.015f,0),V(.150f,.118f,.118f));L=.030f;
 add(d,L,ell(q,V(-.045f,-.045f,.075f),V(.115f,.115f,.070f)),.060f,.05f);
 add(d,L,ell(q,V(.075f,.050f,.042f),V(.065f,.034f,.034f)),.012f,.03f);
 float m=cone(V(p.x,p.y,p.z*1.12f),V(.11f,-.008f,0),V(.315f,-.030f,0),.076f,.050f);add(d,L,m,.011f,.045f);
 float c=cosf(-P.mo),sn=sinf(-P.mo);V j=p-V(.045f,-.075f,0);j=V(j.x*c+j.y*sn,-j.x*sn+j.y*c,j.z*1.15f);
 float jw=cone(j,V(.03f,-.020f,0),V(.235f,-.020f,0),.056f,.036f);jw=max(jw,j.y-.006f);add(d,L,jw,.010f,.018f);if(P.mo>.06f&&p.x>.04f){float mi=max(fabsf(j.y-.003f)-.010f,max(fabsf(p.z)-.030f,p.x-.27f)),m2=max(max(p.y+.040f,.008f-j.y),max(fabsf(p.z)-.030f,p.x-.275f));L=mix(.0012f,L,ss(-.004f,.008f,min(mi,m2)));}
 {float ea=P.ear;V e=q-V(-.045f,.085f,.074f);e=V(e.x*cosf(ea)+e.y*sinf(ea),-e.x*sinf(ea)+e.y*cosf(ea),e.z-.20f*max(e.y,0.f));
  float tp=cl(e.y/.185f);float wd=.066f*(1-tp)*(1+.55f*tp)+.004f;V f(e.x/.40f,0,e.z);float er=sqrtf(f.x*f.x+f.z*f.z)-wd;er=max(er*.42f,max(e.y-.185f,-e.y-.03f)*.7f);
  float in=ell(e,V(.030f,.075f,0),V(.030f,.085f,.040f));er=max(er,-in);add(d,L,er,.012f,.018f);}
 float ed=len(q-EY)-.0215f;L=mix(.0f,L,ss(.004f,.035f,ed));d=max(d,-(len(q-EY)-.0235f));d=min(d,ed);
 float ns=ell(p,V(.352f,-.012f,0),V(.026f,.022f,.030f));L=mix(0.f,L,ss(.0f,.03f,ns));d=smin(d,ns,.012f);
 return d;}
static float headd(V w,float&L){float d=headd0(w,L)*HS;L*=HS;return d;}
static float wolfb(V p,float&L){
 V q(p.x,p.y,fabsf(p.z));L=.05f;
 float bx=max(max(fabsf(p.x+.17f)-1.02f,fabsf(p.y-1.0f)-1.08f),fabsf(p.z-.1f)-.66f);if(bx>.2f)return bx+.1f;
 float b=P.br;
 float d=cone(p,V(-.33f,.40f,0),V(.09f,.93f,0),.265f,.215f+b);L=.070f;
 add(d,L,ell(p,V(.13f,.86f,0),V(.20f+b,.30f,.185f+b)),.080f,.10f);
 add(d,L,cone(p,P.nb,mix(P.nb,P.hc,.78f),.200f,.138f),.105f,.12f);
 add(d,L,ell(q,V(-.22f,.32f,.17f),V(.265f,.275f,.115f)),.055f,.07f);
 add(d,L,cone(q,V(-.22f,.06f,.21f),V(.12f,.055f,.23f),.058f,.050f),.020f,.05f);
 float l=cone(q,V(.20f,.80f,.115f),V(.27f,.42f,.115f),.098f,.058f);l=smin(l,cone(q,V(.27f,.42f,.115f),V(.285f,.10f,.118f),.054f,.044f),.05f);l=smin(l,ell(q,V(.335f,.05f,.118f),V(.105f,.052f,.068f)),.05f);
 add(d,L,l,.024f,.05f);
 float wg=P.wag;V t1(-.50f,.17f,.0f),t2(-.80f,.15f,.09f),t3(-.985f+.03f*fabsf(wg),.27f+.02f*wg,.16f+.09f*wg),t4(-1.02f+.07f*fabsf(wg),.52f,.19f+.20f*wg);
 float t=cone(p,t1,t2,.050f,.078f);t=smin(t,cone(p,t2,t3,.078f,.072f),.07f);t=smin(t,cone(p,t3,t4,.072f,.012f),.07f);
add(d,L,t,.100f,.07f);
 float hl;float h=headd(p,hl);float k=.055f;{float w=cl(.5f+.5f*(h-d)/k);L=mix(hl,L,w);d=smin(d,h,k);}
 return d;}
static float wolf(V p){float L;float d=wolfb(p,L);return (d-L)*.72f;}
static V flow(V p){V f(-.42f,-.88f,0);V h=toH(p);float wh=1-ss(.12f,.33f,len(h-V(.08f,0,0)));V hf=frH(norm(V(-1.f,h.y*2.2f+.05f,h.z*3.5f)));if(h.y>.10f)hf=mix(hf,frH(V(-.2f,1,0)),ss(.10f,.14f,h.y));f=mix(f,hf,wh);
 float wt=ss(-.44f,-.58f,p.x)*(1-ss(.55f,.75f,p.y+p.x+.5f));V tf=mix(V(-.95f,-.05f,.25f),V(-.22f,.95f,.15f),ss(-.82f,-.98f,p.x+.15f*(.3f-p.y)));f=mix(f,tf,wt);
 float wl=ss(.12f,.2f,p.x)*(1-ss(.55f,.75f,p.y));f=mix(f,V(0,-1,0),wl);return norm(f);}
// ---- stone
const int NC=64;V S[NC];float Tcut[NC];int drop_of[NC];
struct St{int np,nr;V P[NC],R[NC];float grow;} ;
const float T=12.f;const int F=360;const float BEAT=2/3.f,TL=11*BEAT,TR=16.35f*BEAT;
static const V BC(-.10f,1.09f,0),BH(1.0f,1.09f,.56f);
static float blockd(V p){V q=p-BC;float n=(noi(p*2.2f)-.5f)*.16f;V a(fabsf(q.x)-BH.x+.12f+.12f*ss(.6f,2.2f,p.y),fabsf(q.y)-BH.y+.1f,fabsf(q.z)-BH.z+.1f);
 V b(max(a.x,0.f),max(a.y,0.f),max(a.z,0.f));return len(b)+min(max(a.x,max(a.y,a.z)),0.f)-.09f+n;}
static float stone(V p,const St&s,float*crack=0){float b=blockd(p);if(!s.np)return 9;if(b>.3f&&!crack)return b*.8f;
 float a1=1e9,a2=1e9,r=1e9;int ia=0,ib=0,ir=0;for(int i=0;i<s.np;i++){V q=p-s.P[i];float d=dot(q,q);if(d<a1){a2=a1;ib=ia;a1=d;ia=i;}else if(d<a2){a2=d;ib=i;}}
 for(int i=0;i<s.nr;i++){V q=p-s.R[i];float d=dot(q,q);if(d<r){r=d;ir=i;}}
 float d=b;if(s.nr){float c=(a1-r)/(2*len(s.P[ia]-s.R[ir])+1e-5f)+(noi(p*7)-.5f)*.045f;d=max(d,c);}
 if(crack)*crack=s.np>1?(a2-a1)/(2*len(s.P[ia]-s.P[ib])+1e-5f):1;
 return d*.8f;}
static inline float mapd(V p,const St&s){return min(wolf(p),stone(p,s));}
static bool box(V o,V d,V c,V h,float&t0,float&t1){t0=0;t1=1e9;float O[3]={o.x-c.x,o.y-c.y,o.z-c.z},D[3]={d.x,d.y,d.z},H[3]={h.x,h.y,h.z};for(int i=0;i<3;i++){float iv=1/(fabsf(D[i])<1e-7f?1e-7f:D[i]);float a=(-H[i]-O[i])*iv,b=(H[i]-O[i])*iv;if(a>b)swap(a,b);t0=max(t0,a);t1=min(t1,b);}return t0<t1;}
static float march(V o,V d,const St&s,float mt,int n=110){float a,b;if(!box(o,d,V(-.1f,1.1f,.05f),V(1.2f,1.2f,.80f),a,b))return -1;float t=a;b=min(b,mt);for(int i=0;i<n&&t<b;i++){float h=mapd(o+d*t,s);if(h<.0009f*(1+t*.3f))return t;t+=h;}return -1;}
static float shadow(V o,V d,const St&s){float a,b;if(!box(o,d,V(-.1f,1.1f,.05f),V(1.2f,1.2f,.80f),a,b))return 1;float t=max(a,.02f),r=1;for(int i=0;i<34&&t<b;i++){float h=mapd(o+d*t,s);r=min(r,9*h/t);if(h<.002f)return 0;t+=cl(h,.02f,.2f);}return cl(r);}
struct Drop{float t;V p;V col;float str;};vector<Drop> D;
struct Chip{V p,v,ax;float sz,t0,w;V h;};vector<Chip> C;
struct Lt{V p,c;};
static V hue(float h){h-=floorf(h);return V(cl(fabsf(h*6-3)-1),cl(2-fabsf(h*6-2)),cl(2-fabsf(h*6-4)));}
static V rot(V p,V k,float a){float c=cosf(a),s=sinf(a);return p*c+cross(k,p)*s+k*(dot(k,p)*(1-c));}
struct Fr{float t,flash;St s;vector<Lt> L;struct B{V c,ax,h;float a,sz;};vector<B> b;float eye;};
static float chips(V o,V d,const Fr&f,float mt,V&n){float best=-1;for(auto&b:f.b){V oc=o-b.c;float B=dot(oc,d),Cc=dot(oc,oc)-b.sz*b.sz*3;if(B*B-Cc<0)continue;V lo=rot(oc,b.ax,-b.a),ld=rot(d,b.ax,-b.a);static const V Q[6]={norm(V(1,.2f,.1f)),norm(V(-.15f,1,.25f)),norm(V(.1f,-.2f,1)),norm(V(1,1,.6f)),norm(V(-1,.7f,.9f)),norm(V(.6f,-1,.8f))};float a=0,e=1e9;int ii=-1;float sg=1;for(int i=0;i<6;i++){float hh=i==0?b.h.x:i==1?b.h.y:i==2?b.h.z:b.sz*(.62f+.09f*i);float D=dot(ld,Q[i]),O=dot(lo,Q[i]);float iv=1/(fabsf(D)<1e-7f?1e-7f:D);float x=(-hh-O)*iv,y=(hh-O)*iv;float s=-1;if(x>y){swap(x,y);s=1;}if(x>a){a=x;ii=i;sg=s;}e=min(e,y);}if(a<e&&ii>=0&&a<mt){mt=a;best=a;n=rot(Q[ii]*sg,b.ax,b.a);}}return best;}
static const V KD=norm(V(.75f,.85f,.55f)),RD=norm(V(-.7f,.55f,-.75f));
static float DAY=0;static const V SN=norm(V(-.60f,.17f,-.80f));
static V sky(V d,float fl){float y=max(d.y,0.f);float g=expf(-y*4.2f);V c=mix(V(.0035f,.006f,.013f),V(.018f,.036f,.062f),g);float cd=fbm(V(d.x*3.2f+7,d.y*7.5f,d.z*3.2f+3));c=c*(.55f+1.1f*cd);
 if(DAY>0){float k=cl(dot(d,SN));V a=mix(V(.07f,.30f,.85f),V(1.15f,.62f,.34f),expf(-y*5.6f));a=mix(a,V(1.0f,.62f,.42f),ss(.44f,.62f,cd)*.75f*expf(-y*.8f));a=a*.34f+V(1.f,.50f,.18f)*(powf(k,18)*.30f)+V(1.f,.72f,.38f)*(powf(k,260)*1.0f)+V(4,3.2f,2.f)*ss(.9990f,.9994f,k);c=mix(c,a,DAY);}
 c=c+V(.30f,.40f,.62f)*(fl*(.10f+.75f*g*cd));
 float az=atan2f(d.x,-d.z);for(int i=0;i<2;i++){float h=(i?.018f:.045f)+(i?.030f:.075f)*fbm(V(az*(i?7:4.f)+i*9,1,2));if(i)h+=.007f*noi(V(az*90,3,1))*noi(V(az*23,5,1));if(d.y<h){V n=i?V(.004f,.010f,.010f):V(.008f,.015f,.024f);V dd=i?V(.030f,.075f,.028f):V(.10f,.13f,.21f);c=mix(n+V(.05f,.07f,.1f)*fl,dd+V(.30f,.16f,.06f)*powf(cl(dot(norm(V(d.x,0,d.z)),norm(V(SN.x,0,SN.z)))),10),DAY);}}
 return c;}
static V shade(V p,V n,V v,V alb,float rough,float sp,const Fr&f,bool full){
 float ao=1;if(full){float o=0,k=1;for(int i=1;i<=4;i++){float h=.045f*i*i*.6f+.01f;o+=(h-mapd(p+n*h,f.s))*k;k*=.6f;}ao=cl(1-1.7f*o);}
 ao*=mix(.45f,1.f,ss(0,.5f,p.y));
 float sh=full?shadow(p+n*.012f,KD,f.s):1;
 V c=alb*V(.030f,.046f,.078f)*(ao*(.7f+.5f*n.y));
 auto L=[&](V l,V col,float s){float nl=cl(dot(n,l));V h=norm(l-v);float q=powf(cl(dot(n,h)),rough);return (alb*nl+V(sp*q))*col*s;};
 c=c+L(KD,V(.95f,1.02f,1.18f)*.62f,sh*(.4f+.6f*ao));
 float rs=1;c=c+L(RD,V(.35f,.75f,1.25f)*1.25f,rs*ao);
 c=c+L(norm(V(-.35f,1.0f,.75f)),V(1.5f,1.7f,2.1f)*2.0f,f.flash*(.35f+.65f*ao));
 if(DAY>0){c=c+L(SN,V(1.9f,1.0f,.42f)*.95f,DAY*ao);c=c+L(KD,V(1.25f,1.02f,.80f)*.50f,DAY*sh*(.4f+.6f*ao));c=c+alb*V(.20f,.22f,.24f)*(DAY*ao*(.7f+.3f*n.y));}
 for(auto&l:f.L){V d=l.p-p;float r2=dot(d,d);c=c+L(d*(1/sqrtf(r2+1e-6f)),l.c,ao/(.06f+r2*2.6f));}
 return c;}
static V stoneS(V p,V d,const Fr&f){float e=.0018f;V n=norm(V(stone(p+V(e,0,0),f.s)-stone(p-V(e,0,0),f.s),stone(p+V(0,e,0),f.s)-stone(p-V(0,e,0),f.s),stone(p+V(0,0,e),f.s)-stone(p-V(0,0,e),f.s)));
 float cr=1;stone(p,f.s,&cr);float n1=fbm(p*5),n2=noi(p*38);V b((noi(p*22+V(9,0,0))-.5f),(noi(p*22+V(0,9,0))-.5f),(noi(p*22+V(0,0,9))-.5f));n=norm(n+b*.42f);
 V alb=mix(V(.10f,.098f,.105f),V(.27f,.25f,.24f),n1*1.1f)*(.75f+.5f*n2);alb=mix(alb,V(.05f,.10f,.03f),ss(.46f,.60f,fbm(p*2.6f+V(3,1,7)))*ss(.2f,.9f,n.y+.35f)*.8f);alb=alb*mix(.35f,1.f,ss(.0f,.018f,cr));
 V c=shade(p,n,d,alb,26,.22f,f,true);float gl=ss(0,TL,f.t)*(f.t<TL?1:0);c=c+V(1.6f,.75f,.18f)*(gl*gl*1.3f*(1-ss(.004f,.026f,cr))*(.6f+.4f*sinf(f.t*9.42f)));return c;}
static V coat(V p,V n,float h){V H=toH(p);float hd=1-ss(.13f,.33f,len(H-V(.06f,0,0)));
 V gray(.30f,.275f,.25f),dark(.055f,.050f,.050f),cream(.74f,.66f,.54f),tan(.44f,.33f,.22f);
 float nn=noi(p*9)*.5f+noi(p*31)*.5f;float sad=ss(.05f,.75f,dot(n,norm(V(-.75f,.62f,0)))+(nn-.5f)*.5f)*ss(.25f,.5f,p.y);float un=ss(.25f,.85f,dot(n,norm(V(.92f,-.25f,0)))+(nn-.5f)*.35f);
 V c=mix(gray,dark,sad*.85f);c=mix(c,cream,un*.85f);float leg=ss(.70f,.45f,p.y)*ss(.12f,.18f,p.x);c=mix(c,mix(tan,cream,.45f),leg*.9f);c=mix(c,cream,.5f*ss(.30f,.08f,p.y)*ss(-.5f,-.35f,p.x));
 {float tw=ss(-.50f,-.64f,p.x)*(1-ss(.62f,.78f,p.y+p.x+.75f));V tc=mix(mix(gray,tan,.35f),dark,ss(.1f,.8f,dot(n,norm(V(-.5f,.6f,-.4f)))+(nn-.5f)*.6f)*.7f);tc=mix(tc,cream,.45f*ss(.2f,.8f,n.z-n.y*.6f));tc=mix(tc,dark,ss(.42f,.52f,p.y+(nn-.5f)*.08f)*ss(-.8f,-.9f,p.x));c=mix(c,tc,tw);}
 if(hd>0){float az=fabsf(H.z);V k=mix(gray,tan,.45f);k=mix(k,dark,ss(.03f,.11f,H.y)*(1-ss(.02f,.09f,az))*.55f);float w=ss(.01f,-.045f,H.y+(nn-.5f)*.03f);k=mix(k,V(.80f,.74f,.65f),w*.92f);k=mix(k,tan*.75f,ss(.12f,.18f,H.x)*ss(-.02f,.02f,H.y)*.8f);
  float ed=len(V(H.x,H.y,az)-EY);k=mix(k,V(.80f,.74f,.65f),(1-ss(.0f,.022f,len(V(H.x-.10f,H.y-.082f,az-.052f))-.012f))*.8f);k=mix(dark*.5f,k,ss(.024f,.034f,ed));
  {V er=mix(tan,dark,ss(.17f,.25f,H.y)*.85f);er=mix(er,V(.60f,.50f,.43f),.7f*ss(-.040f,-.015f,H.x)*ss(.030f,.045f,az));k=mix(k,er,ss(.115f,.15f,H.y));}c=mix(c,k,hd);}
 return c*mix(.55f,1.12f,h)*(.72f+.56f*nn);}
static V skinS(V p,V d,V n,const Fr&f){V H=toH(p);V q(H.x,H.y,fabsf(H.z));float ed=len(q-EY);
 if(ed<.0275f&&ed>.015f){V o=norm(q-EY),g=norm(V(.80f,.06f,.60f));float a=acosf(cl(dot(o,g),-1,1));float lid=ss(.95f-1.9f*P.bl,.80f-1.9f*P.bl,o.y+.10f);V c=a<.30f?V(.004f):a<.80f?mix(V(.95f,.52f,.07f),V(.35f,.15f,.02f),ss(.45f,.8f,a)):V(.02f,.015f,.012f);if(o.y>.72f-1.75f*P.bl)return shade(p,n,d,V(.075f,.062f,.052f),20,.05f,f,false);
  V r=d-n*(2*dot(d,n));float hl=powf(cl(dot(r,KD)),220)*3.5f+powf(cl(dot(r,norm(V(.2f,.8f,.7f)))),60)*.35f;return c*(.28f+.95f*DAY+1.2f*f.flash)+V(hl);}
 if(len(H-V(.352f,-.012f,0))<.036f)return shade(p,n,d,V(.014f,.013f,.014f),45,.55f,f,false);
 {float c=cosf(-P.mo),sn=sinf(-P.mo);V j=H-V(.045f,-.075f,0);j=V(j.x*c+j.y*sn,-j.x*sn+j.y*c,j.z);if(P.mo>.06f&&H.x>.03f&&H.x<.285f&&((fabsf(j.y-.004f)<.016f&&fabsf(j.z)<.034f)||(H.y<-.032f&&j.y>.004f&&fabsf(H.z)<.036f)))return shade(p,n,d,fabsf(j.z)<.022f&&j.y<.03f?V(.55f,.13f,.14f):V(.10f,.022f,.025f),40,.35f,f,false);}
 return shade(p,n,d,coat(p,n,0)*.35f,16,.05f,f,false);}
static V wn(V p){float L,e=.004f;auto g=[&](V q){return wolfb(q,L);};return norm(V(g(p+V(e,0,0))-g(p-V(e,0,0)),g(p+V(0,e,0))-g(p-V(0,e,0)),g(p+V(0,0,e))-g(p-V(0,0,e))));}
// fur: returns true when opaque
static bool fur(V o,V d,float&t,const Fr&f,V&C,float&Tr,float lim){
 V p=o+d*t;float L;wolfb(p,L);V n=wn(p),fl=flow(p);float sh=shadow(p+n*.05f,KD,f.s);float ao;{float oo=0,k=1;for(int i=1;i<=3;i++){float h=.07f*i*i;oo+=(h-min(wolf(p+n*(h+.02f)),stone(p+n*(h+.02f),f.s)))*k;k*=.5f;}ao=cl(1-1.2f*oo);}ao*=mix(.45f,1.f,ss(0,.45f,p.y));
 float ndv=max(-dot(n,d),.22f);float ds=max(L,.006f)*1.25f/(20*ndv);ds=min(ds,L*.16f+.0006f);V tg=norm(fl+n*.45f);
 auto hl=[&](V l){float a=dot(tg,l);return sqrtf(max(0.f,1-a*a))*cl((dot(n,l)+.35f)/1.35f);};auto sp=[&](V l){V h=norm(l-d);float a=dot(tg,h);return powf(max(0.f,1-a*a),40.f)*cl(dot(n,l)+.2f);};
 V amb=(V(.040f,.058f,.092f)+V(.12f,.13f,.15f)*DAY)*(ao*(.75f+.4f*n.y));V k1=V(.62f,.66f,.76f)+V(.42f,.30f,.18f)*DAY,rm=mix(V(.45f,.9f,1.4f),V(2.3f,1.15f,.42f),DAY);
 V di=amb+k1*(hl(KD)*sh*(.4f+.6f*ao))+V(3.0f,3.4f,4.2f)*(f.flash*hl(norm(V(-.35f,1,.75f)))*(.35f+.65f*ao))+rm*(hl(DAY>.5f?SN:RD)*ao*.9f);float spc=(sp(KD)*sh*.10f*(1+DAY)+sp(DAY>.5f?SN:RD)*.16f)*ao;
 for(auto&l:f.L){V q=l.p-p;float r2=dot(q,q);di=di+l.c*(hl(norm(q))/(.06f+r2*2.6f));}
 float rim=powf(1-cl(-dot(n,d)),3.f);di=di+rm*(rim*.30f*ao);
 for(int i=0;i<64;i++){if(t>lim)return false;p=o+d*t;float l;float w=wolfb(p,l);if(w<=.0012f||(l<.004f&&w<.003f)){C=C+skinS(p,d,n,f)*Tr;Tr=0;return true;}
  float cl0=noi(p*17);float h=w/(l*(.62f+.55f*cl0)+1e-4f);if(w>l*1.02f&&i>2){t+=max((w-l)*.7f,.002f);return false;}
  if(h<1){V q=p-fl*(h*l*.75f);float s=0;for(int j=-5;j<=5;j++)s+=noi((q+fl*(j*.0037f))*185.f);s=cl((s*.090909f-.5f)*3.5f+.5f);float de=ss(h-.16f,h+.10f,s*1.05f);
   if(de>.01f){float a=1-expf(-de*ds/l*26);V c=coat(p,n,h);V col=c*di*(.30f+.75f*h)*(.70f+.55f*s)+V(spc*h*s);C=C+col*(Tr*a);Tr*=1-a;if(Tr<.03f){Tr=0;return true;}}}
  t+=ds;}
 return false;}
static V trace(V o,V d,const Fr&f,float&dep){
 float tg=d.y<0?-o.y/d.y:1e9;V cn;float tc=chips(o,d,f,1e9,cn);V C(0);float Tr=1;float a,b;dep=1e9;float lim=min(tg,tc>0?tc:1e9f);
 if(box(o,d,V(-.1f,1.1f,.05f),V(1.2f,1.2f,.80f),a,b)){float t=a;b=min(b,lim);bool first=true;for(int i=0;i<190&&t<b;i++){V p=o+d*t;float s=stone(p,f.s),w=wolf(p),e=.0009f*(1+t*.3f);if(s<e){if(first||Tr>.4f)dep=t;return C+stoneS(p,d,f)*Tr;}if(w<e){float t0=t;float old=Tr;bool op=fur(o,d,t,f,C,Tr,b);if(old-Tr>.35f&&first){dep=t0;first=false;}if(op)return C;t=max(t,t0+.004f);continue;}t+=min(s,w);}}
 V bg;float bd;if(tc>0&&tc<tg){V p=o+d*tc;bd=tc;float nn=noi(p*30);V al=V(.19f,.18f,.18f)*(.6f+.7f*nn);bg=shade(p,cn,d,al,24,.2f,f,false);}
 else if(tg<60){bd=tg;V p=o+d*tg;float n1=fbm(V(p.x*1.4f,0,p.z*1.4f)),n2=noi(p*24);V alb=mix(V(.020f,.050f,.012f),V(.055f,.11f,.025f),n1*1.2f)*(.4f+.8f*n2)*mix(.35f,1.f,ss(5,14,tg));float sh=tg<12?shadow(p+V(0,.01f,0),KD,f.s):1;
  bg=alb*(V(.12f,.17f,.24f)+V(.7f,.8f,.95f)*(.5f*sh)+V(1.5f,1.7f,2.f)*(f.flash*.8f)+(V(.8f,.65f,.42f)*sh+V(.25f,.25f,.22f))*DAY);for(auto&l:f.L){V q=l.p-p;float r2=dot(q,q);bg=bg+alb*l.c*(2/(.06f+r2*2.6f));}
  float fog=1-expf(-max(tg-9.f,0.f)*.045f);bg=mix(bg,sky(norm(V(d.x,.012f,d.z)),f.flash),fog*.85f);}
 else{bd=1e9;bg=sky(d,f.flash);}
 if(dep>1e8)dep=bd;return C+bg*Tr;}
// ---- grass and flowers: rasterised
struct Bl{float x,z,h,w,yaw,b,ph,hu;int k;float sh;};vector<Bl> G;struct Fl{float x,z,h,r,ph;V c;};vector<Fl> FL;
static void sozla(){
 mt19937 g(11);auto U=[&](){return g()/4294967296.f;};
 // cells: blue-noise in the block
 for(int i=0;i<NC;i++){float bd=-1;V bp;for(int k=0;k<60;k++){V p(BC.x+(U()*2-1)*BH.x,BC.y+(U()*2-1)*BH.y,(U()*2-1)*BH.z);float m=1e9;for(int j=0;j<i;j++)m=min(m,len(p-S[j]));if(m>bd){bd=m;bp=p;}}S[i]=bp;}
 vector<float> dt;for(int i=0;i<16;i++)dt.push_back(.10f+i*BEAT/2);for(int i=0;i<11;i++)dt.push_back(.10f+8*BEAT+i*BEAT/4);
 // order: far from the head first
 vector<int> o(NC);for(int i=0;i<NC;i++)o[i]=i;auto key=[&](int i){V h(.33f,1.62f,.1f);return len(S[i]-h);};vector<float> K(NC);for(int i=0;i<NC;i++)K[i]=key(i)+U()*.55f;sort(o.begin(),o.end(),[&](int a,int b){return K[a]>K[b];});
 int nk=NC-15,nd=dt.size();float ph[27]={.52f,.55f,.60f,.57f,.55f,.60f,.68f,.65f,.48f,.52f,.55f,.60f,.50f,.54f,.57f,.65f,.52f,.55f,.60f,.68f,.72f,.76f,.72f,.68f,.60f,.65f,.68f};
 for(int q=0;q<NC;q++){int i=o[q];if(q<nk){int k=min(nd-1,q*nd/nk);Tcut[i]=dt[k];}else Tcut[i]=TL+.03f;}
 for(int k=0;k<nd;k++){V c(0);int n=0;for(int i=0;i<NC;i++)if(Tcut[i]==dt[k]){if(!n||S[i].z>c.z)c=S[i];n++;}V p=c;p.z=max(p.z,.1f);for(int j=0;j<60&&blockd(p)>-.05f;j++)p=mix(p,V(BC.x,p.y>1.9f?1.8f:p.y,.1f),.06f);for(int j=0;j<80&&blockd(p)<0;j++)p.z+=.015f;p=mix(p,c,.5f);D.push_back({dt[k],p,hue(ph[k])*.85f+V(.15f),1});}
 for(int i=0;i<NC;i++){bool L=Tcut[i]>TL;int m=L?8:5;for(int k=0;k<m;k++){Chip c;c.p=S[i]+V(U()-.5f,U()-.5f,U()-.5f)*.34f;c.t0=Tcut[i];V out=norm(V(S[i].x-BC.x,.25f,S[i].z*1.6f+.25f));float sp=(L?2.6f:1.3f)*(.5f+U());c.v=out*sp+V((U()-.5f)*1.2f,.6f+U()*1.7f,(U()-.5f)*1.0f);c.ax=norm(V(U()-.5f,U()-.5f,U()-.5f));c.sz=(k<1?.108f:.040f)*(.6f+U()*.8f);c.h=V(c.sz*(.6f+U()*.6f),c.sz*(.5f+U()*.5f),c.sz*(.6f+U()*.6f));c.w=(U()-.5f)*22;C.push_back(c);}}

 {mt19937 q(77);auto u=[&](){return q()/4294967296.f;};V cam(sinf(.45f)*5.4f,0,cosf(.45f)*5.4f);
  for(int i=0;i<330000;i++){float d=2.1f+powf(u(),1.7f)*24;float a=.45f+3.14159f+(u()-.5f)*.92f;Bl b;b.x=cam.x+sinf(a)*d;b.z=cam.z+cosf(a)*d;if(u()>min(1.f,1.25f*d/ (d<8?8.f:d)) )continue;float r=sqrtf((b.x+.05f)*(b.x+.05f)+b.z*b.z);float n=noi(V(b.x*1.1f,0,b.z*1.1f));b.h=(.10f+.15f*n+.07f*u())*mix(.62f,1.f,ss(.7f,1.5f,r))*(1+max(d-8,0.f)*.03f);b.w=(.0065f+.005f*u())*(1+max(d-6,0.f)*.16f);b.yaw=u()*6.283f;b.b=.25f+u()*.7f;b.ph=u()*6.283f;b.hu=u();b.k=2+int(u()*3);G.push_back(b);}
  G.shrink_to_fit();
  V pc[7]={V(.90f,.02f,.06f),V(1.f,.30f,.01f),V(.32f,.04f,.80f),V(1.f,.08f,.32f),V(.85f,.82f,.76f),V(.04f,.13f,.95f),V(1.f,.62f,.01f)};
  for(int i=0;i<1700;i++){float d=2.4f+powf(u(),1.4f)*13;float a=.45f+3.14159f+(u()-.5f)*.9f;Fl f;f.x=cam.x+sinf(a)*d;f.z=cam.z+cosf(a)*d;float r=sqrtf(f.x*f.x+f.z*f.z);if(r<.62f)continue;f.h=.17f+.16f*u();if(r<1.2f)f.h*=.75f;f.r=.021f+.020f*u();f.ph=u()*6.283f;f.c=pc[int(u()*6.99f)];FL.push_back(f);}}
}
static vector<unsigned char> im;
extern "C" __attribute__((visibility("default"),used)) unsigned char* kadr(int W,int H,int fi,int AA){static bool rd=false;if(!rd){rd=true;sozla();}
 const int SS=2;int GW=W*SS,GH=H*SS;static vector<float> gz,gc,acc;gz.resize(GW*GH);gc.resize(GW*GH*3);acc.resize(W*H*3);
 {Fr f;float t=fi/30.f;f.t=t;f.flash=0;
  auto fl=[&](float a){float x=t-a;return x<0?0.f:expf(-x*7.5f);};f.flash=cl(fl(TL)+.75f*fl(TL+.17f)*(t>TL+.17f)+.5f*fl(TL+.42f)*(t>TL+.42f),0,1.3f);
  f.eye=ss(TL+.25f,TL+1.2f,t)*(1-ss(TR-.05f,TR+.75f,t));DAY=f.eye;
  {float u=t-TL;float up=ss(1.25f,1.95f,u)*(1-ss(TR-TL-.35f,TR-TL+.25f,t-TL));if(u<0)up=0;float pit=mix(.02f,.93f,up),yaw=mix(.80f,.14f,up);if(u>0&&u<1.1f){yaw+=.16f*sinf(u*24)*expf(-u*4.5f);}pit+=.012f*sinf(u*31)*up;
   P.nb=V(.09f,1.05f,0);float na=mix(.98f,1.24f,up);P.hc=P.nb+V(cosf(na)*.43f,sinf(na)*.43f,.05f*(1-up));P.cp=cosf(pit);P.sp=sinf(pit);P.cy=cosf(yaw);P.sy=sinf(yaw);P.mo=.03f+.34f*ss(.35f,1.f,up);P.bl=max(expf(-powf((u-.72f)/.055f,2.f)),up*.55f);
   P.wag=u>0?sinf(u*7.5f)*ss(.2f,.7f,u)*(1-ss(TR-TL-.3f,TR-TL,u)):0;P.br=.012f*sinf(u*5.2f)*(u>0);P.ear=mix(-.05f,.75f,up)+.10f*sinf(u*13)*expf(-powf((u-1.0f)/.15f,2.f));}
  f.s.np=f.s.nr=0;for(int i=0;i<NC;i++){float back=TR+ (S[i].y/2.2f)*.62f+hsh(i,3,3)*.10f;bool gone=t>=Tcut[i]&&t<back;if(gone)f.s.R[f.s.nr++]=S[i];else f.s.P[f.s.np++]=S[i];}
  for(auto&d:D){float x=t-d.t;if(x>=0&&x<.6f)f.L.push_back({d.p+V(0,.05f,.12f),d.col*(1.5f*expf(-x*9))});}
  if(t>TL-.0f&&t<TR+.6f){}
  for(auto&c:C){float x=t-c.t0;float back=TR+(c.p.y/2.2f)*.62f;if(t<c.t0||t>back)continue;float gT=0;V p=c.p+c.v*x;p.y-=4.4f*x*x;float a=c.w*x;float fy=c.sz*.45f;
   // landing time
   float vy=c.v.y,hh=c.p.y-fy;float tl=(vy+sqrtf(max(vy*vy+4*4.4f*hh,0.f)))/(2*4.4f);if(x>tl){V l=c.p+c.v*tl;l.y=fy;float sl=1-expf(-(x-tl)*6);p=l+V(c.v.x,0,c.v.z)*(.10f*sl);a=c.w*tl+c.w*.06f*sl;}
   if(t>TR){float u=ss(0,1,(t-TR)/max(back-TR,.05f));p=mix(p,c.p,u);p.y+=sinf(u*3.14159f)*.25f;}
   f.b.push_back({p,c.ax,c.h,a,c.sz});}
  float an=.45f+.13f*sinf(6.28318f*t/T);float di=5.35f-.75f*f.eye;float sk=f.flash*.012f;V ta(-.06f+.02f*f.eye+sk*sinf(t*90),1.08f-.05f*f.eye+sk*cosf(t*77),.05f),ro=ta+V(sinf(an)*di,.40f,cosf(an)*di);
  V ww=norm(ta-ro),uu=norm(cross(ww,V(0,1,0))),vv=cross(uu,ww);float foc=2.05f;
  static vector<float> dep;dep.resize(W*H);
  auto shoot=[&](float X,float Y,float&q){float px=(2*X-W)/H,py=(H-2*Y)/H;V k=trace(ro,norm(uu*px+vv*py+ww*foc),f,q);return V(min(k.x,4.f),min(k.y,4.f),min(k.z,4.f));};
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float q;V c=shoot(x+.5f,y+.5f,q);dep[y*W+x]=q;float*o=&acc[(y*W+x)*3];o[0]=c.x;o[1]=c.y;o[2]=c.z;}
  if(AA>1){static vector<float> A0;A0=acc;
#pragma omp parallel for schedule(dynamic,4)
  for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;float dd=0,cc=0;for(int k:{-1,1,-W,W}){dd=max(dd,fabsf(dep[i]-dep[i+k])/min(dep[i],dep[i+k]));cc=max(cc,fabsf(sqrtf(A0[i*3+1])-sqrtf(A0[(i+k)*3+1])));}if(dd>.02f||cc>.09f){V c(A0[i*3],A0[i*3+1],A0[i*3+2]);static const float J[3][2]={{.17f,.30f},{.80f,.17f},{.62f,.83f}};for(auto&j:J){float q;c=c+shoot(x+j[0],y+j[1],q);}acc[i*3]=c.x/4;acc[i*3+1]=c.y/4;acc[i*3+2]=c.z/4;}}}
  auto proj=[&](V p,float&sx,float&sy,float&z){V q=p-ro;z=dot(q,ww);sx=(dot(q,uu)/z*foc*H+W)/2;sy=(H-dot(q,vv)/z*foc*H)/2;};
  auto blob=[&](float x0,float y0,float x1,float y1,float r,V c,float z){int X0=max(0.f,min(x0,x1)-r*3),X1=min(W-1.f,max(x0,x1)+r*3),Y0=max(0.f,min(y0,y1)-r*3),Y1=min(H-1.f,max(y0,y1)+r*3);float dx=x1-x0,dy=y1-y0,l=dx*dx+dy*dy+1e-6f;for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){if(dep[y*W+x]<z-.05f)continue;float u=cl(((x-x0)*dx+(y-y0)*dy)/l);float ax=x-x0-u*dx,ay=y-y0-u*dy;float q=expf(-(ax*ax+ay*ay)/(r*r))*(l<2?1:(.15f+.85f*u));float*o=&acc[(y*W+x)*3];o[0]+=c.x*q;o[1]+=c.y*q;o[2]+=c.z*q;}};
  float u=H/1280.f;
  { // grass pass
   fill(gz.begin(),gz.end(),1e9f);
   struct Q{float x[4],y[4],z;V a,b;};static vector<Q> qs;qs.clear();float ws=6.28318f/T;
   static vector<Q> tmp[2];if(tmp[0].capacity()<1000){tmp[0].reserve(420000);tmp[1].reserve(420000);}tmp[0].clear();tmp[1].clear();
#pragma omp parallel for num_threads(2) schedule(static,1)
   for(int th=0;th<2;th++){auto&o=tmp[th];for(size_t i=th;i<G.size();i+=2){Bl&b=G[i];float dx=b.x-ro.x,dz=b.z-ro.z;float dist=sqrtf(dx*dx+dz*dz);if(dist<1.2f)continue;V base(b.x,-.01f,b.z);float sx,sy,z;{V q=base-ro;z=dot(q,ww);if(z<.8f)continue;sx=(dot(q,uu)/z*foc*H+W)/2;if(sx<-60*u*3||sx>W+60*u*3)continue;}
     float sh=dist<10?shadow(base+V(0,.10f,0),KD,f.s):1;float wn=.10f*sinf(ws*5*t+b.x*1.7f+b.z*1.1f)+.05f*sinf(ws*13*t+b.ph)+.05f;wn*=1+.8f*f.flash;V ld(cosf(b.yaw)*b.b*.55f+wn*1.6f,0,sinf(b.yaw)*b.b*.55f+wn*.5f);
     V g=mix(V(.035f,.125f,.022f),V(.125f,.225f,.045f),b.hu);if(b.hu>.93f)g=V(.30f,.27f,.09f);V lit=V(.11f,.16f,.22f)+V(.62f,.70f,.82f)*(.15f+.60f*sh)+V(1.6f,1.8f,2.2f)*(f.flash*1.1f)+(V(.60f,.50f,.42f)*(.2f+.8f*sh)+V(.85f,.52f,.20f)*.40f)*DAY;for(auto&l:f.L){V q=l.p-base;float r2=dot(q,q);lit=lit+l.c*(1.5f/(.06f+r2*2.4f));}
     float fog=1-expf(-max(dist-9.f,0.f)*.045f);V fc=fog>.01f?sky(norm(V(dx,.012f*dist,dz)),f.flash):V(0);V sd=norm(cross(V(ld.x,1,ld.z),ww));float px=0,py=0,pl=0;V pp=base;int N=dist<9?4:2;Q q;for(int k=0;k<=N;k++){float v=k/(float)N;V p=base+V(ld.x*v*v*b.h,b.h*(v-.18f*b.b*v*v),ld.z*v*v*b.h);float w=b.w*(1-v*v)*.5f+.0006f;V a=p-sd*w,c=p+sd*w;auto pr=[&](V m,float&X,float&Y,float&Z){V r=m-ro;Z=dot(r,ww);X=(dot(r,uu)/Z*foc*H+W)/2*SS;Y=(H-dot(r,vv)/Z*foc*H)/2*SS;};float ax,ay,bx,by,Z;pr(a,ax,ay,Z);pr(c,bx,by,Z);V col=mix(g*lit*mix(.16f,1.25f,v),fc,fog*.85f);if(k){q.x[2]=bx;q.y[2]=by;q.x[3]=ax;q.y[3]=ay;q.b=col;q.z=Z;o.push_back(q);}q.x[0]=ax;q.y[0]=ay;q.x[1]=bx;q.y[1]=by;q.a=col;}}
    if(th==0)for(auto&F0:FL){float r=sqrtf(F0.x*F0.x+F0.z*F0.z);float del=TL+.35f+r*.16f;float bl=ss(del,del+.55f,t)*(1+.25f*sinf(cl((t-del)/.7f)*3.14f))*(1-ss(TR+.05f,TR+.8f,t));if(bl<.02f)continue;float wn=.10f*sinf(ws*5*t+F0.x*1.7f+F0.z*1.1f)+.03f*sinf(ws*11*t+F0.ph);V c(F0.x+wn*F0.h*1.6f,F0.h*mix(.5f,1.f,min(bl,1.f)),F0.z+wn*F0.h*.5f);V q0=c-ro;if(dot(q0,ww)<1.f)continue;V up=norm(V(.3f*cosf(F0.ph),1.f,.3f*sinf(F0.ph))+norm(ro-c)*.9f),e1=norm(cross(up,V(.3f,.1f,1))),e2=cross(up,e1);float sh=shadow(c+V(0,.05f,0),KD,f.s);V lit=V(.3f,.34f,.4f)+(V(.55f,.47f,.36f)*(.35f+.75f*sh))*DAY+V(1)*f.flash;
      auto quad=[&](V a,V b,V c2,V d2,V ca,V cb,float zo){Q q;V m[4]={a,b,c2,d2};for(int k=0;k<4;k++){V r=m[k]-ro;float Z=dot(r,ww);q.x[k]=(dot(r,uu)/Z*foc*H+W)/2*SS;q.y[k]=(H-dot(r,vv)/Z*foc*H)/2*SS;q.z=Z-zo;}q.a=ca;q.b=cb;o.push_back(q);};
      float R0=F0.r*bl;for(int k=0;k<6;k++){float a=k*1.0472f+F0.ph;V dr=e1*cosf(a)+e2*sinf(a),sd=e1*-sinf(a)+e2*cosf(a);V t0=c+up*.003f,m=c+dr*(R0*.62f)+up*(.10f*R0),e=c+dr*R0+up*(.02f*R0);float w=R0*.36f;quad(t0-sd*(w*.25f),t0+sd*(w*.25f),m+sd*w,m-sd*w,F0.c*lit*.45f,F0.c*lit*.95f,.01f);quad(m-sd*w,m+sd*w,e+sd*(w*.45f),e-sd*(w*.45f),F0.c*lit*.95f,F0.c*lit*1.15f,.01f);}
      float cr=R0*.24f;V cc=V(1.f,.72f,.08f)*lit;if(F0.c.y>.7f&&F0.c.z<.3f)cc=V(.35f,.14f,.03f)*lit;quad(c+e1*cr+up*.006f,c+e2*cr+up*.006f,c-e1*cr+up*.006f,c-e2*cr+up*.006f,cc,cc,.02f);
      V gr=V(.07f,.20f,.03f)*lit;V s0(F0.x,0,F0.z),sw=uu*.0035f;quad(s0-sw,s0+sw,c+sw,c-sw,gr*.3f,gr,0);}}
#pragma omp parallel for num_threads(2) schedule(dynamic,1)
   for(int bd=0;bd<16;bd++){int Y0=GH*bd/16,Y1=GH*(bd+1)/16;for(auto&v:tmp)for(auto&q:v){float mn=min(min(q.y[0],q.y[1]),min(q.y[2],q.y[3])),mx=max(max(q.y[0],q.y[1]),max(q.y[2],q.y[3]));if(mx<Y0||mn>=Y1)continue;int a=max(Y0,(int)ceilf(mn-.5f)),b=min(Y1-1,(int)floorf(mx-.5f));float yb=(q.y[0]+q.y[1])*.5f,yt=(q.y[2]+q.y[3])*.5f;float iv=fabsf(yt-yb)<.01f?0:1/(yt-yb);
     for(int y=a;y<=b;y++){float yy=y+.5f,l=1e9,r=-1e9;for(int k=0;k<4;k++){int m=(k+1)&3;float y0=q.y[k],y1=q.y[m];if((y0<=yy&&y1>yy)||(y1<=yy&&y0>yy)){float x=q.x[k]+(yy-y0)/(y1-y0)*(q.x[m]-q.x[k]);l=min(l,x);r=max(r,x);}}if(l>r)continue;int x0=max(0,(int)ceilf(l-.5f)),x1=min(GW-1,(int)floorf(r-.5f));if(x1<x0){x0=x1=cl((l+r)*.5f,0,GW-1);}V c=mix(q.a,q.b,cl((yy-yb)*iv));for(int x=x0;x<=x1;x++){int i=y*GW+x;if(q.z<gz[i]){gz[i]=q.z;gc[i*3]=c.x;gc[i*3+1]=c.y;gc[i*3+2]=c.z;}}}}}
#pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float px=(2*(x+.5f)-W)/H,py=(H-2*(y+.5f))/H;float zc=foc/sqrtf(px*px+py*py+foc*foc);float dz=dep[i]*zc;int n=0;V g(0);float mz=1e9;for(int a=0;a<SS;a++)for(int b=0;b<SS;b++){int k=(y*SS+a)*GW+x*SS+b;if(gz[k]<dz+.02f){n++;g=g+V(gc[k*3],gc[k*3+1],gc[k*3+2]);mz=min(mz,gz[k]);}}if(n){float w=1.f/(SS*SS);float*o=&acc[i*3];float k=1-n*w;o[0]=o[0]*k+g.x*w;o[1]=o[1]*k+g.y*w;o[2]=o[2]*k+g.z*w;if(n>=2)dep[i]=mz/zc;}}
  }
  for(int i=0;i<520;i++){float a=hsh(i,1,9),b=hsh(i,2,9),c=hsh(i,3,9);int rep=9+int(c*7);float x=(a-.5f)*7,z=(b-.62f)*7;float ph=t*rep/T+hsh(i,4,9);ph-=floorf(ph);float y=5.2f*(1-ph)-.2f;float x0,y0,x1,y1,zz;proj(V(x,y+.26f,z),x0,y0,zz);if(zz<1.2f)continue;proj(V(x,max(y,0.f),z),x1,y1,zz);if(y+.26f<0)continue;blob(x0,y0,x1,y1,max(.55f,3.2f/zz)*u,V(.10f,.14f,.19f)*((.75f+3*f.flash)*(1-.97f*DAY)),zz);}
  for(auto&d:D){for(int w=0;w<2;w++){float x=t-d.t+(w?T:0);if(x<0&&x>-.22f){float y=d.p.y+(-x)*11;float x0,y0,x1,y1,z;proj(V(d.p.x,y+.42f,d.p.z),x0,y0,z);proj(V(d.p.x,y,d.p.z),x1,y1,z);blob(x0,y0,x1,y1,3.2f*u,d.col*1.6f+V(.5f),z);blob(x0,y0,x1,y1,11*u,d.col*.35f,z);}
    if(x>=0&&x<.55f){float sx,sy,z;proj(d.p,sx,sy,z);blob(sx,sy,sx,sy,(26+130*x)*u,d.col*(1.1f*expf(-x*12)),z-.3f);for(int k=0;k<16;k++){int s=int(d.t*1000)+k*17;V v((hsh(s,1,1)-.5f)*3.4f,hsh(s,2,1)*2.6f+.4f,hsh(s,3,1)*1.6f);V p=d.p+v*x;p.y-=4.9f*x*x;if(p.y<0)continue;V p0=d.p+v*max(x-.03f,0.f);p0.y-=4.9f*max(x-.03f,0.f)*max(x-.03f,0.f);float a0,b0,a1,b1;proj(p0,a0,b0,z);proj(p,a1,b1,z);blob(a0,b0,a1,b1,2.1f*u,(d.col*.9f+V(.35f))*(1.5f*(1-x/.55f)),z-.1f);}}}}
  // lightning bolt far behind
  if(f.flash>.12f){mt19937 q(5);auto R=[&](){return q()/4294967296.f-.5f;};float x=W*.27f,y=-10;float br=min(f.flash,1.f);while(y<H*.60f){float nx=x+R()*60*u,ny=y+(22+R()*18)*u;blob(x,y,nx,ny,2.2f*u,V(1.6f,1.8f,2.3f)*br,50);blob(x,y,nx,ny,16*u,V(.20f,.28f,.5f)*br,50);if(R()>.30f){float bx=nx,by=ny;for(int k=0;k<7;k++){float ex=bx+(R()+.32f)*56*u,ey=by+(18+R()*16)*u;blob(bx,by,ex,ey,1.2f*u,V(.7f,.8f,1.1f)*br,50);bx=ex;by=ey;}}x=nx;y=ny;}}
  // bloom
  int bw=W/4,bh=H/4;static vector<float> B,B2;B.assign(bw*bh*3,0);B2=B;for(int y=0;y<bh*4;y++)for(int x=0;x<bw*4;x++)for(int c=0;c<3;c++)B[(y/4*bw+x/4)*3+c]+=max(acc[(y*W+x)*3+c]-.75f,0.f)/16;
  float sg=9*u;int rr=ceil(sg*2.5f);for(int ps=0;ps<2;ps++){
#pragma omp parallel for
   for(int y=0;y<bh;y++)for(int x=0;x<bw;x++)for(int c=0;c<3;c++){float s=0,w=0;for(int k=-rr;k<=rr;k++){int X=ps?x:min(max(x+k,0),bw-1),Y=ps?min(max(y+k,0),bh-1):y;float g=expf(-k*k/(2*sg*sg));s+=B[(Y*bw+X)*3+c]*g;w+=g;}B2[(y*bw+x)*3+c]=s/w;}swap(B,B2);}
  im.resize(W*H*4);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float vx=(x/(float)W-.5f),vy=(y/(float)H-.5f);float vg=1-.75f*(vx*vx+vy*vy);float gx=min(x/4.f,bw-1.01f),gy=min(y/4.f,bh-1.01f);int ix=gx,iy=gy;gx-=ix;gy-=iy;for(int c=0;c<3;c++){float b=mix(mix(B[(iy*bw+ix)*3+c],B[(iy*bw+min(ix+1,bw-1))*3+c],gx),mix(B[(min(iy+1,bh-1)*bw+ix)*3+c],B[(min(iy+1,bh-1)*bw+min(ix+1,bw-1))*3+c],gx),gy);float v=(acc[(y*W+x)*3+c]+b*.8f)*vg*1.25f;v=v*(2.51f*v+.03f)/(v*(2.43f*v+.59f)+.14f);v=powf(cl(v),1/2.2f)+(hsh(x,y,fi*3+c)-.5f)*.012f;im[(y*W+x)*4+c]=cl(v)*255+.5f;}im[(y*W+x)*4+3]=255;}
 }
 return im.data();}

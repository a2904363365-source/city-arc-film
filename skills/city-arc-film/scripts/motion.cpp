#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <random>
#include <cstring>
using namespace std;
using byte8=unsigned char;
const int W=1920,H=1080,N=W*H;
byte8 plate[N*3],img[N*3],label[N*4];
struct Light{float r,g,b;};
struct Shot {int len, fx, seed, fade; float zoom;};
mt19937 randgen;
float U(){return (randgen()>>8)*(1.f/16777216);}
float sat(float x){return min(1.f,max(0.f,x));}
float smooth(float x){x=sat(x);return x*x*(3-2*x);}
void spot(float x,float y,float w,float h,Light c,float a,float skew=0){
 if(a<.002)return;
 int i0=max(0,int(y-h)),i1=min(H,int(y+h)+1);
 for(int i=i0;i<i1;i++){
 float dy=(i-y)/h,xx=x+dy*skew,z=1-dy*dy;
 int j0=max(0,int(xx-w)),j1=min(W,int(xx+w)+1);
 for(int j=j0;j<j1;j++){
 float dx=(j-xx)/w,q=z-dx*dx;
 if(q<=0) continue;
 float l=min(1.f,a*q*q);
 byte8 *p=&img[3*(i*W+j)];
 p[0]+=int((255-p[0])*l*c.r+.5f);p[1]+=int((255-p[1])*l*c.g+.5f);p[2]+=int((255-p[2])*l*c.b+.5f);
 }}}
void shimmer(float t,float x,float y,float w,float h){
 for(int j=0;j<490;j++){
 float u=(U()+U()-1),v=U(),dx=x+u*w*(.7+.6*v),dy=y+h*v;
 float phase=U()*6.283+t*(3+U()*6),s=sat(sinf(phase));
 float size=(2+10*U())*(.6+v);
 spot(dx+sin(phase)*2,dy+cos(phase),size,1.15+v*1.5,{1,.9,.73},s*s*s*.8);
 if(j%16==0)spot(dx,dy,size*3,7,{1,.8,.5},s*s*.16);
 }}
void glimmer(float t,int n,float drift){
 for(int i=0;i<n;i++){
 float x=U()*W,y=U()*H,k=.15+U()*.85,phase=U()*6.28+3*t,s=1.3+3.2*U();
 x+=k*t*drift;y-=k*t*30+5*sin(phase);
 float a=k*(.5+.48*sin(phase));
 spot(x,y,s,s,{1,.84,.59},a);spot(x,y,s*3,s*3,{1,.7,.4},a*.16);
 }}
void mist(float t,int scene){
 for(int i=0;i<4;i++){
 float c=scene==10?1365+i*15:350+395*i+U()*80;
 float y0=scene==10?790:640,ph=i*7+1,speed=86+U()*72;
 for(int j=0;j<90;j++){
 float h=fmod(j*5+t*speed,450.),v=h/450;
 float x=c+v*(66*sin(ph+v*7-t*2)+110*(i%2?1:-1))+sin(v*15-t*2.9)*19;
 float r=12+v*71;
 spot(x,y0-h,r,r*1.8,{.91,.95,1},.035*sqrt(v)*(1-v)*(.8+.4*sin(ph+v*18-5*t)),r*.41*cos(ph+7*v-t*2));
 }}}
void burst(float t,int seed,float x,float y,float radius,Light color,int count){
 if(t<-.55||t>2.4)return;
 randgen.seed(seed*7919);
 if(t<0){
 float a=1+t/.55;
 for(int i=0;i<55;i++){
 float q=a-i*.0029;if(q<0)continue;
 float h=590-(590-y)*q*(1.54-.54*q),xx=x-(1-q)*37+sin(h*.04)*.9;
 spot(xx,h,2,3,color,1-i/55.f);spot(xx,h,6,9,color,.15*(1-i/55.f));
 }return;
 }
 float flash=exp(-t*9),soft=exp(-1.6*t);
 spot(x,y,radius*1.6,radius*1.4,color,.19*soft+.34*flash);
 spot(x,y,82,82,{1,.77,.48},flash);
 for(int i=0;i<22;i++){
 float ang=U()*6.28,dist=radius*(.17+.8*U())*(1-exp(-3*t)),rr=radius*(.25+.58*U());
 spot(x+dist*cos(ang)+32*t,y+dist*sin(ang)+29*t*t,rr,rr*.74,color,.053*soft);
 }
 for(int i=0;i<count;i++){
 float theta=U()*6.283185,z=U()*2-1;
 float vel=radius*sqrt(1-z*z)*(U()<.84?.77+.31*U():.27+.45*U())/(1+.16*z);
 float vx=vel*cos(theta),vy=vel*sin(theta),life=1.13+.91*U(),f=U()*6.28,size=1.68+1.54*U(),wind=13+U()*15;
 float light=.52+.45*U(),strobe=sin(f+t*22);
 float bri=smooth((life-t)/.58)*light*(.82+.18*strobe+.6*strobe*strobe);
 if(bri<.005)continue;
 int samples=31;
 for(int j=0;j<=samples;j++){
 float dt=j*.008,tt=t-dt;
 if(tt<0)break;
 float l=(1-exp(-tt*2.7f)),xx=x+vx*l+wind*tt,yy=y+vy*l+38*tt*tt;
 float a=1.f-j/float(samples+1);
 float q=bri*a*a*smooth((586-yy)/62.0f); if(q<.002)continue;
 spot(xx,yy,size,size,color,q);
 if(!j){
 spot(xx,yy,1.8,1.8,{1,.98,.89},bri*1.45);
 spot(xx,yy,6,6,color,bri*.49);
 spot(xx,yy,15,15,color,bri*.14);
 if(i%7==0 && strobe>.35){spot(xx,yy,9,1.1,color,bri*.8);spot(xx,yy,1.1,8,color,bri*.8);}
 }}
 }
 for(int j=0;j<225;j++){
 float v=U(),x0=x+(U()+U()-1)*radius*.86,y0=709+360*v;
 float q=.45*(.5+.47*sin(j*13.+t*8))*(flash*.72+soft*.81);
 spot(x0,y0,(4+24*U())*(1+v),v*3+1,color,q*(v<.15?.7:.37));
 }
}

void title(byte8 *p,float alpha){
 for(int i=0;i<N;i++)if(p[4*i+3]){
 float l=alpha*p[4*i+3]/255;
 for(int c=0;c<3;c++)img[3*i+c]=int(.5f+img[3*i+c]*(1-l)+l*p[4*i+c]);
 }}
void flare(float x,float y,float size,float strength){
 Light amber{1,.86,.59};
 spot(x,y,60*size,55*size,amber,.3*strength);
 spot(x,y,25*size,1.9*size,amber,.72*strength);
 spot(x,y,2*size,15*size,amber,.59*strength,-3*size);
 spot(x,y,4*size,4*size,{1,1,1},strength);
}
void coast(float t,int id){
 // Glints from a moving wave field, confined to the sun path.
 for(int i=0;i<2200;i++){
 float u=U(),v=U(),x=U(),period=4+9*U();
 float xp,yp;
 if(id==1){xp=295*u*u;yp=224+v*(462-u*u*95);}
 else if(id==34){xp=1920-610*u*u;yp=478+v*602;}
 else {xp=385+(u+x-1)*300;yp=625+427*v;}
 float phase=period*t+xp*.026+yp*.142+U()*5;
 float w=powf(sat(.68*sinf(phase)+.32f*cosf(phase*.75f+v*11-t*2.5f)),5);
 float f=(.4+v)*(.6+U());
 float a=w*(id==32?.48:.82)*(id==34?1-u*.82f:1);
 xp+=f*3*sin(phase*.35);yp+=f*sin(phase);
 spot(xp,yp,6*f+2,1.2+f,{1,.83,.47},a);
 if(i%19==0) flare(xp,yp,f*.91f,a);
 }
}
void tide(float t){
 for(int i=0;i<1024;i++){
 float d=U()*2-1,x=960+d*960,y=540+180*d*d+U()*9;
 float phase=U()*6.28+t*(2+4*U()),a=.61*powf(sat(sin(phase)),4);
 spot(x+4*sin(phase),y+2*cos(phase),U()*8+1,2,{1,.9,.72},a);
 if(i%18==0)flare(x,y,.91,a);
 }
}
void lanterns(float t){
 float s=.6+.22*sin(t*14)+.12*cos(t*25)+.09*sin(t*38);
 spot(487,365,128,134,{1,.75,.24},s*.29);
 spot(488,370,49,41,{1,.85,.38},s*.47);
 spot(248,441,44,50,{1,.64,.32},.16+.09*sin(13*t));
 spot(124,320,34,44,{1,.65,.23},.18+.15*sin(16*t+.1));
 coast(t,32);
 burst(.11+t*.9,112,1638,365,144,{1,.65,.24},91);
 if(t>.16)burst((t-.16)*.86,212,1766,446,66,{1,.21,.08},56);
}
void pear(float t){
 float strength=exp(-27*(t-.48)*(t-.48));
 flare(1477-8*t,565-5*t,.8+1.35*strength,strength);
 spot(1400,649,82,42,{1,.84,.60},.13+.15*strength,-24);
 for(int i=0;i<48;i++){
 float x=W*U(),y=620*U(),z=U(),p=U()*6.283+t*2.01;
 float r=.85+z*z*3;
 spot(x-t*(30+z*72)+sin(p)*8,y+t*(23+z*40),r,r,{1,.94,.74},(.1+.48*z)*(.58+.4*sin(p)));
 }
}
void effects(int k,int seed,float t){
 randgen.seed(seed*345u);
 switch(k){
 case 0:break;
 case 1:coast(t,1);break;
 case 2:glimmer(t,115,38);spot(350+91*t,630-31*t,300,75,{1,.71,.31},.17+.11*sin(3.5*t),-200);break;
 case 3:for(int i=0;i<19;i++)spot(U()*W+80*t,385+U()*116,419,36+51*U(),{1,.92,.82},.073,38);break;
 case 4:pear(t);break;
 case 5:shimmer(t,1419,660,230,417);shimmer(t,180,748,204,318);break;
 case 6:spot(578,781,201,169,{1,.69,.21},.15+.1*sin(5*t));glimmer(t,45,45);break;
 case 7:spot(1616,462,133,110,{1,.65,.22},.09+.075*sin(4*t));break;
 case 8:case 9:case 11:case 15:case 27:glimmer(t,38,20);break;
 case 10:shimmer(t,1787,5,174,310);break;
 case 12:shimmer(t,956,954,783,117);break;
 case 13:shimmer(t,1065,929,349,152);break;
 case 14:mist(t,10);break;
 case 16:shimmer(t,1705,451,132,158);break;
 case 17:shimmer(t,976,0,212,344);break;
 case 18:shimmer(t,421,647,116,245);break;
 case 21:case 23:case 24:case 26:mist(t,k);break;
 case 28:case 30:for(int i=0;i<720;i++){
 float x=U()*W,v=U(),h=U()*194,a=fmod(t*1.48+v,1.),r=U()*2+.6;
 float y=542+186*pow((x-960)/960.,2)-4*a*(1-a)*h;
 if(k==30){y+=347;if(x>360&&x<1680)continue;}
 spot(x-113*a,y,r,r*1.2,{.98,1,1},.87*sin(3.14*a));}break;
 case 31:shimmer(t,258,394,132,236);break;
 case 32:lanterns(t);break;
 case 33:glimmer(t,28,-14);spot(960,556,699,177,{1,.61,.21},.04+.19*smooth(t*.83));break;
 case 34:coast(t,34);tide(t);break;
 default:glimmer(t,25,-24);
 }
}
byte8 raw[N*3];
bool clean;
void lens(float amount,float u,float t){
 // Fixed optical axis at the apex of the arc. Keep short match cuts locked.
 float zoom=1;
 if(amount>0)zoom+=amount*u;
 if(amount<0)zoom-=amount*(1-u)*(1-.26*u);
 if(zoom==1){memcpy(img,plate,3*N);return;}
 int left[W],wt[W];
 for(int i=0;i<W;i++){
 float xx=960+(i-960)/zoom;
 left[i]=min(W-2,int(xx));wt[i]=round((xx-left[i])*256);
 }
 for(int j=0;j<H;j++){
 float yy=540+(j-540)/zoom;
 int row=min(H-2,int(yy)),v=round((yy-row)*256);
 const byte8 *p=plate+3*row*W;
 for(int i=0;i<W;i++){
 int a=wt[i];
 const byte8* q=p+3*left[i];
 for(int c=0;c<3;c++){
 int a0=(256-a)*q[c]+a*q[c+3],a1=(256-a)*q[c+W*3]+a*q[c+3+W*3];
 img[(j*W+i)*3+c]=((256-v)*a0+v*a1+32768)>>16;
 }}}
}
void frame(const Shot& shot,int f,int left){
 float t=f/30.f,u=f/float(max(1,shot.len-1));
 memcpy(img,raw,N*3);
 effects(shot.fx,shot.seed,t);
 memcpy(plate,img,N*3);
 float zoom=shot.zoom;
 if(shot.fx==7)zoom*=1.4f-.4f*u;
 lens(zoom,u,t);
 if(!clean)title(label,shot.fade?smooth((f+1.f)/shot.fade):1.f);
 if(left<=9){float r=1-.30*smooth((10-left)/9.f);for(auto &p:img)p*=r;}
 if(fwrite(img,1,N*3,stdout)!=N*3)exit(1);
}
void readFile(const char* path,byte8* ptr,size_t size){
 FILE* f=fopen(path,"rb");if(!f||fread(ptr,1,size,f)!=size){fprintf(stderr,"bad %s",path);exit(1);} fclose(f);
}
int main(int argc,char**argv){
#ifdef _WIN32
 _setmode(_fileno(stdout), _O_BINARY);
#endif
 char path[120]; clean=argc==2 && !strcmp(argv[1],"clean");
 bool preview=argc==2 && !strcmp(argv[1],"preview");
 vector<Shot> list;
 Shot a;int total=0;
 while(scanf("%d %d %d %d %f",&a.len,&a.fx,&a.seed,&a.fade,&a.zoom)==5){
   if(a.len<1)return 1;
   list.push_back(a); total+=a.len;
 }
 if(list.empty())return 1;
 int id=0;
 for(const auto& shot:list){
   ++id;
   snprintf(path,sizeof(path),"rgb/%d.rgb",id);readFile(path,raw,3*N);
   if(!clean){snprintf(path,sizeof(path),"labels/%d.rgba",id);readFile(path,label,4*N);}
   if(preview)frame(shot,shot.len/2,total-shot.len/2);
   else for(int f=0;f<shot.len;f++)frame(shot,f,total-f);
   total-=shot.len;
 }
}

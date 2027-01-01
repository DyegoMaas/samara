// Independent, offline z-buffer for the flight deck and parts inspector. Camera space is in metres.
using Byte=unsigned char;
using Word=unsigned short;
struct Point{
 float x,y,z;
 Point operator-(Point b)const{return {x-b.x,y-b.y,z-b.z};}
 Point cross(Point b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct Vertex{Point view;float x,y,depth,span;};
struct Color{Byte r,g,b,a;};

constexpr unsigned frameLimit=1600*1024,vertexLimit=8192;
static Byte mesh[1500000];
static Vertex vertices[vertexLimit];
static Color pixels[frameLimit];
static Word picked[frameLimit],current;
static float depth[frameLimit],matrix[12];
static int width,height;
static float cx,cy,scale,clipNear;

static float lo(float a,float b,float c){return __builtin_fminf(a,__builtin_fminf(b,c));}
static float hi(float a,float b,float c){return __builtin_fmaxf(a,__builtin_fmaxf(b,c));}
static Byte channel(float c){return Byte(c>255?255:c<0?0:c);}
static Color rgb(float r,float g,float b,float a=1){
 return {channel(r*255),channel(g*255),channel(b*255),channel(a*255)};
}
static Color light(Color source,Point n){
 const float l2=n.x*n.x+n.y*n.y+n.z*n.z;
 if(l2<1e-29f)return source;
 const float k=1/__builtin_sqrtf(l2);
 const float normal=(-.46f*n.x+.73f*n.y+.56f*n.z)*k;
 const float gain=.58f+.47f*__builtin_fmaxf(0,normal)+.16f*k*n.z;
 float spec=__builtin_fmaxf(0,(-.31f*n.x+.4f*n.y+.85f*n.z)*k);
 spec*=spec;spec*=spec;spec*=spec;spec*=spec;
 const float shine=spec*29;
 return {channel(source.r*gain+shine),channel(source.g*gain+shine),channel(source.b*gain+shine),source.a};
}
static Color blend(Color top,Color bottom){
 if(top.a==255||!bottom.a)return top;
 int k=bottom.a*(255-top.a)/255,a=top.a+k;
 auto mix=[&](int u,int v){return Byte((top.a*u+k*v)/a);};
 return {mix(top.r,bottom.r),mix(top.g,bottom.g),mix(top.b,bottom.b),Byte(a)};
}

struct Span{int first,last;};
// Columns of a row that the triangle can touch. The margin covers float rounding in slivers and huge triangles.
static Span cover(Span row,float h,float k,float ux,float uy,float vx,float vy,float inv){
 const float width=float(row.last-row.first),u=h*vy-k*vx,v=k*ux-h*uy;
 const float size=__builtin_fabsf(ux)+__builtin_fabsf(uy)+__builtin_fabsf(vx)+__builtin_fabsf(vy);
 const float margin=.00002f+5e-7f*size*(__builtin_fabsf(h)+width*__builtin_fabsf(inv)+__builtin_fabsf(k));
 const float value[]={u,v,1-u-v},slope[]={vy*inv,-uy*inv,(uy-vy)*inv};
 float from=0,to=width;
 for(int i=0;i<3;i++){
  const float gap=-margin-value[i];
  if(slope[i]>0)from=__builtin_fmaxf(from,gap/slope[i]-1);
  else if(slope[i]<0)to=__builtin_fminf(to,gap/slope[i]+1);
  else if(gap>0)return {0,-1};
 }
 if(from>to)return {0,-1};
 return {row.first+int(from),row.first+int(to)};
}
static void triangle(const Vertex& a,const Vertex& b,const Vertex& c,Color tint,int skin){
 if(clipNear&&lo(a.view.z,b.view.z,c.view.z)<clipNear)return;
 const float ux=b.x-a.x,uy=b.y-a.y,vx=c.x-a.x,vy=c.y-a.y;
 const float area=ux*vy-uy*vx;
 if(area>=-.025f)return;
 int left=int(__builtin_ceilf(lo(a.x,b.x,c.x))),right=int(__builtin_floorf(hi(a.x,b.x,c.x)));
 int top=int(__builtin_ceilf(lo(a.y,b.y,c.y))),bottom=int(__builtin_floorf(hi(a.y,b.y,c.y)));
 if(left<0)left=0;
 if(right>=width)right=width-1;
 if(top<0)top=0;
 if(bottom>=height)bottom=height-1;
 if(left>right||top>bottom)return;
 const float inv=1/area;
 Color base={},stripe={},cap={};
 bool lit=false;
 const float dz1=b.depth-a.depth,dz2=c.depth-a.depth;
 for(int y=top;y<=bottom;y++){
  float k=(y-a.y)*inv;
  const Span row=cover({left,right},(left-a.x)*inv,k,ux,uy,vx,vy,inv);
  for(int x=row.first;x<=row.last;x++){
   float h=(x-a.x)*inv;
   float u=h*vy-k*vx,v=k*ux-h*uy;
   if(u<-.00001f||v<-.00001f||u+v>1.00001f)continue;
   unsigned at=unsigned(y*width+x);
   float z=a.depth+u*dz1+v*dz2;
   if(z>=depth[at])continue;
   if(!lit){
    const Point n=(b.view-a.view).cross(c.view-a.view);
    base=light(tint,n);
    if(skin){
     stripe=light({254,107,32,254},n);
     cap=light({5,110,106,253},n);
    }
    lit=true;
   }
   Color color=base;
   if(skin){
    float span=a.span+(b.span-a.span)*u+(c.span-a.span)*v;
    if(span>.185f)color=cap;
    else if(span>.164f&&span<.177f)color=stripe;
    if(pixels[at].a==base.a)continue;
   }
   depth[at]=z;
   pixels[at]=blend(color,pixels[at]);
   if(current)picked[at]=current;
  }
 }
}

extern "C"{
 Byte* modelPtr(){return mesh;}
 unsigned modelSize(){return sizeof(mesh);}
 float* posePtr(){return matrix;}
 unsigned capacity(){return frameLimit;}
 Word pick(int x,int y){return x<0||y<0||x>=width||y>=height?0:picked[y*width+x];}
 Color* beginFrame(int w,int h,float x,float y,float s,float nearPlane){
  if(w<=0||h<=0||unsigned(w*h)>frameLimit)return nullptr;
  width=w;height=h;cx=x;cy=y;scale=s;clipNear=nearPlane;
  for(int i=0;i<w*h;i++){depth[i]=1e15f;pixels[i]={};picked[i]=0;}
  return pixels;
 }
 void part(unsigned offset,unsigned count,unsigned size,float r,float g,float b,float opacity,int skin,int key){
  current=key;
  if(count>vertexLimit||offset+count*6+size*2>sizeof(mesh))return;
  const auto raw=reinterpret_cast<const short*>(mesh+offset);
  const auto index=reinterpret_cast<const Word*>(raw+count*3);
  const auto* m=matrix;
  for(unsigned i=0;i<count;i++){
   float x=raw[i*3]*.00001f,y=raw[i*3+1]*.00001f,z=raw[i*3+2]*.00001f;
   Point v={m[0]*x+m[3]*y+m[6]*z+m[9],m[1]*x+m[4]*y+m[7]*z+m[10],m[2]*x+m[5]*y+m[8]*z+m[11]};
   const float d=clipNear?1/__builtin_fmaxf(clipNear,v.z):1;
   vertices[i]={v,cx+v.x*scale*d,cy-v.y*scale*d,clipNear?-d:v.z,x};
  }
  const Color tint=rgb(r,g,b,opacity);
  for(unsigned i=0;i+2<size;i+=3){
   const unsigned a=index[i],b=index[i+1],c=index[i+2];
   if(a<count&&b<count&&c<count)triangle(vertices[a],vertices[b],vertices[c],tint,skin);
  }
 }
}

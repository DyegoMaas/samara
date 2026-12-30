#pragma once
#ifdef __wasm__
extern "C" {
double sin(double);
double cos(double);
__attribute__((import_module("env"),import_name("atan2"))) double atan2(double,double);
__attribute__((import_module("env"),import_name("asin"))) double asin(double);
__attribute__((import_module("env"),import_name("acos"))) double acos(double);
double exp(double);
double pow(double,double);
}
#else
#include <math.h>
#endif

constexpr double pi=3.14159265358979323846, rad=pi/180, g=9.81;
inline double sq(double x){return x*x;}
inline double cube(double x){return x*x*x;}
inline double root(double x){return __builtin_sqrt(x);}
inline double mag(double x){return __builtin_fabs(x);}
inline double min2(double a,double b){return a<b?a:b;}
inline double max2(double a,double b){return a>b?a:b;}
inline double bound(double a,double lo,double hi){return min2(hi,max2(lo,a));}
inline double clip(double a,double m){return bound(a,-m,m);}
inline double wrap(double a){return a-2*pi*__builtin_floor((a+pi)/(2*pi));}
inline double safeAngle(double c){return acos(clip(c,1));}

struct Vec{
 double x=0,y=0,z=0;
 Vec operator+(Vec b) const{return {x+b.x,y+b.y,z+b.z};}
 Vec operator-(Vec b) const{return {x-b.x,y-b.y,z-b.z};}
 Vec operator-() const{return {-x,-y,-z};}
 Vec operator*(double k) const{return {x*k,y*k,z*k};}
 Vec operator/(double k) const{return *this*(1/k);}
 Vec &operator+=(Vec b){return *this=*this+b;}
 Vec &operator-=(Vec b){return *this=*this-b;}
 Vec &operator*=(double k){return *this=*this*k;}
 double dot(Vec b)const{return x*b.x+y*b.y+z*b.z;}
 Vec cross(Vec b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 Vec mul(Vec b)const{return {x*b.x,y*b.y,z*b.z};}
 Vec div(Vec b)const{return {x/b.x,y/b.y,z/b.z};}
 Vec plane()const{return {x,y,0};}
 double norm2()const{return x*x+y*y+z*z;}
 double norm()const{return root(norm2());}
 Vec unit()const{return *this/max2(1e-12,norm());}
 Vec limit(double m)const{return norm2()>m*m?*this*(m/norm()):*this;}
 Vec rotate(double a)const{return {x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z};}
};
constexpr Vec X{1,0,0},Y{0,1,0},Z{0,0,1};

struct Frame{
 Vec x=X,y=Y,z=Z;
 Vec local(Vec p)const{return {x.dot(p),y.dot(p),z.dot(p)};}
 Vec global(Vec p)const{return x*p.x+y*p.y+z*p.z;}
 Frame transform(Frame b)const{return {global(b.x),global(b.y),global(b.z)};}
 Frame transpose()const{return {local(X),local(Y),local(Z)};}
 Frame normalize()const{Vec n=z.unit(), r=y.cross(n).unit();return {r,n.cross(r),n};}
 Frame turn(Vec delta)const{
  double t2=delta.norm2(),t=root(t2);
  double a=t2>1e-12?sin(t)/t:1-t2/6,b=t2>1e-12?(1-cos(t))/t2:.5-t2/24;
  auto update=[&](Vec e){Vec v=delta.cross(e);return e+v*a+delta.cross(v)*b;};
  return {update(x),update(y),update(z)};
 }
};
inline Frame angles(double heading,double pitch,double roll=0){
 Vec r={cos(heading),sin(heading),0},f={-r.y,r.x,0};
 f=f*cos(pitch)+Z*sin(pitch);
 Vec up=r.cross(f);
 return {r*cos(roll)-up*sin(roll),f,up*cos(roll)+r*sin(roll)};
}
inline Vec difference(Frame a,Frame b){
 return (a.x.cross(b.x)+a.y.cross(b.y)+a.z.cross(b.z))*.5;
}
inline Vec solve(Vec a,Vec b,Vec c,Vec d){
 double det=a.dot(b.cross(c));
 if(mag(det)<1e-18)return {};
 return {d.dot(b.cross(c))/det,d.dot(c.cross(a))/det,d.dot(a.cross(b))/det};
}
inline double randomSigned(unsigned &seed){
 seed=1664525u*seed+1013904223u;return seed*(2./4294967296.)-1;
}

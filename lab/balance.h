#pragma once
#include "dimensions.h"

namespace S1 {
// Rebalance the six weighed groups in kg. Zero retains the unrounded nominal mass.
struct Balance {
 double mass=0,firstZ=0,dx=0,station=0,dy=0,dz=0; // dx and dz slide the motor end along the drooped arm
 double battery=0,motor=0,wing=0,shaft=0;
 Vec diagonal,products;
 bool fits=true;
};
inline Vec moments(Vec p) {return {sq(p.y)+sq(p.z),sq(p.x)+sq(p.z),sq(p.x)+sq(p.y)};}
inline Vec products(Vec p) {return {-p.x*p.y,-p.x*p.z,-p.y*p.z};}

inline Balance weigh(const Params& p) {
 Balance b{};
 const auto& d=data(p.hardware);
 const Weighing* groups=scale(p.hardware);
 const double reading[]={p.massM1,p.massH1,p.massWing,p.massBT1,p.massESC,p.massS1};
 double change[8]={};
 Vec first;
 for(int i=0;i<6;i++){
  if(reading[i]==0)continue;
  change[i]=reading[i]-groups[i].mass;
  b.mass+=change[i];
  first+=groups[i].center*change[i];
 }
 b.motor=change[0]+change[1];b.wing=change[2];b.battery=change[3];
 const double pack=groups[3].mass+groups[7].mass+b.battery;
 const double sliding=groups[0].mass+groups[1].mass+groups[6].mass+b.motor;
 b.dx=-first.x/sliding;
 b.dz=b.dx*d.motorZ/d.motorX;
 b.dy=-first.y/pack;
 b.station=b.dy;
 b.firstZ=first.z+sliding*b.dz;
 const double slot=d.packStation+b.station;
 b.fits=mag(b.dx)<=.020&&slot>=.086&&slot<=.116;
 for(int i=0;i<8;i++){
  const auto& w=groups[i];
  Vec move;
  if(i==3||i==7)move.y=b.dy;
  if(i==0||i==1||i==6){move.x=b.dx;move.z=b.dz;}
  const double ratio=change[i]/w.mass;
  const Vec base=w.center+Z*d.upper,now=base+move;
  b.diagonal+=w.diagonal*ratio+moments(now)*(w.mass+change[i])-moments(base)*w.mass;
  b.products+=w.products*ratio+products(now)*(w.mass+change[i])-products(base)*w.mass;
  b.shaft+=w.shaft*ratio;
 }
 return b;
}
}

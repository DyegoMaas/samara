#pragma once
#include "dimensions.h"

namespace S1 {
// Rebalance the six weighed groups in kg. Zero retains the unrounded nominal mass.
struct Balance {
 double mass=0,firstZ=0,dx=0,station=0,dy=0,dz=0;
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
 const double sliding=pack+groups[4].mass+change[4]+groups[6].mass;
 b.dx=-first.x/sliding;
 b.dy=-first.y/pack;
 b.station=b.dy/cos(d.bank*rad);
 b.dz=b.station*sin(d.bank*rad);
 b.firstZ=first.z+pack*b.dz;
 const double x=d.trayX+b.dx,slot=d.packStation+b.station;
 b.fits=x>=-.072&&x<=-.052&&slot>=.067&&slot<=.103;
 for(int i=0;i<8;i++){
  const auto& w=groups[i];
  Vec move;
  if(i==3||i==7)move={b.dx,b.dy,b.dz};
  if(i==4||i==6)move.x=b.dx;
  const double ratio=change[i]/w.mass;
  const Vec base=w.center+Z*d.upper,now=base+move;
  b.diagonal+=w.diagonal*ratio+moments(now)*(w.mass+change[i])-moments(base)*w.mass;
  b.products+=w.products*ratio+products(now)*(w.mass+change[i])-products(base)*w.mass;
  b.shaft+=w.shaft*ratio;
 }
 return b;
}
}

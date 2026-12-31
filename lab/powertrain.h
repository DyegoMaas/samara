#pragma once
#include "h1.h"
#include "dimensions.h"

namespace S1 {
inline PropPoint coefficients(double rpm,double j){
 double r=bound(rpm/2000-1,0.,8.),u=bound(j*20,0.,18.);
 int a=int(min2(7,r)),b=int(min2(17,u));
 auto mix=[](PropPoint x,PropPoint y,double t){
  return PropPoint{x.ct+t*(y.ct-x.ct),x.cp+t*(y.cp-x.cp)};
 };
 auto row=[&](int i){return mix(h1Table[i][b],h1Table[i][b+1],u-b);};
 auto c=mix(row(a),row(a+1),r-a);
 if(j>.90){
  c.ct*=max2(0,1-(j-.90)/.055);
  c.cp*=max2(0,1-(j-.90)/.20);
 }
 return c;
}
struct MotorPoint{double torque,watts,amperes,share;};

// Equivalent DC motor. Hall-free ESC duty and winding current still need bench calibration.
inline MotorPoint motorPoint(const Params& p,double speed,double demand){
 const double kt=30/(pi*p.kv),emf=speed*kt,r=p.resistance;
 const double perMotor=p.watts*p.escEfficiency;
 const double cap=bound((::root(sq(emf)+4*r*perMotor)-emf)/(2*r),0,p.currentLimit);
 const double available=min2(cap,max2(0,(p.voltage-emf)/r));
 const double torqueLimit=kt*max2(0,available-p.idleCurrent);
 const double torque=bound(demand,0,torqueLimit);
 const double current=torque>0?torque/kt+p.idleCurrent:0;
 return {torque,(emf+r*current)*current/p.escEfficiency,current,demand/max2(1e-8,torqueLimit)};
}
// Spin moment about the pitch hinge. The wing centroid sits behind the spar, so coning adds a steady share.
inline double restore(const Dimensions& d,double flap,Vec spin){
 const double c=cos(flap),s=sin(flap);
 const Vec w={spin.x,c*spin.y+s*spin.z,c*spin.z-s*spin.y};
 const double hy=d.wingXY*w.x+d.wingYY*w.y+d.wingYZ*w.z;
 const double hz=d.wingXZ*w.x+d.wingYZ*w.y+d.wingZZ*w.z;
 return w.z*hy-w.y*hz;
}
}

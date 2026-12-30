#pragma once
#include "model.h"

enum class GroundPhase { Disabled, Parked, Starting, Flying, Approach, Braking };
struct Support{
 Vec force,moment;
 double load=0,travel=0;
};

// The annular skid swivels about the shaft. The brake acts only under normal load.
struct Gear{
 GroundPhase phase=GroundPhase::Disabled;
 static constexpr double stiffness=420,damping=10,friction=.48,stroke=.018;
 double ramp=1.8,changed=0,liftOff=-1,touch=-1,impact=0,azimuth=0;
 int landings=0;
 Support support;
 bool enabled()const{return phase!=GroundPhase::Disabled;}
 bool stopped()const{return phase==GroundPhase::Parked||phase==GroundPhase::Braking;}
 double height(const Geometry &d)const{return d.lower+gearDrop;}
 void change(GroundPhase next,double time){phase=next;changed=time;}
 double gap(const Geometry &d,Frame B,Vec pos)const{
  return pos.z-height(d)*B.z.z-d.skid*root(max2(0,1-sq(B.z.z)))-d.cfg.imbalance*B.x.z;
 }
 Support contact(const Geometry &d,const Frame &B,const Rotor &r,Vec pos,Vec vel,double dt=0)const{
  Support result;
  if(gap(d,B,pos)>=0)return result;
  Vec localUp=B.local(Z),v=B.local(vel);
  Vec center=-Z*height(d)-X*d.cfg.imbalance;
  constexpr int points=16;
  const double grip=stopped()?.25:friction;
  Vec edge=X.rotate(azimuth-r.w.z*dt)*d.skid;
  Vec centerSpeed=v+r.w.cross(center);
  for(int i=0;i<points;i++){
   Vec at=center+edge;
   Vec velocity=centerSpeed+r.w.plane().cross(edge);
   edge=edge.rotate(2*pi/points);
   double compression=-pos.z-at.dot(localUp);
   if(compression<=0)continue;
   double speed=velocity.dot(localUp);
   double normal=max2(0,stiffness*compression-damping*speed)/points;
   Vec slide=velocity-localUp*speed;
   Vec force=localUp*normal-slide*(grip*normal/max2(.08,slide.norm()));
   result.force+=force;
   result.moment+=at.cross(force);
   result.load+=normal;
   result.travel=max2(result.travel,compression);
  }
  double brakeArm=d.skid*root(sq(friction)-sq(grip));
  result.moment.z=center.cross(result.force).z-clip(.045*r.w.z,brakeArm*result.load);
  return result;
 }
 void observe(const Geometry &d,State& s,double incoming){
  if(!enabled()||s.end)return;
  if(support.travel>stroke){s.end=7;return;}
  if(phase==GroundPhase::Starting){
   if(gap(d,s.B,s.pos)>.001&&s.vel.z>0&&s.r.w.z>2){
    change(GroundPhase::Flying,s.t);liftOff=s.t;
   }else if(s.t-changed>ramp+5)s.end=6;
  }else if((phase==GroundPhase::Flying||phase==GroundPhase::Approach)&&support.load>0&&s.t-liftOff>.25){
   touch=s.t;impact=max2(0,-incoming);
   change(GroundPhase::Braking,s.t);
  }else if(phase==GroundPhase::Braking&&support.load>.6*d.m*g&&s.r.w.norm()<.01&&
           s.e.omega[0]<.03&&s.e.omega[1]<.03&&mag(s.e.flapRate)<.02&&s.vel.norm()<.01){
   if(touch>=0)landings++;
   change(GroundPhase::Parked,s.t);
  }
 }
};

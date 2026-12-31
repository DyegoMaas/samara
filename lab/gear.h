#pragma once
#include "model.h"

enum class GroundPhase { Disabled, Parked, Starting, Flying, Approach, Braking };
// D11, seated single-leg projection from the PETG bench. Deflection in m, force in N.
inline double legCurve(double x,bool inverse=false){
 constexpr double travel[]={0,.000587709595,.001221253017,.002535464288,.005476828085,.008896867305,.012872342542,.020030451864};
 constexpr double force[]={0,.4903325,1,2,4,6,8,11};
 const auto u=inverse?force:travel,v=inverse?travel:force;
 int j=1;
 while(j<7&&x>u[j])++j;
 return v[j-1]+(x-u[j-1])*(v[j]-v[j-1])/(u[j]-u[j-1]);
}
struct Support{
 Vec force,moment;
 double load=0,travel=0,peakFoot=0;
};

// The free D11 collar has four discrete contacts. The reference ring uses sixteen.
struct Gear{
 GroundPhase phase=GroundPhase::Disabled;
 static constexpr double stiffness=420,damping=10,friction=.48,stroke=.018;
 double ramp=1.8,changed=0,liftOff=-1,touch=-1,impact=0,azimuth=0;
 int landings=0;
 bool airborne=false;
 Support support;
 bool enabled()const{return phase!=GroundPhase::Disabled;}
 bool stopped()const{return phase==GroundPhase::Parked||phase==GroundPhase::Braking;}
 static constexpr double slack=.001300695;
 double height(const Geometry &d)const{return d.cfg.hardware>.5?S1::rs.gearDrop-d.upper:d.lower+gearDrop;}
 double rest(const Geometry& d)const{
  return d.cfg.hardware>.5?slack+legCurve(d.m*g*.25,true):d.m*g/stiffness;
 }
 void change(GroundPhase next,double time){phase=next;changed=time;}
 double gap(const Geometry &d,Frame B,Vec pos)const{
  if(d.cfg.hardware>.5){
   const Vec e=X.rotate(azimuth)*d.skid;
   double rise=max2(mag(B.global(e).z),mag(B.global(Z.cross(e)).z));
   return pos.z-height(d)*B.z.z-rise-d.cfg.imbalance*B.x.z;
  }
  return pos.z-height(d)*B.z.z-d.skid*root(max2(0,1-sq(B.z.z)))-d.cfg.imbalance*B.x.z;
 }
 Support contact(const Geometry &d,const Frame &B,const Rotor &r,Vec pos,Vec vel,double dt=0)const{
  Support result;
  const bool feet=d.cfg.hardware>.5;
  if(feet){
   if(pos.z-height(d)*B.z.z-d.skid*root(max2(0,1-sq(B.z.z)))-d.cfg.imbalance*B.x.z>=slack)return result;
  }else if(gap(d,B,pos)>=0)return result;
  Vec localUp=B.local(Z),v=B.local(vel);
  Vec center=-Z*height(d)-X*d.cfg.imbalance;
  const int points=feet?4:16;
  const double grip=stopped()&&!feet?.25:friction;
  Vec edge=X.rotate(azimuth-r.w.z*dt)*d.skid;
  Vec centerSpeed=v+r.w.cross(center);
  for(int i=0;i<points;i++){
   Vec at=center+edge;
   Vec velocity=centerSpeed+r.w.plane().cross(edge);
   edge=edge.rotate(2*pi/points);
   double compression=-pos.z-at.dot(localUp);
   if(compression<=(feet?slack:0))continue;
   double speed=velocity.dot(localUp);
   double normal=feet?max2(0,legCurve(compression-slack)-d.cfg.legDamping*speed*.25)
                     :max2(0,stiffness*compression-damping*speed)/points;
   result.peakFoot=max2(result.peakFoot,normal);
   Vec slide=velocity-localUp*speed;
   Vec force=localUp*normal-slide*(grip*normal/max2(.08,slide.norm()));
   result.force+=force;
   result.moment+=at.cross(force);
   result.load+=normal;
   result.travel=max2(result.travel,compression);
  }
  double brakeArm=d.skid*root(sq(friction)-sq(grip));
  double resistance=feet?clip(r.w.z*.006,min2(d.cfg.coastTorque*.001,.01*result.load))
                        :clip(.045*r.w.z,brakeArm*result.load);
  result.moment.z=center.cross(result.force).z-resistance;
  return result;
 }
 void observe(const Geometry &d,State& s,double incoming){
  if(!enabled()||s.end)return;
  if(support.travel>stroke){s.end=7;return;}
  if(phase==GroundPhase::Starting){
   if(gap(d,s.B,s.pos)>.001&&s.vel.z>0&&s.r.w.z>2){
    change(GroundPhase::Flying,s.t);liftOff=s.t;
   }else if(s.t-changed>ramp+5)s.end=6;
  }else if(phase==GroundPhase::Flying||phase==GroundPhase::Approach){
   if(d.cfg.hardware>.5&&gap(d,s.B,s.pos)>.025)airborne=true;
   if(!support.load||s.t-liftOff<=.25)return;
   if(d.cfg.hardware>.5&&!airborne&&phase==GroundPhase::Flying&&s.t-liftOff<1.5)return;
   touch=s.t;impact=max2(0,-incoming);
   change(GroundPhase::Braking,s.t);
  }else if(phase==GroundPhase::Braking&&support.load>.6*d.m*g){
   bool settled=s.r.w.norm()<.01&&s.e.omega[0]<.03&&s.e.omega[1]<.03&&mag(s.e.flapRate)<.02&&s.vel.norm()<.01;
   if(d.cfg.hardware>.5)settled=s.t-changed>1.5&&s.r.w.plane().norm()<.32&&s.vel.norm()<.035;
   if(!settled)return;
   if(touch>=0)landings++;
   change(GroundPhase::Parked,s.t);
  }
 }
};

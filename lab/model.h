#pragma once
#include "maths.h"
#include "curves.h"

// All public parameters are SI, except angles in degrees, budgets in watts and timing in ms.
struct Params{
 double polar=0,mismatch=0,navDelay=0,sensorBias=0,bearingScale=1;
 double rotor=.100,load=.050,gap=.05,radius=0.395,chord=0.082,flare=0.6,pitch=11.3,twist=3;
 double spread=0.09,arm=0.53,prop=0,watts=52,mode=1,hand=-1;
 double rho=1.2,liftScale=1,dragScale=1,bodyScale=1,propScale=1,propI=1;
 double efficiency=.78,motorMs=18,servoMs=9,slew=600,travel=8,delay=2,phaseBias=0;
 double rollFirst=1,shaftModel=1,hingeTorque=90,hingeOffset=.04,freeRpm=1900,hingeMass=1;
 double jointFriction=3,yawTorque=38,camTorque=2.5,camHz=14;
 double yawHz=13.5,lagComp=1,turn=0,cv=-0.53,cz=.16,spinGain=3.5,climb=.39,ii=.58,leadM=2.804,mGain=.4168;
 double yawRadius=.017,yawKick=.55,chaseAccel=2.7,launchRamp=.12,pitchDown=130;
 double inertiaScale=1,noise=1,tiltMax=26,speed=2.5,accel=4.5,servoTrim=0;
 double autoGains=1,yawIntegral=4,holdKp=5.7,holdKi=4.2,holdPosition=3.15,holdDamp=.135;
 double kp=4.85,kAtt=9.15,feed=1.48,lead=-0.28,ki=.51,kpos=2.35;
 double mTilt=2.199,mTurn=-.00459,mFeed=.2148,mFeedAngle=-.554,meanMod=1.038;
 double perp=1.15,down=.95,leanFF=.12,spinFF=.13,heightK=3,collectLimit=.108,decay=0,anticipated=0.115;
 double hardware=0,voltage=10.5,currentLimit=9,kv=2300,idleCurrent=.6,resistance=.19,escEfficiency=.94;
 double camMs=15,camSlew=500,lookAhead=1,camBoost=1,touchSpeed=.095,descentSlope=1.1;
 double light=600,rangeBias=0,rangeNoise=.004;
 double sinkAccel=1.7,riseAccel=4,liftKi=.022,firstClimb=.24;
 double approachRate=.8,autoClimb=.95,spoolGuard=0;
 double deltaYZ=0,servoFrame=20,legDamping=3,coastTorque=.65,propCap=12500;
 double massM1=0,massH1=0,massWing=0,massBT1=0,massESC=0,massS1=0;
 double trackGain=1.6,windGain=0,sections=24,imbalance=0,flapPower=1.2,camPower=2.5;
};
#include "powertrain.h"
#include "balance.h"
struct Blade{double r,area,pitch;};
constexpr double gearDrop=.065,gearMass=.004;
struct Geometry{
 Params cfg;
 double m,upper,lower,K,camI,hingeI,area,disc,arm,span,wingMass,battery,bx,motorMass,hubMass;
 Vec inertia,rotorI,products;
 double rollI=0,cone=0,axleZ=0;
 Prop prop;
 int count,N;
 double axle[2],rpmLimit,skid;
 Blade blade[64];
 int invalid=0;
};
inline Geometry physicalGeometry(Params p,double skid){
 const auto& dim=S1::data(p.hardware);
 const auto b=S1::weigh(p);
 Geometry d={};d.cfg=p;d.m=p.rotor+p.load+b.mass;d.skid=skid>0?dim.station:0;
 d.cfg.spread+=b.dy;
 if(!b.fits)d.invalid=1;
 d.upper=(p.load*p.gap-dim.legCG*dim.gear-(p.rotor-dim.gear)*dim.rotorCG-b.firstZ)/d.m;
 d.lower=p.gap-d.upper;
 double extra=p.load-dim.lower;
 double shift=extra*(sq(p.gap-dim.upper)+sq(.018)*.5)-d.m*sq(d.upper-dim.upper);
 d.inertia=(Vec{dim.ixx+shift,dim.iyy+shift,dim.izz}+b.diagonal)*p.inertiaScale;
 d.products=(Vec{dim.ixy,dim.ixz,dim.iyz+p.deltaYZ*1e-6}+b.products)*p.inertiaScale;
 d.K=(dim.yawI+extra*sq(.018))*p.bearingScale;
 d.camI=dim.cameraI;d.rollI=dim.rollI;
 d.prop={.127,18000,(dim.propI+b.shaft)*p.propI,.9,{},{}};
 d.count=1;d.axle[0]=dim.motorX+b.dx;d.arm=-d.axle[0];d.axleZ=dim.motorZ+b.dz;d.cone=dim.cone;d.rpmLimit=p.propCap;
 d.span=p.radius-dim.root;d.area=d.span*p.chord;d.disc=pi*sq(p.radius);
 d.bx=-dim.trayX;d.battery=dim.battery+b.battery;d.wingMass=dim.wing+b.wing;
 d.motorMass=dim.motor+b.motor;d.hubMass=p.rotor+b.mass-d.wingMass-d.battery-d.motorMass;
 d.hingeI=dim.hingeI*p.hingeMass*(d.wingMass/dim.wing);
 d.N=int(bound(p.sections,8,64));
 for(int i=0;i<d.N;i++){
  double f=(i+.5)/d.N;
  d.blade[i]={dim.root+f*d.span,p.chord*(1+p.flare*(f-.5))*d.span/d.N,
              rad*(p.pitch+p.twist*(.70-f))};
 }
 if(d.K<=d.rollI||d.inertia.z<=d.inertia.y||d.hingeI<=0)d.invalid=3;
 return d;
}
// With the skid, 4 g of the hub budget move to a free collar, struts and hoop.
inline Geometry geometry(Params p,double skid=0){
 if(p.hardware>.5)return physicalGeometry(p,skid);
 Geometry d={};d.cfg=p;d.m=p.rotor+p.load;d.skid=skid;
 const double gear=skid>0?gearMass:0,ringZ=p.gap+gearDrop,legZ=(.025+ringZ)*.5;
 d.upper=(p.gap*p.load+gear*.5*(ringZ+legZ))/d.m;d.lower=p.gap-d.upper;
 d.K=p.load*sq(p.yawRadius)*p.bearingScale;d.camI=min2(.00000165,d.K*.12);
 d.rollI=d.camI;
 d.prop=props[int(p.prop)]; d.prop.inertia*=p.propI;
 d.count=p.mode>=2?2:1;d.arm=p.radius*p.arm;d.span=p.radius-.05;
 d.axle[0]=d.arm;d.axle[1]=0;
 if(d.count==2){d.axle[0]-=.54*d.prop.d;d.axle[1]=d.arm+.54*d.prop.d;}
 d.rpmLimit=d.prop.d>.09?24500:30500;
 d.area=d.span*p.chord;d.disc=pi*sq(p.radius);
 d.wingMass=.003+.36*d.area;
 d.hubMass=.017+(p.mode==0?0:.009);
 d.motorMass=(d.prop.d>.09?.015:.012)+(p.watts/d.count>55?.005:0);
 d.battery=p.rotor-d.hubMass-d.wingMass-d.motorMass*d.count;
 d.N=int(bound(p.sections,8,64));
 double mx=0,xx=0,yy=0;
 for(int i=0;i<d.N;i++){
  double x=(i+.5)/d.N,r=.05+x*d.span,c=p.chord*(1+p.flare*(x-.5));
  double area=c*d.span/d.N,m=d.wingMass*area/d.area;
  d.blade[i]={r,area,rad*(p.pitch+p.twist*(.70-x))};
  mx+=m*r;xx+=m*r*r;yy+=m*c*c/12;
 }
 for(int i=0;i<d.count;i++){
  mx+=d.motorMass*d.axle[i];xx+=d.motorMass*sq(d.axle[i]);
 }
 d.hingeI=p.shaftModel>.5&&p.mode!=0?yy*p.hingeMass:0;
 d.bx=mx/max2(.001,d.battery);
 xx+=d.battery*(sq(d.bx)+.00014)+(d.hubMass-gear)*.00042;
 yy+=d.battery*(sq(p.spread)+.00011)+(d.hubMass-gear)*.00042;
 const double zz=(p.rotor-gear)*sq(.009);
 d.rotorI=Vec{yy+zz,xx+zz,xx+yy}*p.inertiaScale;
 const double supportI=gear*.5*(sq(ringZ-d.upper)+sq(legZ-d.upper)+.5*(sq(skid)+sq(skid*.55)));
 const double shift=(p.rotor-gear)*sq(d.upper)+p.load*(sq(d.lower)+sq(.016))+supportI;
 d.inertia=d.rotorI+Vec{shift,shift,0};
 if(d.battery<.026||d.bx>.175||root(sq(d.bx)+sq(p.spread))>p.radius*.76)d.invalid=1;
 if(d.axle[0]<.026+.5*d.prop.d||d.axle[d.count-1]+.5*d.prop.d>p.radius)d.invalid=2;
 if(d.inertia.z<d.inertia.x*1.005)d.invalid=3;
 if(p.load>0&&p.gap<.042)d.invalid=5;
 return d;
}
struct Rotor{
 Vec w;
 double q=0,phase=0,pitch=0,roll=0,pitchRate=0,rollRate=0;
 Rotor shift(Rotor r,double t) const{
  return {w+r.w*t,q+r.q*t,phase+r.phase*t,pitch+r.pitch*t,roll+r.roll*t,
          pitchRate+r.pitchRate*t,rollRate+r.rollRate*t};
 }
 Vec omega()const{return {w.x,w.y,q};}
};
struct Engine{
 double omega[2]={},flap=0,vi=0,flapRate=0;
};
struct State{
 Frame B;
 Rotor r;
 Engine e;
 Vec pos,vel;
 double t=0;
 int end=0;
 bool guide=false,flat=false;
};
struct Input{
 Vec wind,push;
 double power=0,flap=0,heading=0,elevation=0,pan=0,tilting=0;
 bool lock=true,off=false;
};
struct Drive{
 double rotor[2]={},flap=0,vi=0,flapAccel=0,hinge=0;
 Vec gimbal;
};
struct Flow{
 Vec force,moment,spin;
 double hingeMoment=0;
 double L=0,D=0,ml=0,prop=0,shaft=0,stall=0,reverse=0,wingQ=0;
 double Q[2]={},T[2]={},J[2]={};
};
inline double poly(const double *a,double j){return a[0]+j*(a[1]+j*(a[2]+a[3]*j));}
// Fits combine the last static point with both UIUC wind-tunnel runs at the upper test speed.
inline void propLoad(const Geometry& d,double omega,double va,double &t,double &q,double &advance){
 const Prop& p=d.prop;
 const double n=max2(0,omega)/(2*pi),speed=n*p.d;
 advance=va/max2(.001,speed);
 double j=bound(advance,0,p.limit),factor=d.cfg.rho*sq(speed*p.d);
 if(d.cfg.hardware>.5){
  auto c=S1::coefficients(n*60,advance);
  t=c.ct*factor*d.cfg.propScale;
  q=c.cp*factor*p.d/(2*pi);
  if(advance>.955)t-=.045*d.cfg.rho*sq(p.d)*sq(va-speed*.955);
  return;
 }
 t=poly(p.ct,j)*factor*d.cfg.propScale;
 q=poly(p.cp,j)*factor*p.d/(2*pi);
 if(advance>p.limit)t-=.045*d.cfg.rho*sq(p.d)*sq(va-speed*p.limit);
}
inline Vec toWing(const Geometry& d,Vec v){
 if(!d.cone)return v;
 const double c=cos(d.cone),s=sin(d.cone);
 return {c*v.x+s*v.z,v.y,c*v.z-s*v.x};
}
inline Vec fromWing(const Geometry& d,Vec v){
 if(!d.cone)return v;
 const double c=cos(d.cone),s=sin(d.cone);
 return {c*v.x-s*v.z,v.y,c*v.z+s*v.x};
}
inline double spinSign(const Geometry& d,int i){return d.cfg.hand*(i?-1:1);}

inline Flow loads(const Geometry& d,const Rotor& r,const Engine& e,Vec air){
 Flow f;const Params& p=d.cfg;
 Vec hub=air+r.w.cross(Z*d.upper);
 const double liftSlope=4.5*p.liftScale;
 // Blade elements live in the wing frame, turned about Y by the built-in cone.
 const Vec inflow=toWing(d,hub),spin=toWing(d,r.w);
 for(int i=0;i<d.N;i++){
  const Blade& b=d.blade[i];
  double u=inflow.y+spin.z*b.r,v=inflow.z-spin.y*b.r+e.vi;
  double v2=u*u+v*v;
  if(v2<1e-10)continue;
  double a=b.pitch+e.flap-atan2(v,max2(u,1e-8));
  double cl=clip(liftSlope*a,p.liftScale),cd=(.035+.06*cl*cl)*p.dragScale;
  if(mag(a)>.22222){
   double excess=mag(a)-.22222;
   cl*=max2(.4,1-1.15*excess);
   cd+=min2(1.2,1.8*excess*excess);
   f.stall+=b.area/d.area;
  }
  if(p.polar>.5){
   // Cai et al. (2025), Eqs. 14–15. Alternate rotating-wing coefficients.
   cl=p.liftScale*(.13+1.67*sin(2*a));cd=p.dragScale*(.046+1.14*(1-cos(2*a)));
  }
  if(u<0){f.reverse+=b.area/d.area;cl=0;cd=.8;}
  double scale=.5*p.rho*root(v2)*b.area;
  double l=scale*(cl*u-cd*v),drag=scale*(cd*u+cl*v);
  if(d.hingeI>0)f.hingeMoment-=p.hingeOffset*(b.area*d.N/d.span)*l;
  f.L+=l;f.D+=drag;f.ml+=l*b.r;f.wingQ+=drag*b.r;
 }
 f.force={0,-f.D,f.L};
 f.moment={d.upper*f.D+f.hingeMoment,-f.ml,-f.wingQ};
 f.spin.x=d.hingeI*e.flapRate;
 if(d.cone){
  f.force=fromWing(d,f.force);
  f.moment=fromWing(d,{f.hingeMoment,-f.ml,-f.wingQ})+(Z*d.upper).cross(f.force);
  f.spin=fromWing(d,f.spin);
 }
 for(int i=0;i<d.count;i++){
  double sign=spinSign(d,i),arm=d.axle[i];
  double forward=arm<0?-1.:1.;
  propLoad(d,e.omega[i],forward*(hub.y+r.w.z*arm-(d.axleZ?r.w.x*d.axleZ:0)),f.T[i],f.Q[i],f.J[i]);
  f.prop+=f.T[i];f.shaft+=f.Q[i]*e.omega[i];f.spin.y+=sign*d.prop.inertia*e.omega[i];
  f.force.y+=forward*f.T[i];
  f.moment+=Vec{-(d.upper+d.axleZ)*f.T[i]*forward,-sign*f.Q[i],forward*f.T[i]*arm};
 }
 auto drag=[&](Vec at,Vec vel,double cdA){
  Vec force=vel*(-.5*p.rho*cdA*p.bodyScale*vel.norm());
  f.force+=force;f.moment+=at.cross(force);
 };
 for(double sign=-1.;sign<=1.;sign+=2.){
  Vec pod={-d.bx,sign*p.spread,d.upper};
  if(p.hardware>.5){
   const auto& dim=S1::data(p.hardware);
   pod=sign>0?Vec{-d.bx,p.spread,d.upper+dim.packZ}:Vec{dim.aftX,dim.aftY,d.upper};
   drag(pod,air+r.w.cross(pod),sign>0?.00104:.00095);
  }else drag(pod,air+r.w.cross(pod),.00030);
 }
 if(p.hardware>.5){
  Vec tail={.5*d.axle[0],.017,d.upper+.5*d.axleZ},root={.042,-.015,d.upper};
  drag(tail,air+r.w.cross(tail),.00195);
  drag(root,air+r.w.cross(root),.002);
 }
 drag(Z*d.upper,hub,.0018);
 if(d.skid>0){
  Vec at=-Z*(d.lower+gearDrop*.5);
  drag(at,air+r.w.cross(at),.0012*d.skid/.085);
 }
 if(p.load>0){
  Vec at=-Z*d.lower;
  drag(at,air+r.w.cross(at),.00155+.011*p.load);
 }
 for(int i=0;i<d.count;i++){
  Vec at={d.axle[i],0,d.upper+d.axleZ};
  drag(at,air+r.w.cross(at),p.hardware>.5?.00061:.00019);
 }
 if(d.K>0)f.moment.z-=.000002*r.q;
 return f;
}
struct Optics{
 Frame lens;
 Vec pitchAxis,rollAxis,relative;
};
inline Optics optical(const Geometry& d,const Rotor& r){
 const Vec right=X.rotate(r.phase),front={-right.y,right.x,0};
 if(d.cfg.rollFirst>.5){
  Vec side=right*cos(r.roll)-Z*sin(r.roll);
  Vec vertical=side.cross(front);
  Vec view=front*cos(r.pitch)+vertical*sin(r.pitch);
  return {{side,view,side.cross(view)},side,front,side*r.pitchRate+front*r.rollRate};
 }
 Frame frame=angles(r.phase,r.pitch,r.roll);
 return {frame,right,frame.y,right*r.pitchRate+frame.y*r.rollRate};
}
inline Vec axesTerm(const Geometry& d,const Rotor& r,const Optics& o){
 double sign=d.cfg.rollFirst>.5?-1:1;
 return o.pitchAxis.cross(o.rollAxis)*(sign*r.pitchRate*r.rollRate);
}
inline Vec carrier(const Geometry& d,Vec v){
 if(d.cfg.hardware<.5)return d.inertia.mul(v);
 auto c=d.products;
 return d.inertia.mul(v)+Vec{c.x*v.y+c.y*v.z,c.x*v.x+c.z*v.z,c.y*v.x+c.z*v.y};
}
inline Vec momentum(const Geometry& d,const Rotor& r,Vec spin){
 auto o=optical(d,r);
 Vec h=carrier(d,r.w)+Z*(d.K*r.q)+spin+o.relative*d.camI;
 if(d.cfg.hardware>.5)h+=o.rollAxis*((d.rollI-d.camI)*r.rollRate);
 return h;
}
struct Rates{
 Rotor deriv;
 double joint=0;
};
// S1 uses the three CAD products of inertia and distinct moving loads on the two servo axes.
inline void articulated(const Geometry& d,const Rotor& r,const Optics& o,const Drive& drive,
                        Vec torque,double azimuthTorque,Rotor& dr){
 const Vec w=r.w,u=r.omega(),a=o.pitchAxis,b=o.rollAxis;
 const Vec h=u.cross(o.relative)+axesTerm(d,r,o);
 const double ip=d.camI,ir=d.rollI;
 Vec convective=h*ip+u.cross(b)*(r.rollRate*(ir-ip));
 const Vec xx=carrier(d,X),yy=carrier(d,Y),zz=carrier(d,Z);
 auto inverse=[&](Vec v){return solve(xx,yy,zz,v);};
 auto coupling=[&](Vec v){return inverse(v.plane()).plane()+Z*(v.z/d.K);};
 Vec base=inverse(torque-Z*azimuthTorque-convective.plane());
 double yaw=(azimuthTorque-convective.z)/d.K;
 Vec forcing=base.plane()+Z*yaw+w.cross(u)+h;
 Vec da=coupling(a)*ip,db=coupling(b)*ir;
 double aa=1-a.dot(da),bb=1-b.dot(db),ab=-a.dot(db),ba=-b.dot(da);
 double pa=drive.gimbal.x/ip-a.dot(forcing),pb=drive.gimbal.y/ir-b.dot(forcing);
 dr.pitchRate=(bb*pa-ab*pb)/(aa*bb-ab*ba);
 dr.rollRate=(aa*pb-ba*pa)/(aa*bb-ab*ba);
 Vec reaction=a*(ip*dr.pitchRate)+b*(ir*dr.rollRate);
 dr.w=base-inverse(reaction.plane());
 dr.q=yaw-reaction.z/d.K;
}
// The yaw bearing couples two coaxial bodies. The reference camera is spherical.
inline Rates dynamics(const Geometry& d,const Rotor& r,const Flow& f,const Drive& drive,bool guide=false){
 const Vec& I=d.inertia;const double K=d.K,ic=d.camI;
 const Vec w=r.w,u=r.omega();
 const double phi=r.q-w.z;
 auto o=optical(d,r);
 Vec gyro=w.cross(carrier(d,w)+Z*(K*r.q)+f.spin);
 Vec torque=f.moment-gyro;
 torque+=fromWing(d,{-d.hingeI*drive.flapAccel,0,0});
 for(int i=0;i<d.count;i++)torque.y-=spinSign(d,i)*d.prop.inertia*drive.rotor[i];
 const double bearing=K>0?d.cfg.jointFriction*1e-6*(w.z-r.q)+drive.gimbal.z:0;
 const double air=K>0?-.000002*r.q:0;
 Rotor dr;
 dr.phase=phi;dr.pitch=r.pitchRate;dr.roll=r.rollRate;
 if(d.cfg.hardware>.5){
  articulated(d,r,o,drive,torque,bearing+air,dr);
  return {dr,bearing};
 }
 dr.w.z=(torque.z-air-bearing)/I.z;
 if(K<=0){
  dr.w.x=torque.x/I.x;dr.w.y=torque.y/I.y;
  return {dr,bearing};
 }
 // Solve for the two internal accelerations after eliminating the shared transverse acceleration.
 const Vec inv={1/I.x,1/I.y,1/K};
 const Vec a=o.pitchAxis,b=o.rollAxis;
 const Vec h=u.cross(o.relative)+axesTerm(d,r,o);
 Vec base=(Vec{torque.x,torque.y,bearing+air}-h*ic).mul(inv);
 Vec forcing=base+w.cross(u)+h;
 double aa=1-ic*a.dot(a.mul(inv)),ab=-ic*a.dot(b.mul(inv)),bb=1-ic*b.dot(b.mul(inv));
 double rhsA=drive.gimbal.x/ic-a.dot(forcing),rhsB=drive.gimbal.y/ic-b.dot(forcing);
 dr.pitchRate=(bb*rhsA-ab*rhsB)/(aa*bb-ab*ab);
 dr.rollRate=(aa*rhsB-ab*rhsA)/(aa*bb-ab*ab);
 Vec du=base-(a*dr.pitchRate+b*dr.rollRate).mul(inv)*ic;
 dr.w.x=du.x;dr.w.y=du.y;dr.q=du.z;
 return {dr,bearing};
}

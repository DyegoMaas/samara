#pragma once
#include "trim.h"
#include "gear.h"

struct Output{
 Flow air;
 Vec acc,axis,cameraOmega;
 Frame lens;
 double shaft=0,bearingDrive=0,rate=0,aTilt=0,jointTilt=0,joint=0,reaction=0;
 double watts=0,total=0,peakShare=0,wh=0,tSat=0,tFlap=0,tCamera=0,pointError=0,rollError=0;
 double relative=0,alt=0,spinTorque=0,amps=0,upperWh=0,lowerWh=0,upperW=0,lowerW=0;
};

inline Vec servo(const Geometry& d,const State& s,const Input& in,Vec disturbance={},Vec angularAccel={}){
 if(d.K<=0)return {};
 auto p=d.cfg;
 const auto& r=s.r;
 const auto o=optical(d,r);
 Frame lens=s.B.transform(o.lens);
 double angle=in.lock?in.heading:atan2(lens.x.y,lens.x.x);
 Frame target=angles(angle,in.elevation);
 Vec error=s.B.local(difference(lens,target))+disturbance;
 Vec omega=r.omega()+o.relative;
 Vec aimRate=s.B.local(Z*in.pan+target.x*in.tilting);
 Vec rateError=aimRate-omega;
 double bandwidth=2*pi*p.camHz;
 Vec desired=error*sq(bandwidth)+rateError*(1.65*bandwidth);
 const double speed=p.hardware>.5?8.73:20;
 double pitch=(desired.dot(o.pitchAxis)-600*(r.pitchRate-clip(r.pitchRate,speed)))*d.camI;
 double roll=(desired.dot(o.rollAxis)-600*(r.rollRate-clip(r.rollRate,speed)))*d.rollI;
 // Resolve the spin required to keep an inclined optical axis fixed during coning.
 Vec up=o.pitchAxis.cross(o.rollAxis);
 double twist=error.dot(up)*sq(2*pi*p.yawHz)+rateError.dot(up)*(1.65*2*pi*p.yawHz);
 desired+=up*(twist-desired.dot(up));
 Vec convective=r.w.cross(r.omega())+r.omega().cross(o.relative)+axesTerm(d,r,o);
 double dv=(desired-convective-angularAccel.plane()).dot(up)/max2(.35,up.z);
 double bearing=p.jointFriction*1e-6*(r.w.z-r.q);
 double yaw=(d.K-d.camI)*dv+d.camI*desired.z+.000002*r.q-bearing;
 double torque=p.camTorque*.001;
 return {clip(pitch,torque),clip(roll,torque),in.lock?clip(yaw,p.yawTorque*.001):0};
}
inline Vec spinVector(const Geometry &d,const Engine &e){
 return X*(d.hingeI*e.flapRate)+Y*(d.cfg.hand*d.prop.inertia*(e.omega[0]-e.omega[1]));
}
inline Vec direction(const Geometry& d,const State& s){
 return s.B.global(momentum(d,s.r,spinVector(d,s.e))).unit();
}
inline void measure(const Geometry& d,const State& s,const Input& in,Output &out){
 out.axis=d.skid>0&&mag(s.r.w.z)<2?s.B.z:direction(d,s);
 out.aTilt=safeAngle(out.axis.z);
 out.jointTilt=safeAngle(s.B.z.z);
 auto o=optical(d,s.r);
 out.lens=s.B.transform(o.lens);
 out.cameraOmega=s.B.global(s.r.omega()+o.relative);
 Frame target=angles(in.heading,in.elevation);
 out.pointError=safeAngle(target.y.dot(out.lens.y));
 out.rollError=asin(clip(out.lens.x.z,1));
 out.relative=s.r.w.z-s.r.q;out.alt=s.pos.z;
}

// Linear voltage headroom in the motoring quadrant. Regenerative braking is current limited.
inline double shaftLimit(double request,double speedRatio,double stall){
 double offset=clip(speedRatio,1.);
 return bound(request,-stall*min2(1,1+offset),stall*min2(1,1-offset));
}
// Electrical limits act on propeller torque including angular acceleration.
inline Drive actuate(const Geometry& d,const State& s,const Input& in,const Flow& f,Vec gimbal,Output& out){
 const auto& p=d.cfg;Drive drive;
 drive.gimbal=gimbal;
 if(p.shaftModel>.5&&d.K>0){
  double speed=(s.r.q-s.r.w.z)*30/pi;
  drive.gimbal.z=shaftLimit(gimbal.z,speed/p.freeRpm,p.yawTorque*.001);
 }
 out.bearingDrive=drive.gimbal.z;
 out.watts=0;out.peakShare=0;out.amps=0;
 double ceiling=p.watts*p.efficiency/d.count;
 for(int i=0;i<d.count;i++){
  double w=s.e.omega[i],limit=d.rpmLimit*pi/30;
  double dw=(bound(in.power,0.,limit)-w)/(p.motorMs*.001);
  if(p.hardware>.5){
   auto point=S1::motorPoint(p,w,in.off?0:f.Q[i]+d.prop.inertia*dw);
   drive.rotor[i]=(point.torque-f.Q[i])/d.prop.inertia;
   if(in.power<1&&w>0)drive.rotor[i]-=min2(4000.,40*w);
   out.amps=point.amperes;
   out.watts=point.watts;
   out.peakShare=bound(point.share,0.,1.);
   continue;
  }
  double m=ceiling/max2(w,limit*.45);
  double driveTorque=in.off?0:bound(f.Q[i]+d.prop.inertia*dw,-.35*m,m);
  drive.rotor[i]=(driveTorque-f.Q[i])/d.prop.inertia;
  out.watts+=max2(0,driveTorque*w)/p.efficiency;
  out.peakShare=max2(out.peakShare,driveTorque*w/ceiling);
 }
 drive.flap=p.mode==0?0:clip((clip(in.flap,p.travel*rad)-s.e.flap)/(.001*p.servoMs),p.slew*rad);
 if(d.hingeI>0){
  double speed=s.e.flapRate;
  double hinge=f.hingeMoment;
  if(p.hardware>.5){
   const auto& dim=S1::data(p.hardware);
   hinge+=S1::restore(dim,s.e.flap,toWing(d,s.r.w))*(d.wingMass/dim.wing);
  }
  double need=(drive.flap-speed)*d.hingeI/.0025-hinge;
  drive.hinge=shaftLimit(need,speed/(p.slew*rad),p.hingeTorque*.001);
  drive.flapAccel=(drive.hinge+hinge)/d.hingeI;
  drive.flap=speed;
 }
 out.rate=drive.flap;out.shaft=drive.hinge;
 Vec air=s.vel-in.wind;
 double axial=air.dot(s.B.z);
 double v2=max2(0,air.norm2()-sq(axial));
 double ref=meanInflow(d,max2(f.L,0));
 double down=max2(.4*ref,axial+s.e.vi);
 double vi=ref*ref/max2(.1,root(v2+down*down));
 drive.vi=(min2(vi,2*ref)-s.e.vi)/.09;
 return drive;
}
// Minimum height for the camera shell, battery pack, wing endpoints and propeller disks.
inline double clearance(const Geometry& d,const State& s){
 const Params& p=d.cfg;
 auto B=s.B;
 double offset=d.skid>0?p.imbalance*B.x.z:0;
 double z=s.pos.z+d.upper*B.z.z-offset;
 if(p.hardware>.5){
  const auto& dim=S1::data(p.hardware);
  const auto optics=optical(d,s.r);
  const Frame lens=B.transform(optics.lens);
  const Vec front=B.global(optics.rollAxis);
  const double pivot=z-dim.cameraDrop*B.z.z;
  const double cell=pivot-.021*mag(lens.x.z)-.0105*mag(lens.y.z)-.0115*mag(lens.z.z);
  const double fork=pivot-.0124*lens.x.z-.0314*mag(lens.x.z)-.023*mag(front.z)-.0095*mag(lens.x.cross(front).z);
  const double yoke=pivot-.039*front.z-.012*mag(front.z)-.023*mag(B.global(X.rotate(s.r.phase)).z)-.007;
  double h=min2(cell,min2(fork,yoke));
  h=min2(h,z-d.bx*B.x.z-.020*mag(B.x.z)-.137*mag(B.y.z)-.034);
  h=min2(h,z+d.axle[0]*B.x.z+d.axleZ*B.z.z+dim.propY*B.y.z-.0635*root(max2(0,1-sq(B.y.z)))-.012*mag(B.y.z));
  // Leading and trailing edges at both ends of the coned wing.
  const Vec span=B.global(fromWing(d,X)),normal=B.global(fromWing(d,Z));
  for(double t=0;t<=1;t+=1){
   double theta=(p.pitch+p.twist*(.7-t))*rad+s.e.flap;
   double chord=p.chord*(1+p.flare*(t-.5));
   double projection=B.y.z*cos(theta)+normal.z*sin(theta);
   h=min2(h,z+(dim.root+t*d.span)*span.z+chord*(min2(0,-projection)+dim.pivot*projection)-.004);
  }
  return h;
 }
 double h=d.K>0?s.pos.z-d.lower*B.z.z-offset-.023:z-.032;
 h=min2(h,z-.031);
 h=min2(h,z-d.bx*B.x.z-p.spread*mag(B.y.z)-.018);
 for(int i=0;i<d.count;i++){
  double a=d.axle[i];
  double y=.5*p.chord*(1+p.flare*((a-.05)/d.span-.5))+.022;
  h=min2(h,z+a*B.x.z+y*B.y.z-.5*d.prop.d*root(max2(0,1-sq(B.y.z))));
 }
 for(double t=0;t<=1;t+=1){
  double pitch=(p.pitch+p.twist*(.7-t))*rad+s.e.flap;
  double half=.5*p.chord*(1+p.flare*(t-.5));
  h=min2(h,z+(.05+t*d.span)*B.x.z-half*mag(B.y.z*cos(pitch)+B.z.z*sin(pitch))-.005);
 }
 return h;
}
inline void stepPlant(const Geometry& d,const Trim& t,State& s,const Input& in,Vec servoTorque,double dt,Output& out,Gear& gear){
 const Params& p=d.cfg;
 Vec velocity=s.B.local(s.vel-in.wind);
 Flow f=loads(d,s.r,s.e,velocity);
 Drive drv=actuate(d,s,in,f,servoTorque,out);
 auto push=[&](Flow& flow,const Frame &B){
  Vec local=B.local(in.push);
  flow.force+=local;flow.moment+=(Z*.02).cross(local);
  if(p.imbalance!=0)flow.moment-=X.cross(flow.force)*p.imbalance;
 };
 push(f,s.B);
 if(gear.enabled()){
  auto skid=gear.contact(d,s.B,s.r,s.pos,s.vel);
  f.force+=skid.force;f.moment+=skid.moment;
 }
 auto k1=dynamics(d,s.r,f,drv);
 if(s.guide){
  k1.deriv.w.x=s.flat?0:k1.deriv.w.z*t.state.r.w.x/t.state.r.w.z;
  k1.deriv.w.y=s.flat?0:k1.deriv.w.z*t.state.r.w.y/t.state.r.w.z;
 }
 const double half=dt*.5;
 Rotor mid=s.r.shift(k1.deriv,half);
 Engine e=s.e;
 for(int i=0;i<d.count;i++)e.omega[i]=max2(0,e.omega[i]+drv.rotor[i]*half);
 e.flap+=drv.flap*half;e.flapRate+=drv.flapAccel*half;e.vi+=drv.vi*half;
 Frame B=s.B.turn(s.B.global(s.r.w)*half);
 Vec a1=s.guide?Vec{}:s.B.global(f.force)/d.m-Z*g;
 Flow fm=loads(d,mid,e,B.local(s.vel-in.wind+a1*half));
 push(fm,B);
 out.air=fm;
 if(gear.enabled()){
  gear.support=gear.contact(d,B,mid,s.pos+s.vel*half,s.vel+a1*half,half);
  fm.force+=gear.support.force;fm.moment+=gear.support.moment;
 }
 auto k2=dynamics(d,mid,fm,drv);
 if(gear.enabled())gear.azimuth=wrap(gear.azimuth-mid.w.z*dt);
 out.spinTorque=k2.deriv.w.z*d.inertia.z;
 Vec force=B.global(fm.force);
 out.acc=force/d.m-Z*g;
 if(s.guide){
  k2.deriv.w.x=s.flat?0:k2.deriv.w.z*t.state.r.w.x/t.state.r.w.z;
  k2.deriv.w.y=s.flat?0:k2.deriv.w.z*t.state.r.w.y/t.state.r.w.z;
  if(out.acc.z>.49)s.guide=false;
 }
 s.r=s.r.shift(k2.deriv,dt);
 s.r.phase=wrap(s.r.phase);
 s.B=s.B.turn(s.B.global(mid.w)*dt).normalize();
 for(int i=0;i<d.count;i++)s.e.omega[i]=max2(0,s.e.omega[i]+drv.rotor[i]*dt);
 s.e.flap+=(drv.flap+drv.flapAccel*half)*dt;
 s.e.flapRate+=drv.flapAccel*dt;
 if(d.hingeI>0&&mag(s.e.flap)>p.travel*rad){
  s.e.flap=clip(s.e.flap,p.travel*rad);
  if(s.e.flap*s.e.flapRate>0){
   s.r.w.x+=s.e.flapRate*d.hingeI/d.inertia.x;s.e.flapRate=0;
  }
 }
 s.e.vi=max2(0,s.e.vi+drv.vi*dt);
 if(!s.guide){
  s.pos+=(s.vel+out.acc*half)*dt;s.vel+=out.acc*dt;
  Vec curvature=k2.deriv.w.cross(Z)+mid.w.cross(mid.w.cross(Z));
  Vec moduleAir=B.local(s.vel-in.wind)-mid.w.cross(Z*d.lower);
  Vec bottomDrag=moduleAir*(-.5*p.rho*(.00155+.011*p.load)*p.bodyScale*moduleAir.norm());
  out.reaction=d.K>0?((fm.force/d.m-curvature*d.lower)*p.load-bottomDrag).norm():0;
  if(s.pos.z<d.cfg.radius+.15&&clearance(d,s)<=0)s.end=1;
 }
 s.t+=dt;out.joint=k2.joint;
 double camW=max2(0,drv.gimbal.z*(mid.q-mid.w.z))+max2(0,servoTorque.x*mid.pitchRate)+max2(0,servoTorque.y*mid.rollRate);
 out.total=out.watts+max2(0,drv.hinge*e.flapRate)/.55+(d.K>0?p.camPower+camW/.65:0)+(p.mode!=0?p.flapPower:0)+.75;
 if(p.hardware>.5){
  double yawW=max2(0,drv.gimbal.z*(mid.q-mid.w.z));
  out.upperW=out.watts+1.35+p.flapPower+max2(0,drv.hinge*e.flapRate)/.55+yawW/.22;
  out.lowerW=p.camPower+max2(0,camW-yawW)/.5;
  out.total=out.upperW+out.lowerW;
  out.upperWh+=out.upperW*dt/3600;out.lowerWh+=out.lowerW*dt/3600;
 }
 out.wh+=out.total*dt/3600;
 if(out.peakShare>.995)out.tSat+=dt;
 if(mag(in.flap)>=.995*p.travel*rad||mag(drv.flap)>=.995*p.slew*rad)out.tFlap+=dt;
 if(d.K>0&&(mag(drv.gimbal.z-servoTorque.z)>1e-8||mag(servoTorque.x)>=p.camTorque*.000995||mag(servoTorque.y)>=p.camTorque*.000995||mag(servoTorque.z)>=p.yawTorque*.000995))out.tCamera+=dt;
 if(s.B.z.z<.25)s.end=2;
 if(!(s.r.w.norm2()<350*350&&s.vel.norm2()<18*18&&mag(s.r.q)<400&&s.pos.norm2()<1e6))s.end=3;
 if(d.K>0&&(s.r.pitch < -p.pitchDown*rad||s.r.pitch>(p.hardware>.5?82:110)*rad||mag(s.r.roll)>(p.hardware>.5?18:65)*rad))s.end=4;
 if(!s.guide&&s.r.w.z<2&&(!gear.enabled()||gear.phase==GroundPhase::Flying||gear.phase==GroundPhase::Approach))s.end=5;
}

inline State initial(const Geometry& d,const Trim& t,bool ground=false,bool flat=false){
 State s=t.state;
 s.guide=ground;s.flat=flat;
 if(ground){
  s.pos=Z*.18;s.vel={};s.e={};s.r={};
  if(flat)s.B={};
 }
 if(d.K>0){
  Vec f=s.B.local(Y),right=s.B.local(X);
  if(d.cfg.rollFirst>.5){
   s.r.phase=atan2(right.y,right.x);s.r.roll=-asin(clip(right.z,1));
   auto basis=optical(d,s.r);
   s.r.pitch=atan2(f.dot(basis.lens.z),f.dot(basis.lens.y));
  }else{
   s.r.phase=atan2(-f.x,f.y);s.r.pitch=asin(clip(f.z,1));
   auto basis=optical(d,s.r);
   s.r.roll=atan2(-basis.lens.z.dot(right),basis.pitchAxis.dot(right));
  }
  auto opt=optical(d,s.r);
  Vec w=s.r.omega();
  s.r.pitchRate=-opt.pitchAxis.dot(w);
  s.r.rollRate=-opt.rollAxis.dot(w);
 }
 return s;
}
